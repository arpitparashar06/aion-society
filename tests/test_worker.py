import asyncio
from datetime import datetime, timedelta, timezone
import hashlib

import pytest

from execution.contracts import ArtifactRef, Grant, Manifest, ToolRequest
from execution.worker import Plugin, Worker, docker


class FixtureArtifacts:
    def __init__(self):
        self.contents = {}

    async def store(self, project, identifier, data):
        digest = hashlib.sha256(data).hexdigest()
        ref = ArtifactRef(project_id=project, artifact_id=identifier, version=1,
                          digest=digest, media_type="text/plain")
        self.contents[ref] = data
        return ref

    async def read(self, ref, limit):
        return self.contents[ref][:limit + 1]


def proposal(ref, capability):
    return ToolRequest(project_id=ref.project_id, run_id="r", task_id="t", agent_id="a",
                       operation_key="op", attempt=1, capability=capability,
                       plugin_version="1", input_ref=ref)


def authorize(request):
    return Grant(request_digest=request.fingerprint(), permission="execute.reviewed",
                 reservation_id="reserved", expires_at=datetime.now(timezone.utc) + timedelta(minutes=1))


@pytest.mark.parametrize("script,expected,code,log", [
    ("test $(id -u) = 65534 && ! touch /forbidden 2>/dev/null && "
     "test $(ls /sys/class/net) = lo && "
     "test $(cat /sys/fs/cgroup/memory.max) = 67108864 && "
     "test \"$(cat /sys/fs/cgroup/cpu.max)\" = '50000 100000' && "
     "! dd if=/dev/zero of=/work/over bs=1M count=2 2>/dev/null && "
     "rm /work/over && cat", "succeeded", 0, b"sample"),
    ("echo failure; exit 7", "failed", 7, b"failure\n"),
    ("sleep 20", "timeout", 137, b""),
    ("yes x | head -c 10000", "succeeded", 0, b"x\n" * 2048),
])
def test_live_worker(script, expected, code, log):
    manifest = Manifest(plugin_id="smoke", version="1", api_version=1,
                        capability="smoke", permission="execute.reviewed")
    worker = Worker("alpine:latest", [Plugin(manifest, script)])
    sink = FixtureArtifacts()
    request = proposal(asyncio.run(sink.store("project", "source", b"sample")), "smoke")
    result = asyncio.run(worker.invoke(request, authorize(request), sink,
                                       timeout=2 if expected == "timeout" else 10))
    assert (result.status, result.exit_code) == (expected, code)
    assert sink.contents[result.log_ref] == log
    assert result.usage.log_bytes == len(log)
    assert result.usage.elapsed_seconds > 0
    assert not docker("ps", "-aq", "--filter", "name=" + result.execution_id).stdout.strip()
