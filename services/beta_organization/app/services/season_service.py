import uuid
from datetime import date
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.season import Season
from app.schemas.season import SeasonCreate, SeasonUpdate
from app.services.crud_base import commit_or_conflict


async def list_seasons(
    db: AsyncSession,
    *,
    q: str | None = None,
    year: int | None = None,
    limit: int = 100,
    offset: int = 0,
):
    query = select(Season)
    if q:
        query = query.where(Season.name.ilike(f"%{q}%"))
    if year is not None:
        query = query.where(
            (Season.start_date <= date(year, 12, 31))
            & (Season.end_date >= date(year, 1, 1))
        )
    result = await db.execute(query.order_by(Season.start_date.desc()).limit(limit).offset(offset))
    return result.scalars().all()


async def get_season(db: AsyncSession, season_id: uuid.UUID) -> Season:
    res = await db.execute(select(Season).where(Season.id == season_id))
    obj = res.scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="season_not_found")
    return obj


async def create_season(db: AsyncSession, payload: SeasonCreate) -> Season:
    season = Season(**payload.model_dump())
    db.add(season)
    await commit_or_conflict(db, "season_name_already_exists")
    await db.refresh(season)
    return season


async def update_season(db: AsyncSession, season_id: uuid.UUID, payload: SeasonUpdate) -> Season:
    season = await get_season(db, season_id)
    for field, value in payload.model_dump(exclude_unset=True, exclude_none=True).items():
        setattr(season, field, value)
    await commit_or_conflict(db, "season_name_already_exists")
    await db.refresh(season)
    return season


async def deactivate_season(db: AsyncSession, season_id: uuid.UUID) -> None:
    """Kept for parity with brands/categories; seasons have no `active` flag today,
    so this is a hard delete when called."""
    season = await get_season(db, season_id)
    await db.delete(season)
    await db.commit()