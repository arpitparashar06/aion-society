from datetime import datetime, timedelta, timezone

import pytest

from execution.contracts import AdmissionError, Grant, Manifest, ToolRequest, admit


@pytest.fixture
def proposal():
    return dict(project_id="project", run_id="run", task_id="task", agent_id="agent",
                operation_key="operation", attempt=1, capability="coding.check",
                plugin_version="1", input_ref=dict(project_id="project", artifact_id="src",
                version=1, digest="0" * 64, media_type="text/plain"))


def test_admission(proposal):
    manifest = Manifest(plugin_id="coding", version="1", api_version=1,
                        capability="coding.check", permission="execute.reviewed")
    request = ToolRequest.model_validate(proposal)
    grant = Grant(request_digest=request.fingerprint(), permission=manifest.permission,
                  reservation_id="reservation", expires_at=datetime.now(timezone.utc) + timedelta(minutes=1))
    assert admit(proposal, manifest, grant) == request
    for payload, plugin, decision, error in [
        ({**proposal, "grant": True}, manifest, grant, "invalid_schema"),
        (proposal, manifest, None, "denied"),
        ({**proposal, "agent_id": "other"}, manifest, grant, "denied"),
        (proposal, manifest.model_copy(update={"api_version": 2}), grant, "incompatible_plugin"),
    ]:
        with pytest.raises(AdmissionError, match=error):
            admit(payload, plugin, decision)
