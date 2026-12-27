import uuid

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.pack import Pack
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate
from app.services.crud_base import commit_or_conflict, get_owned


async def _attach_packs(db: AsyncSession, products: list[Product]) -> list[Product]:
    """Populate `packs` on each Product without an ORM relationship."""
    if not products:
        return products
    product_ids = [p.id for p in products]
    rows = (await db.execute(
        select(Pack)
        .where(Pack.product_id.in_(product_ids))
        .order_by(Pack.created_at)
    )).scalars().all()

    by_product: dict[uuid.UUID, list[Pack]] = {}
    for pk in rows:
        by_product.setdefault(pk.product_id, []).append(pk)

    for p in products:
        p.packs = by_product.get(p.id, [])
    return products


async def list_products(
    db: AsyncSession,
    tenant_id: uuid.UUID,
    *,
    brand_id: uuid.UUID | None = None,
    category_id: uuid.UUID | None = None,
    include_inactive: bool = False,
    q: str | None = None,
    limit: int = 100,
    offset: int = 0,
):
    query = select(Product).where(Product.tenant_id == tenant_id)
    if not include_inactive:
        query = query.where(Product.active.is_(True))
    if brand_id:
        query = query.where(Product.brand_id == brand_id)
    if category_id:
        query = query.where(Product.category_id == category_id)
    if q:
        query = query.where(or_(Product.name.ilike(f"%{q}%"), Product.hsn.ilike(f"%{q}%")))
    result = await db.execute(query.order_by(Product.name).limit(limit).offset(offset))
    products = list(result.scalars().all())
    return await _attach_packs(db, products)


async def get_product(db: AsyncSession, tenant_id: uuid.UUID, product_id: uuid.UUID) -> Product:
    product = await get_owned(db, Product, product_id, tenant_id, "product_not_found")
    await _attach_packs(db, [product])
    return product


async def create_product(db: AsyncSession, tenant_id: uuid.UUID, payload: ProductCreate) -> Product:
    # Brand & Category are global (no tenant_id) — no ownership check needed.
    product = Product(tenant_id=tenant_id, **payload.model_dump(exclude={"tenant_id"}))
    db.add(product)
    await commit_or_conflict(db, "product_already_exists")
    await db.refresh(product)
    product.packs = []          # no packs yet
    return product


async def update_product(
    db: AsyncSession, tenant_id: uuid.UUID, product_id: uuid.UUID, payload: ProductUpdate
) -> Product:
    product = await get_owned(db, Product, product_id, tenant_id, "product_not_found")
    changes = payload.model_dump(exclude_unset=True, exclude_none=True, exclude={"tenant_id"})
    for field, value in changes.items():
        setattr(product, field, value)
    product.version += 1
    await commit_or_conflict(db, "product_already_exists")
    await db.refresh(product)
    await _attach_packs(db, [product])   # return current packs after save
    return product


async def deactivate_product(db: AsyncSession, tenant_id: uuid.UUID, product_id: uuid.UUID) -> None:
    product = await get_owned(db, Product, product_id, tenant_id, "product_not_found")
    product.active = False
    product.version += 1
    await db.commit()