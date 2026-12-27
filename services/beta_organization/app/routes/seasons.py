import uuid

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.deps import CurrentUser, get_current_user
from app.schemas.season import SeasonCreate, SeasonOut, SeasonUpdate
from app.services import season_service

router = APIRouter(prefix="/seasons", tags=["seasons"])


@router.get("", response_model=list[SeasonOut])
async def list_seasons(
    q: str | None = Query(default=None, max_length=100),
    year: int | None = Query(default=None, ge=2000, le=2100),
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    cu: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await season_service.list_seasons(
        db, q=q, year=year, limit=limit, offset=offset,
    )


@router.get("/{season_id}", response_model=SeasonOut)
async def get_season(
    season_id: uuid.UUID,
    cu: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await season_service.get_season(db, season_id)


@router.post("", response_model=SeasonOut, status_code=status.HTTP_201_CREATED)
async def create_season(
    payload: SeasonCreate,
    cu: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await season_service.create_season(db, payload)


@router.patch("/{season_id}", response_model=SeasonOut)
async def update_season(
    season_id: uuid.UUID,
    payload: SeasonUpdate,
    cu: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await season_service.update_season(db, season_id, payload)


@router.delete("/{season_id}", status_code=status.HTTP_204_NO_CONTENT)
async def deactivate_season(
    season_id: uuid.UUID,
    cu: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await season_service.deactivate_season(db, season_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)