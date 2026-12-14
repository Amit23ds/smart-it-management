from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, enum_type
from app.models.enums import AssetCategory, AssetStatus
from app.models.mixins import TimestampMixin

if TYPE_CHECKING:
    from app.models.employee import Employee


class Asset(TimestampMixin, Base):
    __tablename__ = "assets"

    __table_args__ = (
        CheckConstraint(
            "purchase_price > 0",
            name="ck_asset_positive_price",
        ),
        CheckConstraint(
            "warranty_expiry_date >= purchase_date",
            name="ck_asset_warranty_date",
        ),
        CheckConstraint(
            """
            (
                asset_status = 'Assigned'
                AND assigned_employee_id IS NOT NULL
            )
            OR
            (
                asset_status <> 'Assigned'
                AND assigned_employee_id IS NULL
            )
            """,
            name="ck_asset_assignment_consistency",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    asset_code: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
    )

    asset_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    asset_category: Mapped[AssetCategory] = mapped_column(
        enum_type(AssetCategory),
        index=True,
        nullable=False,
    )

    brand: Mapped[str] = mapped_column(String(100))

    model: Mapped[str] = mapped_column(String(100))

    serial_number: Mapped[str] = mapped_column(
        String(100),
        index=True,
    )

    purchase_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    purchase_price: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
    )

    warranty_expiry_date: Mapped[date] = mapped_column(
        Date,
        index=True,
        nullable=False,
    )

    asset_status: Mapped[AssetStatus] = mapped_column(
        enum_type(AssetStatus),
        default=AssetStatus.AVAILABLE,
        server_default=AssetStatus.AVAILABLE.value,
        index=True,
        nullable=False,
    )

    assigned_employee_id: Mapped[int | None] = mapped_column(
        ForeignKey("employees.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    assigned_employee: Mapped[Employee | None] = relationship(
        back_populates="assets",
    )
