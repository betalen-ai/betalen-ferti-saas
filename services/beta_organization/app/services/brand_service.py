import uuid
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.brand import Brand
from app.schemas.brand import BrandCreate, BrandUpdate
from app.services.crud_base import commit_or_conflict

async def list_brands(
    db: AsyncSession,
    *,
    include_inactive: bool = False,
    q: str | None = None,
    limit: int = 100,
    offset: int = 0,
):
    # Notice: No tenant_id filter here
    query = select(Brand)
    
    if not include_inactive:
        query = query.where(Brand.active.is_(True))
    if q:
        query = query.where(or_(Brand.name.ilike(f"%{q}%"), Brand.manufacturer.ilike(f"%{q}%")))
        
    result = await db.execute(query.order_by(Brand.name).limit(limit).offset(offset))
    return result.scalars().all()

async def get_brand(db: AsyncSession, brand_id: uuid.UUID) -> Brand:
    brand = await db.get(Brand, brand_id)
    if not brand:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="brand_not_found")
    return brand

async def create_brand(db: AsyncSession, payload: BrandCreate) -> Brand:
    # No tenant_id passed to the model
    brand = Brand(**payload.model_dump())
    db.add(brand)
    await commit_or_conflict(db, "brand_name_already_exists")
    await db.refresh(brand)
    return brand

async def update_brand(db: AsyncSession, brand_id: uuid.UUID, payload: BrandUpdate) -> Brand:
    brand = await get_brand(db, brand_id)
    for field, value in payload.model_dump(exclude_unset=True, exclude_none=True).items():
        setattr(brand, field, value)
    await commit_or_conflict(db, "brand_name_already_exists")
    await db.refresh(brand)
    return brand

async def deactivate_brand(db: AsyncSession, brand_id: uuid.UUID) -> None:
    brand = await get_brand(db, brand_id)
    brand.active = False
    await db.commit()