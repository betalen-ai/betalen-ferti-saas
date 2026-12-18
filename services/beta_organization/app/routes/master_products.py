import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.deps import CurrentUser, get_current_user
from app.schemas.master_product import (
    MasterProductCreate,
    MasterProductOut,
    MasterProductUpdate,
)
from app.services import master_product_service

router = APIRouter(prefix="/master-products", tags=["master-products"])


def require_owner(cu: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    if not getattr(cu, "is_owner", False):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="owner_only")
    return cu


@router.get("", response_model=list[MasterProductOut])
async def list_master_products(
    include_inactive: bool = False,
    q: str | None = Query(default=None, max_length=100),
    grade: str | None = Query(default=None, max_length=80),
    limit: int = Query(default=500, ge=1, le=2000),
    offset: int = Query(default=0, ge=0),
    cu: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await master_product_service.list_master_products(
        db,
        include_inactive=include_inactive,
        q=q,
        grade=grade,
        limit=limit,
        offset=offset,
    )


@router.get("/{mp_id}", response_model=MasterProductOut)
async def get_master_product(
    mp_id: uuid.UUID,
    cu: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await master_product_service.get_master_product(db, mp_id)


@router.post("", response_model=MasterProductOut, status_code=status.HTTP_201_CREATED)
async def create_master_product(
    payload: MasterProductCreate,
    cu: CurrentUser = Depends(require_owner),
    db: AsyncSession = Depends(get_db),
):
    return await master_product_service.create_master_product(db, payload)


@router.patch("/{mp_id}", response_model=MasterProductOut)
async def update_master_product(
    mp_id: uuid.UUID,
    payload: MasterProductUpdate,
    cu: CurrentUser = Depends(require_owner),
    db: AsyncSession = Depends(get_db),
):
    return await master_product_service.update_master_product(db, mp_id, payload)


@router.delete("/{mp_id}", status_code=status.HTTP_204_NO_CONTENT)
async def deactivate_master_product(
    mp_id: uuid.UUID,
    cu: CurrentUser = Depends(require_owner),
    db: AsyncSession = Depends(get_db),
):
    await master_product_service.deactivate_master_product(db, mp_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)