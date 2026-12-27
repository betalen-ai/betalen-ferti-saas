import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.deps import CurrentUser, get_current_user
from app.schemas.brand import BrandCreate, BrandOut, BrandUpdate
from app.services import brand_service

router = APIRouter(prefix="/brands", tags=["brands"])


def require_owner(cu: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    if not getattr(cu, "is_owner", False):  # adjust to your actual flag
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="owner_only")
    return cu


@router.get("", response_model=list[BrandOut])
async def list_brands(
    include_inactive: bool = False,
    q: str | None = Query(default=None, max_length=100),
    limit: int = Query(default=1000, ge=1, le=2000),
    offset: int = Query(default=0, ge=0),
    cu: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await brand_service.list_brands(
        db, include_inactive=include_inactive, q=q, limit=limit, offset=offset
    )


@router.get("/{brand_id}", response_model=BrandOut)
async def get_brand(
    brand_id: uuid.UUID,
    cu: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await brand_service.get_brand(db, brand_id)


# --- owner-only management endpoints ---

@router.post("", response_model=BrandOut, status_code=status.HTTP_201_CREATED)
async def create_brand(
    payload: BrandCreate,
    cu: CurrentUser = Depends(require_owner),
    db: AsyncSession = Depends(get_db),
):
    return await brand_service.create_brand(db, payload)


@router.patch("/{brand_id}", response_model=BrandOut)
async def update_brand(
    brand_id: uuid.UUID,
    payload: BrandUpdate,
    cu: CurrentUser = Depends(require_owner),
    db: AsyncSession = Depends(get_db),
):
    return await brand_service.update_brand(db, brand_id, payload)


@router.delete("/{brand_id}", status_code=status.HTTP_204_NO_CONTENT)
async def deactivate_brand(
    brand_id: uuid.UUID,
    cu: CurrentUser = Depends(require_owner),
    db: AsyncSession = Depends(get_db),
):
    await brand_service.deactivate_brand(db, brand_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)