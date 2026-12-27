import uuid
from sqlalchemy import Boolean, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class MasterProduct(Base):
    __tablename__ = "master_products"
    __table_args__ = (
        UniqueConstraint(
            "name", "grade", "hsn",
            name="uq_ferti_master_product_name_grade_hsn",
        ),
        {"schema": "ferti"},
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    grade: Mapped[str] = mapped_column(
        String(80), nullable=False, default="", server_default=""
    )
    hsn: Mapped[str] = mapped_column(
        String(32), nullable=False, default="", server_default=""
    )
    local_names: Mapped[str] = mapped_column(
        String(255), nullable=False, default="", server_default=""
    )
    active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )