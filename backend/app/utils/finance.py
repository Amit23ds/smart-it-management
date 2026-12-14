from decimal import ROUND_HALF_UP, Decimal

from app.models.enums import BillingCycle

BILLING_MONTHS = {
    BillingCycle.MONTHLY: 1,
    BillingCycle.QUARTERLY: 3,
    BillingCycle.HALF_YEARLY: 6,
    BillingCycle.YEARLY: 12,
}


def round_money(amount: Decimal) -> Decimal:
    return amount.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )


def monthly_equivalent(
    cost: Decimal,
    billing_cycle: BillingCycle,
) -> Decimal:
    return cost / Decimal(BILLING_MONTHS[billing_cycle])


def annual_equivalent(
    cost: Decimal,
    billing_cycle: BillingCycle,
) -> Decimal:
    return cost * (Decimal(12) / Decimal(BILLING_MONTHS[billing_cycle]))


def unused_licenses(
    total_licenses: int,
    used_licenses: int,
) -> int:
    return total_licenses - used_licenses


def license_utilization(
    total_licenses: int,
    used_licenses: int,
) -> Decimal:
    return Decimal(used_licenses) / Decimal(total_licenses) * Decimal(100)


def estimated_unused_license_cost(
    cost: Decimal,
    billing_cycle: BillingCycle,
    total_licenses: int,
    used_licenses: int,
) -> Decimal:
    unused = unused_licenses(
        total_licenses,
        used_licenses,
    )

    monthly_cost = monthly_equivalent(
        cost,
        billing_cycle,
    )

    return monthly_cost * Decimal(unused) / Decimal(total_licenses)
