import uuid
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

class BrandCreate(BaseModel):
    # forbid extra fields (raises ValueError if tenant_id is passed)
    # strip whitespace automatically
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=120)
    manufacturer: str = Field(default="", max_length=180)
    notes: str = ""
    active: bool = True

class BrandUpdate(BaseModel):
    # forbid extra fields (raises ValueError if tenant_id is passed)
    # strip whitespace automatically
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=120)
    manufacturer: str | None = Field(default=None, max_length=180)
    notes: str | None = None
    active: bool | None = None

class BrandOut(BaseModel):
    id: uuid.UUID
    name: str
    manufacturer: str
    notes: str
    active: bool
    created_at: datetime | None = None
    updated_at: datetime | None = None

    class Config:
        from_attributes = True