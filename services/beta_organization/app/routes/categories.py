import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.deps import CurrentUser, get_current_user
from app.schemas.category import CategoryCreate, CategoryOut, CategoryUpdate
from app.services import category_service

router = APIRouter(prefix="/categories", tags=["categories"])


def require_owner(cu: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    if not getattr(cu, "is_owner", False):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="owner_only")
    return cu


@router.get("", response_model=list[CategoryOut])
async def list_categories(
    include_inactive: bool = False,
    q: str | None = Query(default=None, max_length=100),
    limit: int = Query(default=1000, ge=1, le=2000),
    offset: int = Query(default=0, ge=0),
    cu: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await category_service.list_categories(
        db, include_inactive=include_inactive, q=q, limit=limit, offset=offset
    )


@router.get("/{category_id}", response_model=CategoryOut)
async def get_category(
    category_id: uuid.UUID,
    cu: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await category_service.get_category(db, category_id)


# --- owner-only management endpoints ---

@router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
async def create_category(
    payload: CategoryCreate,
    cu: CurrentUser = Depends(require_owner),
    db: AsyncSession = Depends(get_db),
):
    return await category_service.create_category(db, payload)


@router.patch("/{category_id}", response_model=CategoryOut)
async def update_category(
    category_id: uuid.UUID,
    payload: CategoryUpdate,
    cu: CurrentUser = Depends(require_owner),
    db: AsyncSession = Depends(get_db),
):
    return await category_service.update_category(db, category_id, payload)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def deactivate_category(
    category_id: uuid.UUID,
    cu: CurrentUser = Depends(require_owner),
    db: AsyncSession = Depends(get_db),
):
    await category_service.deactivate_category(db, category_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)