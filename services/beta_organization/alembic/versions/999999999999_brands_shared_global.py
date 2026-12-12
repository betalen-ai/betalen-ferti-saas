"""brands_shared_global

Revision ID: 999999999999
Revises: c7d8e9f0a1b2
Create Date: 2024-05-20 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
import uuid

# revision identifiers, used by Alembic.
revision = '999999999999'
down_revision = 'c7d8e9f0a1b2'
branch_labels = None
depends_on = None

# 👇 PASTE YOUR FULL 200 BRANDS LIST HERE 👇
BRANDS = [
    ("YaraMila", "Yara International"),
        ("YaraVera", "Yara International"),
        ("YaraBela", "Yara International"),
        ("YaraLiva", "Yara International"),
        ("YaraTera", "Yara International"),
        ("YaraVita", "Yara International"),
        ("Calcinit", "Yara International"),
        ("Kristalon", "Yara International"),
        ("Nutriflex", "Yara International"),
        ("Hydro Complex", "Yara International"),
    
        ("Osmocote", "ICL Group"),
        ("Peters Professional", "ICL Group"),
        ("Universol", "ICL Group"),
        ("Agrolution", "ICL Group"),
        ("Hakaphos", "Compo Expert"),
        ("Basacote", "Compo Expert"),
        ("Novatec", "Compo Expert"),
        ("Poly-Feed", "Haifa Group"),
        ("Multi-K", "Haifa Group"),
        ("Haifa Bonus", "Haifa Group"),
        ("Haifa Cal", "Haifa Group"),
        ("Haifa Micro", "Haifa Group"),
        ("Nutri-Vant", "Haifa Group"),
        ("Ammonium Nitrate", "Haifa Group"),
        ("Magnisal", "Haifa Group"),
        ("Solinure", "Haifa Group"),
        ("Haifa ProteK", "Haifa Group"),
    
        ("Scotts Miracle-Gro", "Scotts Miracle-Gro"),
        ("Miracle-Gro", "Scotts Miracle-Gro"),
        ("Osmocote Pro", "Scotts Miracle-Gro"),
        ("Scott's Turf Builder", "Scotts Miracle-Gro"),
        ("Ortho", "Scotts Miracle-Gro"),
    
        ("Mosaic", "The Mosaic Company"),
        ("MicroEssentials", "The Mosaic Company"),
        ("K-Mag", "The Mosaic Company"),
        ("Aspire", "The Mosaic Company"),
        ("Diammonium Phosphate (DAP)", "The Mosaic Company"),
        ("Monoammonium Phosphate (MAP)", "The Mosaic Company"),
    
        ("Nutrien", "Nutrien Ltd."),
        ("ESN", "Nutrien Ltd."),
        ("Agrium", "Nutrien Ltd."),
        ("Smart Nutrition MAP+MST", "Nutrien Ltd."),
    
        ("CF Industries Urea", "CF Industries"),
        ("CF Industries Ammonia", "CF Industries"),
        ("CF Industries UAN", "CF Industries"),
    
        ("Koch Fertilizer", "Koch Fertilizer"),
        ("K-Flex", "Koch Fertilizer"),
        ("Protivate", "Koch Fertilizer"),
    
        ("Bayer CropScience Fertilizer", "Bayer"),
        ("Bayfolan", "Bayer"),
        ("Baymicron", "Bayer"),
    
        ("Syngenta Fertilizer", "Syngenta"),
        ("Syngenta Vixeran", "Syngenta"),
    
        ("BASF Fertilizer", "BASF"),
        ("Basfoliar", "BASF"),
        ("Basacote Plus", "BASF"),
    
        ("FMC Fertilizer", "FMC Corporation"),
    
        # --- Indian majors (very common in ferti / agri SaaS) ---
        ("IFFCO NPK", "IFFCO"),
        ("IFFCO Urea", "IFFCO"),
        ("IFFCO DAP", "IFFCO"),
        ("IFFCO MOP", "IFFCO"),
        ("IFFCO NP", "IFFCO"),
        ("IFFCO 10:26:26", "IFFCO"),
        ("IFFCO 12:32:16", "IFFCO"),
        ("IFFCO 19:19:19", "IFFCO"),
        ("IFFCO 20:20:0:13", "IFFCO"),
    
        ("Coromandel Gromor", "Coromandel International"),
        ("Gromor", "Coromandel International"),
        ("Coromandel NPK", "Coromandel International"),
        ("Gromor 14-35-14", "Coromandel International"),
        ("Gromor 10-26-26", "Coromandel International"),
        ("Gromor 28-28-0", "Coromandel International"),
        ("Godavari", "Coromandel International"),
    
        ("Rashtriya Urea", "RCF"),
        ("RCF Suphala", "RCF"),
        ("RCF NPK", "RCF"),
        ("Suphala 15:15:15", "RCF"),
        ("RCF 10:26:26", "RCF"),
    
        ("NFL Urea", "National Fertilizers Limited"),
        ("NFL Kisan", "National Fertilizers Limited"),
        ("NFL NPK", "National Fertilizers Limited"),
    
        ("KRIBHCO Urea", "KRIBHCO"),
        ("KRIBHCO NPK", "KRIBHCO"),
        ("KRIBHCO DAP", "KRIBHCO"),
    
        ("Chambal Urea", "Chambal Fertilisers"),
        ("Chambal NPK", "Chambal Fertilisers"),
        ("Chambal DAP", "Chambal Fertilisers"),
    
        ("Tata Paras", "Tata Chemicals"),
        ("Paras", "Tata Chemicals"),
        ("Tata Urea", "Tata Chemicals"),
    
        ("Zuari", "Zuari Agro Chemicals"),
        ("Zuari Urea", "Zuari Agro Chemicals"),
        ("Zuari DAP", "Zuari Agro Chemicals"),
    
        ("Mangalore Urea", "Mangalore Chemicals & Fertilizers"),
        ("MCF Urea", "Mangalore Chemicals & Fertilizers"),
        ("MCF NPK", "Mangalore Chemicals & Fertilizers"),
    
        ("Deepak Fertilizers", "Deepak Fertilisers"),
        ("Mahadhan", "Deepak Fertilisers"),
        ("Mahadhan 19:19:19", "Deepak Fertilisers"),
        ("Mahadhan 13:00:45", "Deepak Fertilisers"),
        ("Mahadhan 00:52:34", "Deepak Fertilisers"),
    
        ("GSFC Urea", "GSFC"),
        ("GSFC DAP", "GSFC"),
        ("Sardar", "GSFC"),
    
        ("GNFC Urea", "GNFC"),
        ("GNFC NPK", "GNFC"),
    
        ("Fact Urea", "FACT"),
        ("Fact NPK", "FACT"),
        ("Fact Ammonia", "FACT"),
    
        ("Madras Fertilizers", "Madras Fertilizers"),
        ("Vijay", "Madras Fertilizers"),
    
        ("Nagarjuna Fertilizers", "Nagarjuna Fertilizers"),
        ("Nagarjuna Urea", "Nagarjuna Fertilizers"),
        ("Nagarjuna NPK", "Nagarjuna Fertilizers"),
    
        ("SPIC Urea", "SPIC"),
        ("SPIC NPK", "SPIC"),
        ("SPIC DAP", "SPIC"),
        ("SPIC 17:17:17", "SPIC"),
        ("SPIC 14:35:14", "SPIC"),
        ("SPIC 20:20:0", "SPIC"),
    
        ("Bharat Urea", "Bharat Fertilizers"),
        ("Hindalco Fertilizer", "Hindalco"),
    
        # --- Micronutrients / specialty ---
        ("Borax", "Various"),
        ("Zinc Sulphate", "Various"),
        ("Ferrous Sulphate", "Various"),
        ("Copper Sulphate", "Various"),
        ("Manganese Sulphate", "Various"),
        ("Magnesium Sulphate", "Various"),
        ("Chelated Zinc", "Various"),
        ("Chelated Iron", "Various"),
        ("Chelated Copper", "Various"),
    
        ("Humic Acid", "Various"),
        ("Fulvic Acid", "Various"),
        ("Seaweed Extract", "Various"),
        ("Amino Acid Fertilizer", "Various"),
        ("Vermicompost", "Various"),
        ("Bone Meal", "Various"),
        ("Blood Meal", "Various"),
        ("Fish Emulsion", "Various"),
        ("Neem Cake", "Various"),
        ("Castor Cake", "Various"),
    
        # --- Bio / organic ---
        ("Azotobacter", "Various"),
        ("Rhizobium", "Various"),
        ("Azospirillum", "Various"),
        ("Phosphate Solubilizing Bacteria (PSB)", "Various"),
        ("Mycorrhiza", "Various"),
        ("Trichoderma", "Various"),
        ("Bacillus Subtilis", "Various"),
        ("Pseudomonas Fluorescens", "Various"),
        ("Panchagavya", "Various"),
        ("Jeevamrutha", "Various"),
        ("Beejamrutha", "Various"),
        ("Vermiwash", "Various"),
        ("Mustard Cake", "Various"),
        ("Groundnut Cake", "Various"),
    
        # --- Water-soluble / greenhouse ---
        ("NPK 19:19:19 Water Soluble", "Various"),
        ("NPK 20:20:20 Water Soluble", "Various"),
        ("NPK 13:00:45 Water Soluble", "Various"),
        ("NPK 00:52:34 Water Soluble", "Various"),
        ("NPK 12:61:00 Water Soluble", "Various"),
        ("NPK 00:00:50 Water Soluble", "Various"),
        ("Calcium Nitrate", "Various"),
        ("Potassium Nitrate", "Various"),
        ("Magnesium Nitrate", "Various"),
        ("Potassium Sulphate", "Various"),
        ("Potassium Chloride", "Various"),
        ("Mono Potassium Phosphate (MKP)", "Various"),
        ("Mono Ammonium Phosphate (MAP) WS", "Various"),
        ("Urea Phosphate", "Various"),
        ("EDTA Mix", "Various"),
        ("NPK 19:19:19 + Micronutrients", "Various"),
        ("NPK 20:20:20 + Micronutrients", "Various"),
        ("NPK 13:00:45 + Micronutrients", "Various"),
        ("NPK 00:52:34 + Micronutrients", "Various"),
        ("NPK 12:61:00 + Micronutrients", "Various"),
    
        # --- Turf / horticulture / retail ---
        ("Ironite", "Ironite"),
        ("Milorganite", "Milorganite"),
        ("GreenEdge", "GreenEdge"),
        ("Jobe's Organics", "Jobe's"),
        ("Jobe's Tomato", "Jobe's"),
        ("FoxFarm", "FoxFarm"),
        ("FoxFarm Big Bloom", "FoxFarm"),
        ("FoxFarm Tiger Bloom", "FoxFarm"),
        ("FoxFarm Grow Big", "FoxFarm"),
        ("General Hydroponics Flora", "General Hydroponics"),
        ("General Hydroponics FloraMicro", "General Hydroponics"),
        ("General Hydroponics FloraGro", "General Hydroponics"),
        ("General Hydroponics FloraBloom", "General Hydroponics"),
        ("Botanicare Pure Blend", "Botanicare"),
        ("Botanicare Cal-Mag", "Botanicare"),
        ("Advanced Nutrients", "Advanced Nutrients"),
        ("Advanced Nutrients pH Perfect", "Advanced Nutrients"),
        ("Canna Fertilizer", "Canna"),
        ("Canna Coco", "Canna"),
        ("Canna Terra", "Canna"),
        ("Hesi Fertilizer", "Hesi"),
        ("BioBizz", "BioBizz"),
        ("Plagron", "Plagron"),
        ("Atami", "Atami"),
        ("Athena Pro Line", "Athena"),
        ("Jack's 3-2-1", "JR Peters"),
        ("Jack's 20-20-20", "JR Peters"),
        ("Jack's 10-30-20", "JR Peters"),
        ("JR Peters Blossom Booster", "JR Peters"),
    
        # --- Pesticide/fertilizer combos ---
        ("Coragen", "FMC Corporation"),
        ("Amistar", "Syngenta"),
        ("Ridomil Gold", "Syngenta"),
        ("Mancozeb", "Various"),
        ("Carbendazim", "Various"),
        ("Chlorpyrifos", "Various"),
        ("Imidacloprid", "Bayer"),
        ("Glyphosate", "Various"),
        ("Paraquat", "Syngenta"),
        ("2,4-D", "Various")
]

def upgrade() -> None:
    # 1. Drop old table (CASCADE to drop dependent foreign keys automatically)
    op.execute("DROP TABLE ferti.brands CASCADE")

    # 2. Create new table
    op.create_table(
        "brands",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False, index=True),
        sa.Column("manufacturer", sa.String(length=180), nullable=False, server_default=""),
        sa.Column("notes", sa.Text(), nullable=False, server_default=""),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name", name="uq_ferti_brand_name"),
        schema="ferti",
    )

    # 3. Bulk insert seeds
    brand_table = sa.table(
        "brands",
        sa.column("id", sa.Uuid),
        sa.column("name", sa.String),
        sa.column("manufacturer", sa.String),
        sa.column("notes", sa.Text),
        sa.column("active", sa.Boolean),
        schema="ferti"
    )

    seed_data = [
        {"id": uuid.uuid4(), "name": name, "manufacturer": manufacturer, "notes": "", "active": True}
        for name, manufacturer in BRANDS
    ]

    op.bulk_insert(brand_table, seed_data)


def downgrade() -> None:
    op.execute("DROP TABLE ferti.brands CASCADE")