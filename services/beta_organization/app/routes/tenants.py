# app/routes/tenant.py
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.deps import (
    CurrentUser,
    Page,
    get_current_user,
    require_super_admin,
)
from app.models.org_user import OrgUser
from app.models.tenant import Tenant
from app.schemas.tenant import (
    SubscriptionOut,
    TenantListOut,
    TenantOut,
    TenantSignupRequest,
    TenantSignupResponse,
    TenantUpdate,
)
from app.services.auth_service import create_access_token
from app.services.tenant_service import (
    get_subscription_for_tenant,
    signup_tenant,
    update_tenant as update_tenant_service,
)

router = APIRouter()


# ---- common helpers ----


async def _get(db: AsyncSession, tenant_id: uuid.UUID) -> Tenant:
    t = (
        await db.execute(select(Tenant).where(Tenant.id == tenant_id))
    ).scalar_one_or_none()

    if not t:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            detail="tenant_not_found",
        )
    return t


def _authorize(cu: CurrentUser, tenant_id: uuid.UUID) -> None:
    if not cu.is_super_admin and cu.tenant_id != tenant_id:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            detail="cross_tenant_forbidden",
        )


async def _to_out(db: AsyncSession, t: Tenant) -> TenantOut:
    out = TenantOut.model_validate(t)
    sub = await get_subscription_for_tenant(db, t.id)
    if sub:
        out.subscription = SubscriptionOut.model_validate(sub)
    return out


# ---- public: tenant signup ----


@router.post(
    "",
    response_model=TenantSignupResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_tenant(
    payload: TenantSignupRequest,
    db: AsyncSession = Depends(get_db),
):
    try:
        tenant = await signup_tenant(db, payload)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            detail="tenant_already_exists",
        )

    owner = (
        await db.execute(
            select(OrgUser).where(
                OrgUser.tenant_id == tenant.id,
                OrgUser.email == str(payload.owner_email),
            )
        )
    ).scalar_one()

    token = create_access_token(
        user_id=owner.id,
        tenant_id=tenant.id,
        email=owner.email,
    )

    return TenantSignupResponse(
        tenant=await _to_out(db, tenant),
        access_token=token,
    )


# ---- authenticated: current tenant ----


@router.get("/me", response_model=TenantOut)
async def my_tenant(
    db: AsyncSession = Depends(get_db),
    cu: CurrentUser = Depends(get_current_user),
):
    if cu.tenant_id is None:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            detail="no_tenant_on_token",
        )
    return await _to_out(db, await _get(db, cu.tenant_id))


# ---- super admin: list tenants ----


@router.get("", response_model=TenantListOut)
async def list_tenants(
    q: str | None = None,
    status_filter: str | None = Query(None, alias="status"),
    page: Page = Depends(),
    db: AsyncSession = Depends(get_db),
    _: CurrentUser = Depends(require_super_admin),
):
    filters = []

    if q:
        filters.append(Tenant.name.ilike(f"%{q}%"))

    if status_filter:
        filters.append(Tenant.status == status_filter)

    total = (
        await db.execute(select(func.count()).select_from(Tenant).where(*filters))
    ).scalar_one()

    rows = (
        (
            await db.execute(
                select(Tenant)
                .where(*filters)
                .order_by(Tenant.created_at.desc())
                .limit(page.limit)
                .offset(page.offset)
            )
        )
        .scalars()
        .all()
    )

    return TenantListOut(
        tenants=[await _to_out(db, t) for t in rows],
        total=total,
        limit=page.limit,
        offset=page.offset,
    )


# ---- authenticated: get tenant by ID ----


@router.get("/{tenant_id}", response_model=TenantOut)
async def get_tenant(
    tenant_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    cu: CurrentUser = Depends(get_current_user),
):
    _authorize(cu, tenant_id)
    return await _to_out(db, await _get(db, tenant_id))


# ---- authenticated: update tenant ----


@router.patch("/{tenant_id}", response_model=TenantOut)
async def update_tenant_api(
    tenant_id: uuid.UUID,
    payload: TenantUpdate,
    db: AsyncSession = Depends(get_db),
    cu: CurrentUser = Depends(get_current_user),
):
    _authorize(cu, tenant_id)

    if not cu.is_super_admin and cu.role not in (
        "TENANT",
        "OWNER",
        "ADMIN",
    ):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            detail="insufficient_role",
        )

    t = await update_tenant_service(
        db=db,
        tenant_id=tenant_id,
        payload=payload,
    )
    return await _to_out(db, t)


# ---- tenant status management ----


async def _set_status(
    db: AsyncSession,
    tenant_id: uuid.UUID,
    new_status: str,
    reason: str | None = None,
) -> Tenant:
    tenant = await _get(db, tenant_id)
    tenant.status = new_status
    if reason is not None:
        tenant.suspended_reason = reason
    await db.commit()
    await db.refresh(tenant)
    return tenant


@router.post("/{tenant_id}/suspend", response_model=TenantOut)
async def suspend_tenant(
    tenant_id: uuid.UUID,
    reason: str | None = None,
    db: AsyncSession = Depends(get_db),
    _: CurrentUser = Depends(require_super_admin),
):
    return await _to_out(
        db,
        await _set_status(db, tenant_id, "suspended", reason),
    )


@router.post("/{tenant_id}/activate", response_model=TenantOut)
async def activate_tenant(
    tenant_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: CurrentUser = Depends(require_super_admin),
):
    return await _to_out(db, await _set_status(db, tenant_id, "active"))


@router.delete("/{tenant_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tenant(
    tenant_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: CurrentUser = Depends(require_super_admin),
):
    """Soft delete: status -> deleted."""
    await _set_status(db, tenant_id, "deleted")
    return None
