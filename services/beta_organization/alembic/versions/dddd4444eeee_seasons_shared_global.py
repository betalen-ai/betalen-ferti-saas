"""seasons_shared_global

Revision ID: dddd4444eeee
Revises: bbbb2222cccc   # master_products migration
Create Date: 2024-05-24 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
import uuid
from datetime import date

revision = "dddd4444eeee"
down_revision = "bbbb2222cccc"
branch_labels = None
depends_on = None


def _season_seeds():
    """Build season rows for the current year and next year."""
    y = date.today().year
    rows = []

    # ---- Current year + next year ----
    for year in (y, y + 1):
        # Kharif: June – October
        rows.append({
            "id": uuid.uuid4(),
            "name": f"Kharif {year}",
            "start_date": date(year, 6, 1),
            "end_date": date(year, 10, 31),
            "default_cash_discount": 2.00,
            "default_credit_interest_per_month": 1.50,
            "due_date": date(year, 11, 30),
            "grace_days": 15,
            "late_interest_per_day": 0.0500,
        })
        # Rabi: November – March (crosses into next year)
        rows.append({
            "id": uuid.uuid4(),
            "name": f"Rabi {year}",
            "start_date": date(year, 11, 1),
            "end_date": date(year + 1, 3, 31),
            "default_cash_discount": 2.50,
            "default_credit_interest_per_month": 1.50,
            "due_date": date(year + 1, 4, 30),
            "grace_days": 15,
            "late_interest_per_day": 0.0500,
        })
        # Zaid (summer): April – June
        rows.append({
            "id": uuid.uuid4(),
            "name": f"Zaid {year}",
            "start_date": date(year, 4, 1),
            "end_date": date(year, 6, 30),
            "default_cash_discount": 3.00,
            "default_credit_interest_per_month": 1.50,
            "due_date": date(year, 7, 31),
            "grace_days": 10,
            "late_interest_per_day": 0.0500,
        })

    return rows


def upgrade() -> None:
    op.execute("DROP TABLE IF EXISTS ferti.seasons CASCADE")

    op.create_table(
        "seasons",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False, index=True),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.Column("default_cash_discount", sa.Numeric(7, 2), nullable=False, server_default="0"),
        sa.Column("default_credit_interest_per_month", sa.Numeric(7, 2), nullable=False, server_default="0"),
        sa.Column("due_date", sa.Date(), nullable=True),
        sa.Column("grace_days", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("late_interest_per_day", sa.Numeric(7, 4), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name", name="uq_ferti_season_name"),
        schema="ferti",
    )

    table = sa.table(
        "seasons",
        sa.column("id", sa.Uuid),
        sa.column("name", sa.String),
        sa.column("start_date", sa.Date),
        sa.column("end_date", sa.Date),
        sa.column("default_cash_discount", sa.Numeric),
        sa.column("default_credit_interest_per_month", sa.Numeric),
        sa.column("due_date", sa.Date),
        sa.column("grace_days", sa.Integer),
        sa.column("late_interest_per_day", sa.Numeric),
        schema="ferti",
    )

    seen = set()
    seed = []
    for row in _season_seeds():
        key = (row["name"], row["start_date"], row["end_date"])
        if key in seen:
            continue
        seen.add(key)
        seed.append(row)

    op.bulk_insert(table, seed)


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS ferti.seasons CASCADE")