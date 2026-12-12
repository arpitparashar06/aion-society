import asyncio
from unittest.mock import AsyncMock

import pytest

from execution.contracts import AdmissionError
from execution.worker import Worker
from profiles.coding.gateway import CodingGateway, ROOT, reviewed_plugin
from test_worker import FixtureArtifacts, authorize, proposal


def test_approved_denied_replayed(tmp_path):
    async def exercise():
        sink = FixtureArtifacts()
        source = await sink.store("project", "reviewed", (ROOT / "reviewed.sh").read_bytes())
        request = proposal(source, "coding.check")
        worker = Worker("alpine:latest", [reviewed_plugin()])
        worker.invoke = AsyncMock(wraps=worker.invoke)
        policy = AsyncMock(return_value=None)
        path = tmp_path / "receipts.sqlite"
        gateway = CodingGateway(path, worker, sink, policy)
        with pytest.raises(AdmissionError, match="denied"):
            await gateway.invoke(request)
        worker.invoke.assert_not_awaited()
        policy.return_value = authorize(request)
        original = await gateway.invoke(request)
        assert (await gateway.validate(original)).outcome == "pass"
        restarted = CodingGateway(path, worker, sink, policy)
        assert await restarted.invoke(request.model_copy(update={"attempt": 2})) == original
        worker.invoke.assert_awaited_once()
        changed = request.model_copy(update={"task_id": "other"})
        policy.return_value = authorize(changed)
        with pytest.raises(ValueError, match="operation_conflict"):
            await restarted.invoke(changed)
        policy.return_value = None
        with pytest.raises(AdmissionError, match="denied"):
            await restarted.invoke(request)
        worker.invoke.assert_awaited_once()

    asyncio.run(exercise())
