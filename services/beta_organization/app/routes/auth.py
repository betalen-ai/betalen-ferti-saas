from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import re
from datetime import datetime, timedelta, timezone

from app.config import settings
from app.db import get_db
from app.models.tenant import Tenant
from app.models.org_user import OrgUser
from app.models.subscription import TenantSubscription
from app.schemas.auth import (
    LoginRequest,
    TokenResponse,
    SignupRequest,
    SignupResponse,
    RefreshRequest,
    LogoutRequest,
)
from app.services.auth_service import (
    authenticate_user,
    create_access_token,
    hash_password,
)
from app.services.refresh_service import (
    issue_refresh_token,
    rotate_refresh_token,
    revoke_refresh_token,
    REFRESH_DAYS,
)

router = APIRouter()

COOKIE_NAME = "refresh_token"


def _set_refresh_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        COOKIE_NAME,
        token,
        httponly=True,
        samesite="lax",
        secure=not getattr(settings, "DEBUG", True),
        path="/api/v1/auth",  # matches mounted prefix (was "/auth")
        max_age=REFRESH_DAYS * 86400,
    )


def _clean_mobile(raw: str) -> str:
    digits = re.sub(r"\D", "", raw)
    if digits.startswith("91") and len(digits) > 10:
        digits = digits[2:]
    if len(digits) != 10 or not re.match(r"^[6-9]", digits):
        raise HTTPException(
            status_code=422,
            detail="Invalid mobile number format. Must be 10 digits starting with 6-9.",
        )
    return f"+91{digits}"


@router.post("/signup", response_model=SignupResponse, status_code=201)
async def signup(
    payload: SignupRequest, response: Response, db: AsyncSession = Depends(get_db)
):
    email = str(payload.email).lower()
    phone = _clean_mobile(payload.mobile)

    exists = (
        await db.execute(select(OrgUser.id).where(OrgUser.email == email).limit(1))
    ).scalar_one_or_none()
    if exists:
        raise HTTPException(status.HTTP_409_CONFLICT, detail="email_already_registered")

    # v2: instant activation, no subdomain, no tenant.subscription_plan
    tenant = Tenant(name=payload.shop_name, status="ACTIVE")
    db.add(tenant)
    await db.flush()

    now = datetime.now(timezone.utc)
    trial_days = 180  # mirrors org.platform_settings.trial_days
    sub = TenantSubscription(
        tenant_id=tenant.id,
        plan_id="BASIC",  # must exist in org.subscription_plans.code
        status="TRIAL",
        start_at=now,
        current_period_end=now + timedelta(days=trial_days),
        trial_ends_at=now + timedelta(days=trial_days),
    )
    user = OrgUser(
        tenant_id=tenant.id,
        email=email,
        phone=phone,
        name=payload.owner_name,
        role="TENANT",  # one TENANT per tenant (partial unique index)
        password_hash=hash_password(payload.password),
        status="ACTIVE",
    )
    db.add_all([sub, user])
    await db.commit()
    await db.refresh(user)
    await db.refresh(tenant)

    token = create_access_token(user_id=user.id, tenant_id=tenant.id, email=user.email)
    refresh = await issue_refresh_token(db, user_id=user.id, tenant_id=tenant.id)
    _set_refresh_cookie(response, refresh)
    return SignupResponse(
        access_token=token,
        refresh_token=refresh,
        expires_in=settings.JWT_EXPIRE_MINUTES * 60,
    )


@router.post("/login", response_model=TokenResponse)
async def login(
    payload: LoginRequest, response: Response, db: AsyncSession = Depends(get_db)
):
    # v2: email is globally unique on org_users
    user = await authenticate_user(
        db, email=str(payload.email).lower(), password=payload.password
    )
    if not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="invalid_credentials")

    tenant = (
        await db.execute(select(Tenant).where(Tenant.id == user.tenant_id))
    ).scalar_one_or_none()
    if not tenant or (tenant.status or "").upper() != "ACTIVE":
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="invalid_credentials")

    token = create_access_token(
        user_id=user.id, tenant_id=user.tenant_id, email=user.email
    )
    refresh = await issue_refresh_token(db, user_id=user.id, tenant_id=user.tenant_id)
    _set_refresh_cookie(response, refresh)
    return TokenResponse(
        access_token=token,
        refresh_token=refresh,
        expires_in=settings.JWT_EXPIRE_MINUTES * 60,
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    request: Request,
    response: Response,
    payload: RefreshRequest | None = None,
    db: AsyncSession = Depends(get_db),
):
    raw = (payload.refresh_token if payload else None) or request.cookies.get(
        COOKIE_NAME
    )
    if not raw:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, detail="invalid_refresh_token"
        )

    rotated = await rotate_refresh_token(db, raw)
    if not rotated:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, detail="invalid_refresh_token"
        )
    old_session, new_raw = rotated

    user = (
        await db.execute(
            select(OrgUser).where(
                OrgUser.id == old_session.user_id, OrgUser.status == "ACTIVE"
            )
        )
    ).scalar_one_or_none()
    tenant = (
        await db.execute(select(Tenant).where(Tenant.id == old_session.tenant_id))
    ).scalar_one_or_none()
    if not user or not tenant or (tenant.status or "").upper() != "ACTIVE":
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, detail="invalid_refresh_token"
        )

    access = create_access_token(
        user_id=user.id, tenant_id=user.tenant_id, email=user.email
    )
    _set_refresh_cookie(response, new_raw)
    return TokenResponse(
        access_token=access,
        refresh_token=new_raw,
        expires_in=settings.JWT_EXPIRE_MINUTES * 60,
    )


@router.post("/logout", status_code=204)
async def logout(
    request: Request,
    response: Response,
    payload: LogoutRequest | None = None,
    db: AsyncSession = Depends(get_db),
):
    raw = (payload.refresh_token if payload else None) or request.cookies.get(
        COOKIE_NAME
    )
    if raw:
        await revoke_refresh_token(db, raw)
    response.delete_cookie(COOKIE_NAME, path="/api/v1/auth")
