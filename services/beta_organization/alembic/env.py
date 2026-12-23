import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool, text
from sqlalchemy.ext.asyncio import create_async_engine

from app.config import settings
from app.models.base import Base
import app.models  # noqa: F401

config = context.config
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

TARGET_SCHEMAS = ["ferti", "org"]
VERSION_SCHEMA = "public"
VERSION_TABLE = "alembic_version_beta_organization"


def include_name(name, type_, parent_names):
    if type_ == "schema":
        return name in TARGET_SCHEMAS + [VERSION_SCHEMA]
    elif type_ == "table":
        return parent_names.get("schema_name") in TARGET_SCHEMAS
    return True


def run_migrations_offline() -> None:
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        include_schemas=True,
        include_name=include_name,
        version_table_schema=VERSION_SCHEMA,
        version_table=VERSION_TABLE,
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection) -> None:
    for schema in TARGET_SCHEMAS:
        connection.execute(text(f"CREATE SCHEMA IF NOT EXISTS {schema}"))

    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        include_schemas=True,
        include_name=include_name,
        version_table_schema=VERSION_SCHEMA,
        version_table=VERSION_TABLE,
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def _build_url_and_connect_args(raw_url: str):
    """Strip libpq-only params asyncpg rejects (like sslmode); translate SSL to connect_args."""
    url = raw_url
    connect_args = {}

    # Neon / cloud DBs usually have ?sslmode=require — asyncpg rejects this kwarg.
    if "sslmode=" in url:
        base, _, query = url.partition("?")
        kept = []
        for pair in query.split("&"):
            if pair.startswith("sslmode="):
                # sslmode=require / verify-full etc → asyncpg ssl=True (verify-full)
                connect_args["ssl"] = True
                continue
            if pair:
                kept.append(pair)
        url = base + (("?" + "&".join(kept)) if kept else "")

    return url, connect_args


async def run_async_migrations() -> None:
    url, connect_args = _build_url_and_connect_args(settings.DATABASE_URL)
    connectable = create_async_engine(
        url,
        poolclass=pool.NullPool,
        connect_args=connect_args,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
        await connection.commit()
    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_async_migrations())
