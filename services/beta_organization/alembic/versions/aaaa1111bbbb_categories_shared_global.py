"""categories_shared_global

Revision ID: aaaa1111bbbb
Revises: 999999999999
Create Date: 2024-05-21 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
import uuid

# revision identifiers, used by Alembic.
revision = 'aaaa1111bbbb'
down_revision = '999999999999'
branch_labels = None
depends_on = None

# 👇 FULL FERTILIZER PRODUCT CATEGORIES LIST (name, product_type) 👇
# product_type must fit String(16).
CATEGORIES = [
    # --- Nitrogenous ---
    ("Urea", "nitrogen"),
    ("Ammonium Nitrate", "nitrogen"),
    ("Calcium Ammonium Nitrate (CAN)", "nitrogen"),
    ("Ammonium Sulphate", "nitrogen"),
    ("UAN (Urea Ammonium Nitrate)", "nitrogen"),
    ("Anhydrous Ammonia", "nitrogen"),
    ("Sodium Nitrate", "nitrogen"),
    ("Calcium Nitrate", "nitrogen"),
    ("Magnesium Nitrate", "nitrogen"),
    ("Potassium Nitrate", "nitrogen"),

    # --- Phosphatic ---
    ("DAP (Diammonium Phosphate)", "phosphatic"),
    ("MAP (Monoammonium Phosphate)", "phosphatic"),
    ("SSP (Single Super Phosphate)", "phosphatic"),
    ("TSP (Triple Super Phosphate)", "phosphatic"),
    ("Rock Phosphate", "phosphatic"),
    ("NP (Nitrophosphate)", "phosphatic"),
    ("Urea Phosphate", "phosphatic"),
    ("Mono Potassium Phosphate (MKP)", "phosphatic"),

    # --- Potassic ---
    ("MOP (Muriate of Potash)", "potassic"),
    ("SOP (Sulphate of Potash)", "potassic"),
    ("Potassium Chloride", "potassic"),
    ("Potassium Sulphate", "potassic"),
    ("Potassium Magnesium Sulphate", "potassic"),

    # --- Complex / NPK ---
    ("NPK 10:26:26", "complex"),
    ("NPK 12:32:16", "complex"),
    ("NPK 14:35:14", "complex"),
    ("NPK 15:15:15", "complex"),
    ("NPK 16:16:16", "complex"),
    ("NPK 17:17:17", "complex"),
    ("NPK 19:19:19", "complex"),
    ("NPK 20:20:0", "complex"),
    ("NPK 20:20:0:13", "complex"),
    ("NPK 28:28:0", "complex"),
    ("NPK 13:00:45", "complex"),
    ("NPK 00:52:34", "complex"),
    ("NPK 12:61:00", "complex"),
    ("NPK 00:00:50", "complex"),

    # --- Water-soluble / greenhouse ---
    ("NPK 19:19:19 Water Soluble", "water_soluble"),
    ("NPK 20:20:20 Water Soluble", "water_soluble"),
    ("NPK 13:00:45 Water Soluble", "water_soluble"),
    ("NPK 00:52:34 Water Soluble", "water_soluble"),
    ("NPK 12:61:00 Water Soluble", "water_soluble"),
    ("NPK 00:00:50 Water Soluble", "water_soluble"),
    ("NPK 19:19:19 + Micronutrients", "water_soluble"),
    ("NPK 20:20:20 + Micronutrients", "water_soluble"),
    ("NPK 13:00:45 + Micronutrients", "water_soluble"),
    ("NPK 00:52:34 + Micronutrients", "water_soluble"),
    ("NPK 12:61:00 + Micronutrients", "water_soluble"),
    ("EDTA Mix", "water_soluble"),

    # --- Secondary nutrients ---
    ("Magnesium Sulphate", "secondary"),
    ("Gypsum", "secondary"),
    ("Elemental Sulphur", "secondary"),
    ("Boronated SSP", "secondary"),

    # --- Micronutrients ---
    ("Zinc Sulphate", "micronutrient"),
    ("Ferrous Sulphate", "micronutrient"),
    ("Copper Sulphate", "micronutrient"),
    ("Manganese Sulphate", "micronutrient"),
    ("Borax", "micronutrient"),
    ("Boric Acid", "micronutrient"),
    ("Chelated Zinc", "micronutrient"),
    ("Chelated Iron", "micronutrient"),
    ("Chelated Copper", "micronutrient"),
    ("Chelated Manganese", "micronutrient"),
    ("Ammonium Molybdate", "micronutrient"),

    # --- Biofertilizers ---
    ("Azotobacter", "biofertilizer"),
    ("Rhizobium", "biofertilizer"),
    ("Azospirillum", "biofertilizer"),
    ("Phosphate Solubilizing Bacteria (PSB)", "biofertilizer"),
    ("Mycorrhiza", "biofertilizer"),
    ("Trichoderma", "biofertilizer"),
    ("Bacillus Subtilis", "biofertilizer"),
    ("Pseudomonas Fluorescens", "biofertilizer"),

    # --- Organic / natural ---
    ("Vermicompost", "organic"),
    ("Farm Yard Manure (FYM)", "organic"),
    ("Compost", "organic"),
    ("Bone Meal", "organic"),
    ("Blood Meal", "organic"),
    ("Fish Emulsion", "organic"),
    ("Neem Cake", "organic"),
    ("Castor Cake", "organic"),
    ("Mustard Cake", "organic"),
    ("Groundnut Cake", "organic"),
    ("Panchagavya", "organic"),
    ("Jeevamrutha", "organic"),
    ("Beejamrutha", "organic"),
    ("Vermiwash", "organic"),
    ("Humic Acid", "organic"),
    ("Fulvic Acid", "organic"),
    ("Seaweed Extract", "organic"),
    ("Amino Acid Fertilizer", "organic"),

    # --- Specialty / controlled release ---
    ("Controlled Release Fertilizer", "specialty"),
    ("Slow Release Fertilizer", "specialty"),
    ("Coated Urea", "specialty"),
    ("Sulphur Coated Urea", "specialty"),
    ("Polymer Coated Urea", "specialty"),
    ("Nitrification Inhibitor", "specialty"),
    ("Urease Inhibitor", "specialty"),
    ("Foliar Fertilizer", "specialty"),
    ("Liquid Fertilizer", "specialty"),
    ("Suspension Fertilizer", "specialty"),
    ("Seed Treatment Fertilizer", "specialty"),

    # --- Turf / horticulture / retail ---
    ("Turf Fertilizer", "horticulture"),
    ("Lawn Fertilizer", "horticulture"),
    ("Garden Fertilizer", "horticulture"),
    ("Hydroponic Nutrient", "horticulture"),
    ("Greenhouse Fertilizer", "horticulture"),
    ("Nursery Fertilizer", "horticulture"),
    ("Ornamental Fertilizer", "horticulture"),
    ("Fruit Tree Fertilizer", "horticulture"),
    ("Vegetable Fertilizer", "horticulture"),
    ("Flower Fertilizer", "horticulture"),
]


def upgrade() -> None:
    # 1. Drop old table (CASCADE to drop dependent foreign keys automatically)
    op.execute("DROP TABLE IF EXISTS ferti.categories CASCADE")

    # 2. Create new table
    op.create_table(
        "categories",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False, index=True),
        sa.Column("product_type", sa.String(length=16), nullable=False, index=True),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name", name="uq_ferti_category_name"),
        schema="ferti",
    )

    # 3. Bulk insert seeds
    category_table = sa.table(
        "categories",
        sa.column("id", sa.Uuid),
        sa.column("name", sa.String),
        sa.column("product_type", sa.String),
        sa.column("active", sa.Boolean),
        schema="ferti",
    )

    seed_data = [
        {"id": uuid.uuid4(), "name": name, "product_type": ptype, "active": True}
        for name, ptype in CATEGORIES
    ]

    op.bulk_insert(category_table, seed_data)


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS ferti.categories CASCADE")