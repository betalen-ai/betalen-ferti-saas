"""v2: instant activation, 6-month trial, subscription enforcement

Revision ID: v2b8c9d0e1f2
Revises: v2a3b4c5d6e7
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "v2b8c9d0e1f2"
down_revision: Union[str, None] = "v2a3b4c5d6e7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _columns(table: str) -> set:
    inspector = sa.inspect(op.get_bind())
    return {c["name"] for c in inspector.get_columns(table, schema="org")}


def _add_missing(table: str, specs: list, existing: set) -> None:
    for name, type_, nullable, default in specs:
        if name not in existing:
            op.add_column(
                table,
                sa.Column(
                    name,
                    type_,
                    nullable=nullable,
                    server_default=sa.text(default) if default else None,
                ),
                schema="org",
            )


def _add_unique(table: str, constraint: str, column: str) -> None:
    op.execute(f"""
    DO $$
    BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM pg_constraint
            WHERE conname = '{constraint}' AND conrelid = 'org.{table}'::regclass
        ) THEN
            ALTER TABLE org.{table} ADD CONSTRAINT {constraint} UNIQUE ({column});
        END IF;
    END $$;
    """)


def upgrade() -> None:
    # --- 1. org.tenants ---
    op.execute(
        "ALTER TABLE org.tenants DROP CONSTRAINT IF EXISTS org_tenants_subdomain_key"
    )
    existing_tenant_cols = _columns("tenants")
    for col in ["subdomain", "subscription_plan"]:
        if col in existing_tenant_cols:
            op.drop_column("tenants", col, schema="org")

    tenant_cols = [
        ("reference_no", sa.String(40), True, None),
        ("shop_types", postgresql.ARRAY(sa.String()), False, "ARRAY[]::varchar[]"),
        ("gstin", sa.String(15), True, None),
        ("pan", sa.String(10), True, None),
        ("address_line", sa.Text(), True, None),
        ("village_town", sa.String(120), True, None),
        ("mandal_taluk", sa.String(120), True, None),
        ("district", sa.String(120), True, None),
        ("state", sa.String(80), True, None),
        ("pincode", sa.String(6), True, None),
        ("latitude", postgresql.JSONB(astext_type=sa.Text()), True, None),
        ("longitude", postgresql.JSONB(astext_type=sa.Text()), True, None),
        ("years_in_business", sa.Integer(), True, None),
        ("farmers_served_range", sa.String(40), True, None),
        ("current_system", sa.String(40), True, None),
        ("referral_code", sa.String(80), True, None),
        ("heard_from", sa.String(120), True, None),
        ("fertilizer_licence_no", sa.String(120), True, None),
        ("fertilizer_licence_expiry", sa.Date(), True, None),
        ("pesticide_licence_no", sa.String(120), True, None),
        ("pesticide_licence_expiry", sa.Date(), True, None),
        ("seed_licence_no", sa.String(120), True, None),
        ("seed_licence_expiry", sa.Date(), True, None),
        ("language", sa.String(8), False, "'en'"),
        ("registered_at", sa.DateTime(timezone=True), False, "now()"),
        ("suspended_at", sa.DateTime(timezone=True), True, None),
        ("suspended_reason", sa.Text(), True, None),
        ("closed_at", sa.DateTime(timezone=True), True, None),
        ("consent_terms_version", sa.String(40), True, None),
        ("consent_at", sa.DateTime(timezone=True), True, None),
        ("consent_ip", sa.String(64), True, None),
        ("version", sa.Integer(), False, "1"),
    ]
    _add_missing("tenants", tenant_cols, existing_tenant_cols)
    _add_unique("tenants", "uq_org_tenant_reference_no", "reference_no")

    # --- 2. org.org_users ---
    for constraint in [
        "uq_org_user_email",
        "uq_org_user_tenant_email",
        "uq_org_user_tenant_phone",
    ]:
        op.execute(f"ALTER TABLE org.org_users DROP CONSTRAINT IF EXISTS {constraint}")

    existing_user_cols = _columns("org_users")
    user_cols = [
        ("role", sa.String(24), False, "'STAFF'"),
        ("name", sa.String(120), True, None),
        ("email", sa.String(255), True, None),
        ("email_verified", sa.Boolean(), False, "false"),
        ("phone", sa.String(24), True, None),
        ("phone_verified", sa.Boolean(), False, "false"),
        ("password_hash", sa.String(255), True, None),
        ("permissions", postgresql.ARRAY(sa.String()), False, "ARRAY[]::varchar[]"),
        ("role_template_id", postgresql.UUID(as_uuid=True), True, None),
        ("status", sa.String(24), False, "'ACTIVE'"),
        ("created_by", postgresql.UUID(as_uuid=True), True, None),
        ("failed_login_count", sa.Integer(), False, "0"),
        ("locked_until", sa.DateTime(timezone=True), True, None),
        ("last_login_at", sa.DateTime(timezone=True), True, None),
        ("password_changed_at", sa.DateTime(timezone=True), True, None),
    ]
    _add_missing("org_users", user_cols, existing_user_cols)

    if "full_name" in existing_user_cols:
        op.execute(
            "UPDATE org.org_users SET name = LEFT(full_name, 120) WHERE name IS NULL"
        )
    if "is_super_admin" in existing_user_cols:
        op.execute("""
        UPDATE org.org_users SET role = 'TENANT'
        WHERE id IN (
            SELECT DISTINCT ON (u.tenant_id) u.id
            FROM org.org_users u
            WHERE u.is_super_admin
              AND NOT EXISTS (
                  SELECT 1 FROM org.org_users o
                  WHERE o.tenant_id = u.tenant_id AND o.role = 'TENANT'
              )
            ORDER BY u.tenant_id, u.id
        )
        """)
    for col in ["role_id", "is_super_admin", "language", "full_name"]:
        if col in existing_user_cols:
            op.drop_column("org_users", col, schema="org")

    for col in ["email", "phone"]:
        op.execute(f"UPDATE org.org_users SET {col} = NULL WHERE TRIM({col}) = ''")
        op.execute(f"""
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1 FROM org.org_users WHERE {col} IS NOT NULL
                GROUP BY {col} HAVING COUNT(*) > 1
            ) THEN
                RAISE EXCEPTION 'Duplicate {col} values in org.org_users. Fix them and rerun.';
            END IF;
        END $$;
        """)
        _add_unique("org_users", f"uq_org_user_{col}", col)

    op.execute("""
    CREATE UNIQUE INDEX IF NOT EXISTS uq_org_user_tenant_one_tenant
    ON org.org_users (tenant_id)
    WHERE role = 'TENANT'
    """)
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_org_org_users_tenant_id ON org.org_users (tenant_id)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_org_org_users_role ON org.org_users (role)"
    )

    # --- 3. org.tenant_subscriptions ---
    op.execute("""
    CREATE TABLE IF NOT EXISTS org.tenant_subscriptions (
        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
        tenant_id UUID NOT NULL REFERENCES org.tenants(id) ON DELETE CASCADE,
        plan_id TEXT NOT NULL REFERENCES org.subscription_plans(code),
        status TEXT NOT NULL DEFAULT 'TRIAL',
        start_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        current_period_end TIMESTAMPTZ NOT NULL,
        trial_ends_at TIMESTAMPTZ,
        grace_ends_at TIMESTAMPTZ,
        cancel_at_period_end BOOLEAN NOT NULL DEFAULT FALSE,
        cancelled_at TIMESTAMPTZ,
        extended_by_admin_id UUID,
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        version INTEGER NOT NULL DEFAULT 1
    )
    """)
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_org_tenant_subscriptions_tenant "
        "ON org.tenant_subscriptions (tenant_id)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_org_tenant_subscriptions_period_end "
        "ON org.tenant_subscriptions (current_period_end)"
    )
    op.execute("""
    CREATE UNIQUE INDEX IF NOT EXISTS uq_org_tenant_subscriptions_current
    ON org.tenant_subscriptions (tenant_id)
    WHERE status IN ('TRIAL', 'ACTIVE', 'GRACE')
    """)

    # --- 4. org.auth_identities ---
    op.execute("""
    CREATE TABLE IF NOT EXISTS org.auth_identities (
        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
        user_id UUID NOT NULL REFERENCES org.org_users(id) ON DELETE CASCADE,
        provider TEXT NOT NULL,
        provider_user_id TEXT NOT NULL,
        email_at_link TEXT,
        linked_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        last_used_at TIMESTAMPTZ,
        CONSTRAINT uq_auth_identity_provider_subject UNIQUE (provider, provider_user_id)
    )
    """)
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_org_auth_identities_user_id "
        "ON org.auth_identities (user_id)"
    )

    # --- 5. org.platform_settings ---
    op.execute("""
    CREATE TABLE IF NOT EXISTS org.platform_settings (
        key TEXT PRIMARY KEY,
        value TEXT NOT NULL,
        updated_at TIMESTAMPTZ DEFAULT NOW()
    )
    """)
    op.execute("""
    INSERT INTO org.platform_settings (key, value) VALUES
        ('trial_days', '180'),
        ('grace_days', '7'),
        ('expired_mode', 'read_only'),
        ('max_refresh_days', '30'),
        ('access_token_minutes', '15'),
        ('admin_token_minutes', '10')
    ON CONFLICT (key) DO NOTHING
    """)

    # --- 6. subscription_plans columns ---
    plan_cols = [
        ("duration_days", sa.Integer(), True, None),
        ("price_amount", sa.Numeric(10, 2), False, "0"),
        ("currency", sa.String(8), False, "'INR'"),
        ("billing_period", sa.String(24), False, "'MONTHLY'"),
        ("is_active", sa.Boolean(), False, "true"),
        ("sort_order", sa.Integer(), False, "0"),
    ]
    _add_missing("subscription_plans", plan_cols, _columns("subscription_plans"))

    # --- 7. Keep legacy subscriptions as a backup instead of dropping ---
    op.execute("ALTER TABLE IF EXISTS org.subscriptions RENAME TO subscriptions_legacy")


def downgrade() -> None:
    op.execute("ALTER TABLE IF EXISTS org.subscriptions_legacy RENAME TO subscriptions")
    op.execute("DROP TABLE IF EXISTS org.tenant_subscriptions")
    op.execute("DROP TABLE IF EXISTS org.auth_identities")
