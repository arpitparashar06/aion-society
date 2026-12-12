"""Trusted local plugins on an immutable, volume-free Linux image."""
import asyncio
from dataclasses import dataclass
import hashlib
import json
import subprocess
import time
import uuid

from .contracts import Grant, Manifest, ToolResult, Usage, admit

LOG_LIMIT = 4096
INPUT_LIMIT = 65536


def docker(*args, **kwargs):
    return subprocess.run(["docker", *args], capture_output=True, check=True,
                          timeout=30, **kwargs)


@dataclass(frozen=True)
class Plugin:
    manifest: Manifest
    # Installed by the trusted application. Agent input travels only on stdin.
    script: str


class Worker:
    def __init__(self, image, plugins):
        config = json.loads(docker("image", "inspect", image).stdout)[0]
        if config["Os"] != "linux" or config["Config"].get("Volumes"):
            raise ValueError("requires volume-free Linux image")
        self.image = config["Id"]
        self.plugins = {}
        for plugin in plugins:
            key = (plugin.manifest.capability, plugin.manifest.version)
            if plugin.manifest.api_version != 1 or key in self.plugins:
                raise ValueError("incompatible_plugin")
            # Validate the installed script and interpreter before accepting work.
            docker("run", "--rm", "--network=none", "--read-only", "--user=65534:65534",
                   "--cap-drop=ALL", "--entrypoint=/bin/sh", self.image, "-n", "-c", plugin.script)
            self.plugins[key] = plugin

    async def invoke(self, request, grant: Grant | None, artifacts, timeout=5):
        plugin = self.plugins.get((request.capability, request.plugin_version))
        if plugin is None:
            raise ValueError("incompatible_plugin")
        admit(request, plugin.manifest, grant)
        data = await artifacts.read(request.input_ref, limit=INPUT_LIMIT)
        if len(data) > INPUT_LIMIT or hashlib.sha256(data).hexdigest() != request.input_ref.digest:
            raise ValueError("invalid_input")
        admit(request, plugin.manifest, grant)
        execution_id, status, code, log, elapsed = await asyncio.to_thread(
            self._execute, plugin, data, timeout)
        ref = await artifacts.store(request.project_id, execution_id, log)
        return ToolResult(operation_key=request.operation_key, execution_id=execution_id,
                          status=status, exit_code=code, log_ref=ref,
                          usage=Usage(elapsed_seconds=elapsed, log_bytes=len(log)))

    def _execute(self, plugin, data, timeout):
        if not 0 < timeout <= 30:
            raise ValueError("invalid wall-time limit")
        name = "aion-" + uuid.uuid4().hex
        # All writable work and captured output share one size-limited tmpfs.
        wrapper = '( /bin/sh -c "$1" ) > /work/log 2>&1; code=$?; head -c 4096 /work/log; exit "$code"'
        docker("create", "--name", name, "-i", "--read-only", "--network=none",
               "--cap-drop=ALL", "--security-opt=no-new-privileges", "--user=65534:65534",
               "--memory=64m", "--memory-swap=64m", "--cpus=0.5", "--pids-limit=32",
               "--ipc=none", "--log-driver=none", "--ulimit", "core=0",
               "--tmpfs", "/work:rw,noexec,nosuid,nodev,size=1048576,mode=1777",
               "--workdir=/work", "--entrypoint=/bin/sh", self.image, "-c", wrapper,
               "worker", plugin.script)
        started = time.monotonic()
        try:
            timed_out = False
            try:
                attached = subprocess.run(["docker", "start", "-ai", name], input=data,
                                          capture_output=True, timeout=timeout)
                log = attached.stdout[:LOG_LIMIT]
            except subprocess.TimeoutExpired as exc:
                timed_out = True
                subprocess.run(["docker", "kill", name], capture_output=True, timeout=15)
                log = (exc.stdout or b"")[:LOG_LIMIT]
            state = json.loads(docker("inspect", "--format", "{{json .State}}", name).stdout)
            if state["Status"] != "exited" or state["Error"]:
                raise RuntimeError("worker exit could not be confirmed")
            code = state["ExitCode"]
            status = "timeout" if timed_out else ("failed" if code else "succeeded")
            return name, status, code, log, time.monotonic() - started
        finally:
            docker("rm", "-f", name)
