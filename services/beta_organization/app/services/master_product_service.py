import uuid
from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.models.master_product import MasterProduct
from app.schemas.master_product import MasterProductCreate, MasterProductUpdate


async def list_master_products(
    db: AsyncSession,
    *,
    include_inactive: bool = False,
    q: str | None = None,
    grade: str | None = None,
    limit: int = 500,
    offset: int = 0,
):
    stmt = select(MasterProduct)
    if not include_inactive:
        stmt = stmt.where(MasterProduct.active.is_(True))
    if q:
        like = f"%{q.lower()}%"
        stmt = stmt.where(
            func.lower(MasterProduct.name).like(like)
            | func.lower(MasterProduct.grade).like(like)
            | func.lower(MasterProduct.hsn).like(like)
            | func.lower(MasterProduct.local_names).like(like)
        )
    if grade:
        stmt = stmt.where(func.lower(MasterProduct.grade) == grade.lower())
    stmt = (
        stmt.order_by(MasterProduct.name, MasterProduct.grade)
        .limit(limit)
        .offset(offset)
    )
    res = await db.execute(stmt)
    return res.scalars().all()


async def get_master_product(db: AsyncSession, mp_id: uuid.UUID):
    res = await db.execute(select(MasterProduct).where(MasterProduct.id == mp_id))
    obj = res.scalar_one_or_none()
    if not obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="master_product_not_found",
        )
    return obj


async def create_master_product(db: AsyncSession, payload: MasterProductCreate):
    obj = MasterProduct(
        name=payload.name,
        grade=payload.grade,
        hsn=payload.hsn,
        local_names=payload.local_names,
        active=payload.active,
    )
    db.add(obj)
    await db.commit()
    await db.refresh(obj)
    return obj


async def update_master_product(
    db: AsyncSession, mp_id: uuid.UUID, payload: MasterProductUpdate
):
    obj = await get_master_product(db, mp_id)
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    await db.commit()
    await db.refresh(obj)
    return obj


async def deactivate_master_product(db: AsyncSession, mp_id: uuid.UUID):
    await get_master_product(db, mp_id)
    await db.execute(
        update(MasterProduct)
        .where(MasterProduct.id == mp_id)
        .values(active=False)
    )
    await db.commit()