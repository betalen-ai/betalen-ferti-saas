
import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, EmailStr, Field


class TenantSignupRequest(BaseModel):
    tenant_name: str = Field(min_length=2, max_length=120)
    subdomain: str = Field(
        min_length=2,
        max_length=40,
        pattern=r"^[a-z0-9-]+$"
    )
    owner_email: EmailStr
    owner_password: str = Field(min_length=8, max_length=128)
    owner_full_name: str | None = None


class TenantUpdate(BaseModel):
    # Basic details
    name: str | None = Field(default=None, min_length=2, max_length=120)
    subdomain: str | None = Field(
        default=None,
        min_length=2,
        max_length=40,
        pattern=r"^[a-z0-9-]+$"
    )

    # Business details
    address: str | None = None
    gstin: str | None = Field(default=None, max_length=15)
    phone: str | None = Field(default=None, max_length=24)
    logo_url: str | None = Field(default=None, max_length=500)
    shop_types: list[str] | None = None
    pan: str | None = Field(default=None, max_length=10)

    # Address details
    address_line: str | None = None
    village_town: str | None = Field(default=None, max_length=120)
    mandal_taluk: str | None = Field(default=None, max_length=120)
    district: str | None = Field(default=None, max_length=120)
    state: str | None = Field(default=None, max_length=80)
    pincode: str | None = Field(default=None, max_length=6)

    # Location
    latitude: Decimal | None = None
    longitude: Decimal | None = None

    # Business experience
    years_in_business: int | None = None
    farmers_served_range: str | None = Field(default=None, max_length=40)
    current_system: str | None = Field(default=None, max_length=40)

    # Referral details
    referral_code: str | None = Field(default=None, max_length=80)
    heard_from: str | None = Field(default=None, max_length=120)

    # Licences
    fertilizer_licence_no: str | None = Field(default=None, max_length=120)
    fertilizer_licence_expiry: date | None = None

    pesticide_licence_no: str | None = Field(default=None, max_length=120)
    pesticide_licence_expiry: date | None = None

    seed_licence_no: str | None = Field(default=None, max_length=120)
    seed_licence_expiry: date | None = None

    # Preferences
    language: str | None = Field(default=None, max_length=8)
    alternate_mobile: str | None = Field(default=None, max_length=24)

    # Consent
    consent_terms_version: str | None = Field(default=None, max_length=40)
    consent_whatsapp: bool | None = None


class TenantOut(BaseModel):
    # Primary details
    id: uuid.UUID
    name: str
    subdomain: str | None = None
    subscription_plan: str = "free"
    status: str = "PENDING_REVIEW"
    created_at: datetime | None = None

    # Business details
    address: str | None = None
    gstin: str | None = None
    phone: str | None = None
    logo_url: str | None = None
    shop_types: list[str] = []
    pan: str | None = None

    # Address details
    address_line: str | None = None
    village_town: str | None = None
    mandal_taluk: str | None = None
    district: str | None = None
    state: str | None = None
    pincode: str | None = None

    # Location
    latitude: Decimal | None = None
    longitude: Decimal | None = None

    # Business experience
    years_in_business: int | None = None
    farmers_served_range: str | None = None
    current_system: str | None = None

    # Referral details
    referral_code: str | None = None
    heard_from: str | None = None

    # Licences
    fertilizer_licence_no: str | None = None
    fertilizer_licence_expiry: date | None = None

    pesticide_licence_no: str | None = None
    pesticide_licence_expiry: date | None = None

    seed_licence_no: str | None = None
    seed_licence_expiry: date | None = None

    # Preferences
    language: str = "en"
    alternate_mobile: str | None = None

    # Review details
    submitted_at: datetime | None = None
    reviewed_at: datetime | None = None
    reviewed_by: uuid.UUID | None = None
    review_reason: str | None = None

    # Status timestamps
    approved_at: datetime | None = None
    suspended_at: datetime | None = None
    closed_at: datetime | None = None

    # Reference and consent
    reference_no: str | None = None
    consent_terms_version: str | None = None
    consent_at: datetime | None = None
    consent_ip: str | None = None
    consent_whatsapp: bool = False

    # Audit
    version: int = 1
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class TenantSignupResponse(BaseModel):
    tenant: TenantOut
    access_token: str
    token_type: str = "bearer"


class TenantListOut(BaseModel):
    tenants: list[TenantOut]
    total: int
    limit: int
    offset: int


class SubdomainCheckOut(BaseModel):
    subdomain: str
    available: bool
