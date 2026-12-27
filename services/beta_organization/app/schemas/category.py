import uuid
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class CategoryCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=120)
    product_type: str = Field(min_length=1, max_length=16)
    active: bool = True


class CategoryUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=120)
    product_type: str | None = Field(default=None, min_length=1, max_length=16)
    active: bool | None = None


class CategoryOut(BaseModel):
    id: uuid.UUID
    name: str
    product_type: str
    active: bool
    created_at: datetime | None = None
    updated_at: datetime | None = None

    class Config:
        from_attributes = True