import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class SeasonCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    start_date: date
    end_date: date
    default_cash_discount: Annotated[Decimal, Field(ge=0, max_digits=7, decimal_places=2)] = Decimal("0")
    default_credit_interest_per_month: Annotated[Decimal, Field(ge=0, max_digits=7, decimal_places=2)] = Decimal("0")
    due_date: date | None = None
    grace_days: int = Field(default=0, ge=0)
    late_interest_per_day: Annotated[Decimal, Field(ge=0, max_digits=7, decimal_places=4)] = Decimal("0")


class SeasonUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=100)
    start_date: date | None = None
    end_date: date | None = None
    default_cash_discount: Annotated[Decimal, Field(ge=0, max_digits=7, decimal_places=2)] | None = None
    default_credit_interest_per_month: Annotated[Decimal, Field(ge=0, max_digits=7, decimal_places=2)] | None = None
    due_date: date | None = None
    grace_days: int | None = Field(default=None, ge=0)
    late_interest_per_day: Annotated[Decimal, Field(ge=0, max_digits=7, decimal_places=4)] | None = None


class SeasonOut(BaseModel):
    id: uuid.UUID
    name: str
    start_date: date
    end_date: date
    default_cash_discount: Decimal
    default_credit_interest_per_month: Decimal
    due_date: date | None = None
    grace_days: int
    late_interest_per_day: Decimal
    created_at: datetime | None = None
    updated_at: datetime | None = None

    class Config:
        from_attributes = True