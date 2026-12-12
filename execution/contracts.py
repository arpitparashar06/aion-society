"""Version-one boundary for reviewed local tools."""
import hashlib
import json
from datetime import datetime, timezone
from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, ValidationError

Id = Annotated[str, Field(min_length=1, max_length=128)]
Digest = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    schema_version: Literal[1] = 1


class ArtifactRef(Contract):
    project_id: Id
    artifact_id: Id
    version: int = Field(ge=1)
    digest: Digest
    media_type: Id


class Manifest(Contract):
    plugin_id: Id
    version: Id
    api_version: int
    capability: Id
    permission: Id


class ToolRequest(Contract):
    project_id: Id
    run_id: Id
    task_id: Id
    agent_id: Id
    operation_key: Id
    attempt: int = Field(ge=1)
    capability: Id
    plugin_version: Id
    input_ref: ArtifactRef

    def fingerprint(self):
        data = self.model_dump(mode="json", exclude={"attempt"})
        return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


class Grant(Contract):
    request_digest: Digest
    permission: Id
    reservation_id: Id
    expires_at: AwareDatetime


class Usage(Contract):
    elapsed_seconds: float = Field(ge=0)
    log_bytes: int = Field(ge=0)


class ToolResult(Contract):
    operation_key: Id
    execution_id: Id
    status: Literal["succeeded", "failed", "timeout"]
    exit_code: int
    usage: Usage
    log_ref: ArtifactRef


class ValidationResult(Contract):
    criterion: Id
    outcome: Literal["pass", "fail", "inconclusive"]
    evidence: tuple[ArtifactRef, ...]
    reason: str


class AdmissionError(ValueError):
    pass


def admit(payload, manifest: Manifest, grant: Grant | None) -> ToolRequest:
    """Caller supplies the trusted kernel response separately from agent data."""
    try:
        request = ToolRequest.model_validate(payload)
    except ValidationError as exc:
        raise AdmissionError("invalid_schema") from exc
    if manifest.api_version != 1 or (request.capability, request.plugin_version) != (
        manifest.capability, manifest.version
    ):
        raise AdmissionError("incompatible_plugin")
    if (grant is None or grant.expires_at <= datetime.now(timezone.utc)
            or grant.request_digest != request.fingerprint()
            or grant.permission != manifest.permission
            or request.input_ref.project_id != request.project_id):
        raise AdmissionError("denied")
    return request
