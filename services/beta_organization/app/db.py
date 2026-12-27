from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.config import settings


def _build_engine():
    """Create the async engine, converting sslmode→connect_args for asyncpg."""
    url = settings.DATABASE_URL
    connect_args = {}

    if "sslmode=" in url:
        base, _, query = url.partition("?")
        kept = []
        for pair in query.split("&"):
            if pair.startswith("sslmode="):
                connect_args["ssl"] = True
                continue
            if pair:
                kept.append(pair)
        url = base + (("?" + "&".join(kept)) if kept else "")

    return create_async_engine(url, echo=False, connect_args=connect_args)


engine = _build_engine()
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db():
    async with SessionLocal() as s:
        yield s
