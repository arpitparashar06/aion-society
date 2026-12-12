"""Bounded coding fixture with a durable at-most-once execution claim."""
import hashlib
import json
from contextlib import closing
from pathlib import Path
import sqlite3

from execution.contracts import Manifest, ToolResult, ValidationResult, admit
from execution.worker import Plugin

ROOT = Path(__file__).parent
PROFILE = json.loads((ROOT / "profile.json").read_text())
MANIFEST = Manifest(plugin_id="coding-fixture", version=PROFILE["version"], api_version=1,
                    capability=PROFILE["allowed_tools"][0], permission="execute.reviewed")


def reviewed_plugin():
    # Bind execution to the locally reviewed bytes even if the input is replaced.
    digest = hashlib.sha256((ROOT / "reviewed.sh").read_bytes()).hexdigest()
    script = (
        "set -eu\ncat > source.sh\n"
        f"echo '{digest}  source.sh' | sha256sum -c - >/dev/null\n"
        "sh -n source.sh\nprintf 'a\\n\\nb\\n' | sh source.sh"
    )
    return Plugin(MANIFEST, script)


class CodingGateway:
    def __init__(self, path, worker, artifacts, policy):
        self.path = path
        self.worker = worker
        self.artifacts = artifacts
        self.policy = policy
        with closing(sqlite3.connect(path)) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS receipts (
                project TEXT, run TEXT, operation TEXT, fingerprint TEXT NOT NULL, result TEXT,
                PRIMARY KEY(project, run, operation))""")

    async def invoke(self, request):
        grant = await self.policy(request)
        admit(request, MANIFEST, grant)
        key = (request.project_id, request.run_id, request.operation_key)
        fingerprint = request.fingerprint()
        with closing(sqlite3.connect(self.path)) as db, db:
            inserted = db.execute("INSERT OR IGNORE INTO receipts VALUES (?, ?, ?, ?, NULL)",
                                  (*key, fingerprint)).rowcount
            if not inserted:
                previous, result = db.execute(
                    "SELECT fingerprint, result FROM receipts WHERE project=? AND run=? AND operation=?",
                    key).fetchone()
                if previous != fingerprint:
                    raise ValueError("operation_conflict")
                if result is None:
                    raise ValueError("reconciliation_required")
                return ToolResult.model_validate_json(result)
        result = await self.worker.invoke(request, grant, self.artifacts,
                                          timeout=PROFILE["budget"]["worker_seconds"])
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("UPDATE receipts SET result=? WHERE project=? AND run=? AND operation=?",
                       (result.model_dump_json(), *key))
        return result

    async def validate(self, result):
        data = await self.artifacts.read(result.log_ref, limit=4096)
        passed = result.status == "succeeded" and data == b"2\n"
        return ValidationResult(criterion=PROFILE["tasks"][1]["criterion"],
                                outcome="pass" if passed else "fail",
                                evidence=(result.log_ref,), reason=f"worker exit {result.exit_code}")
