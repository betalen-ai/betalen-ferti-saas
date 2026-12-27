import uuid
from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate


async def list_categories(
    db: AsyncSession,
    *,
    include_inactive: bool = False,
    q: str | None = None,
    limit: int = 2000,
    offset: int = 0,
):
    stmt = select(Category)
    if not include_inactive:
        stmt = stmt.where(Category.active.is_(True))
    if q:
        stmt = stmt.where(func.lower(Category.name).like(f"%{q.lower()}%"))
    stmt = stmt.order_by(Category.name).limit(limit).offset(offset)
    res = await db.execute(stmt)
    return res.scalars().all()


async def get_category(db: AsyncSession, category_id: uuid.UUID):
    res = await db.execute(select(Category).where(Category.id == category_id))
    obj = res.scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="category_not_found")
    return obj


async def create_category(db: AsyncSession, payload: CategoryCreate):
    obj = Category(
        name=payload.name,
        product_type=payload.product_type,
        active=payload.active,
    )
    db.add(obj)
    await db.commit()
    await db.refresh(obj)
    return obj


async def update_category(db: AsyncSession, category_id: uuid.UUID, payload: CategoryUpdate):
    obj = await get_category(db, category_id)
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    await db.commit()
    await db.refresh(obj)
    return obj


async def deactivate_category(db: AsyncSession, category_id: uuid.UUID):
    await get_category(db, category_id)
    await db.execute(
        update(Category).where(Category.id == category_id).values(active=False)
    )
    await db.commit()