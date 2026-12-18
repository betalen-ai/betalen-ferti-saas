import uuid
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class MasterProductCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=180)
    grade: str = Field(default="", max_length=80)
    hsn: str = Field(default="", max_length=32)
    local_names: str = Field(default="", max_length=255)
    active: bool = True


class MasterProductUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=180)
    grade: str | None = Field(default=None, max_length=80)
    hsn: str | None = Field(default=None, max_length=32)
    local_names: str | None = Field(default=None, max_length=255)
    active: bool | None = None


class MasterProductOut(BaseModel):
    id: uuid.UUID
    name: str
    grade: str
    hsn: str
    local_names: str
    active: bool
    created_at: datetime | None = None
    updated_at: datetime | None = None

    class Config:
        from_attributes = True