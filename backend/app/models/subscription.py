from datetime import date
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    Numeric,
    String,
    Text,
    false,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, enum_type
from app.models.enums import (
    BillingCycle,
    SubscriptionCategory,
    SubscriptionStatus,
)
from app.models.mixins import TimestampMixin


class Subscription(TimestampMixin, Base):
    __tablename__ = "subscriptions"

    __table_args__ = (
        CheckConstraint(
            "subscription_cost > 0",
            name="ck_subscription_positive_cost",
        ),
        CheckConstraint(
            "total_licenses > 0",
            name="ck_subscription_positive_licenses",
        ),
        CheckConstraint(
            "used_licenses >= 0",
            name="ck_subscription_nonnegative_usage",
        ),
        CheckConstraint(
            "used_licenses <= total_licenses",
            name="ck_subscription_license_limit",
        ),
        CheckConstraint(
            "next_renewal_date >= subscription_start_date",
            name="ck_subscription_renewal_date",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    subscription_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    service_provider: Mapped[str] = mapped_column(
        String(150),
        index=True,
        nullable=False,
    )

    subscription_category: Mapped[SubscriptionCategory] = mapped_column(
        enum_type(SubscriptionCategory),
        index=True,
        nullable=False,
    )

    subscription_cost: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
    )

    billing_cycle: Mapped[BillingCycle] = mapped_column(
        enum_type(BillingCycle),
        index=True,
        nullable=False,
    )

    subscription_start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    next_renewal_date: Mapped[date] = mapped_column(
        Date,
        index=True,
        nullable=False,
    )

    total_licenses: Mapped[int] = mapped_column(
        nullable=False,
    )

    used_licenses: Mapped[int] = mapped_column(
        default=0,
        server_default="0",
        nullable=False,
    )

    subscription_status: Mapped[SubscriptionStatus] = mapped_column(
        enum_type(SubscriptionStatus),
        default=SubscriptionStatus.ACTIVE,
        server_default=SubscriptionStatus.ACTIVE.value,
        index=True,
        nullable=False,
    )

    auto_renewal: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=false(),
        nullable=False,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
