from pydantic import BaseModel, ConfigDict


class StrictModel(BaseModel):
    """Request/response base: undefined fields are rejected (SERVICE-API-DETAILED 공통)."""

    model_config = ConfigDict(extra="forbid")
