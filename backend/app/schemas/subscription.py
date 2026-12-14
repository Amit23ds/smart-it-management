from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    computed_field,
    model_validator,
)

from app.models.enums import (
    BillingCycle,
    SubscriptionCategory,
    SubscriptionStatus,
)
from app.utils import finance

Name = Annotated[
    str,
    StringConstraints(min_length=1, max_length=150),
]

Money = Annotated[
    Decimal,
    Field(gt=0, max_digits=14, decimal_places=2),
]

PositiveLicenses = Annotated[int, Field(gt=0, le=2147483647)]

UsedLicenses = Annotated[int, Field(ge=0, le=2147483647)]


class SubscriptionBase(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    subscription_name: Name
    service_provider: Name
    subscription_category: SubscriptionCategory
    subscription_cost: Money
    billing_cycle: BillingCycle

    subscription_start_date: date
    next_renewal_date: date

    total_licenses: PositiveLicenses
    used_licenses: UsedLicenses = 0

    subscription_status: SubscriptionStatus = SubscriptionStatus.ACTIVE

    auto_renewal: bool = False
    notes: str | None = None

    @model_validator(mode="after")
    def validate_subscription(self) -> Self:

        if self.used_licenses > self.total_licenses:
            raise ValueError("Used licenses cannot exceed purchased licenses")

        if self.next_renewal_date < self.subscription_start_date:
            raise ValueError(
                "Next renewal date cannot be earlier than subscription start date"
            )

        return self


class SubscriptionCreate(SubscriptionBase):
    pass


class SubscriptionUpdate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    subscription_name: Name | None = None
    service_provider: Name | None = None
    subscription_category: SubscriptionCategory | None = None
    subscription_cost: Money | None = None
    billing_cycle: BillingCycle | None = None

    subscription_start_date: date | None = None
    next_renewal_date: date | None = None

    total_licenses: PositiveLicenses | None = None
    used_licenses: UsedLicenses | None = None

    subscription_status: SubscriptionStatus | None = None

    auto_renewal: bool | None = None
    notes: str | None = None

    @model_validator(mode="after")
    def validate_update(self) -> Self:

        for field in self.model_fields_set:
            if field != "notes" and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")

        return self


class SubscriptionResponse(SubscriptionBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def monthly_equivalent_cost(self) -> Decimal:
        return finance.round_money(
            finance.monthly_equivalent(
                self.subscription_cost,
                self.billing_cycle,
            )
        )

    @computed_field
    @property
    def annual_equivalent_cost(self) -> Decimal:
        return finance.round_money(
            finance.annual_equivalent(
                self.subscription_cost,
                self.billing_cycle,
            )
        )

    @computed_field
    @property
    def unused_licenses(self) -> int:
        return finance.unused_licenses(
            self.total_licenses,
            self.used_licenses,
        )

    @computed_field
    @property
    def license_utilization(self) -> Decimal:
        return finance.round_money(
            finance.license_utilization(
                self.total_licenses,
                self.used_licenses,
            )
        )

    @computed_field
    @property
    def estimated_monthly_unused_license_cost(self) -> Decimal:
        return finance.round_money(
            finance.estimated_unused_license_cost(
                self.subscription_cost,
                self.billing_cycle,
                self.total_licenses,
                self.used_licenses,
            )
        )

    @computed_field
    @property
    def low_utilization(self) -> bool:
        return self.used_licenses * 2 < self.total_licenses
