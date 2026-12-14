from datetime import date
from decimal import Decimal

import pytest

from app.models.enums import BillingCycle
from app.utils.dates import calculate_next_renewal
from app.utils.finance import (
    annual_equivalent,
    estimated_unused_license_cost,
    license_utilization,
    monthly_equivalent,
    round_money,
    unused_licenses,
)


@pytest.mark.parametrize(
    "cycle,cost,monthly,annual",
    [
        ("Monthly", "10000", "10000", "120000"),
        ("Quarterly", "30000", "10000", "120000"),
        ("Half-Yearly", "60000", "10000", "120000"),
        ("Yearly", "120000", "10000", "120000"),
    ],
)
def test_billing_calculations(cycle, cost, monthly, annual):
    billing_cycle = BillingCycle(cycle)

    assert monthly_equivalent(
        Decimal(cost),
        billing_cycle,
    ) == Decimal(monthly)

    assert annual_equivalent(
        Decimal(cost),
        billing_cycle,
    ) == Decimal(annual)


@pytest.mark.parametrize(
    "total,used,expected",
    [
        (20, 12, "60"),
        (20, 0, "0"),
        (20, 20, "100"),
        (20, 10, "50"),
        (3, 1, "33.33"),
    ],
)
def test_license_utilization(total, used, expected):
    assert round_money(license_utilization(total, used)) == Decimal(expected)


def test_unused_licenses():
    assert unused_licenses(20, 12) == 8


def test_unused_license_cost():
    result = estimated_unused_license_cost(
        Decimal(24000),
        BillingCycle.YEARLY,
        20,
        8,
    )

    assert round_money(result) == Decimal("1200.00")


def test_full_license_usage():
    result = estimated_unused_license_cost(
        Decimal(10000),
        BillingCycle.MONTHLY,
        20,
        20,
    )

    assert result == Decimal(0)


def test_zero_license_usage():
    result = estimated_unused_license_cost(
        Decimal(10000),
        BillingCycle.MONTHLY,
        20,
        0,
    )

    assert result == Decimal(10000)


def test_financial_precision():
    cost = Decimal("100.00")

    monthly = monthly_equivalent(
        cost,
        BillingCycle.QUARTERLY,
    )

    annual = annual_equivalent(
        cost,
        BillingCycle.QUARTERLY,
    )

    assert round_money(monthly) == Decimal("33.33")
    assert annual == Decimal("400.00")


def test_round_money():
    assert round_money(Decimal("10.125")) == Decimal("10.13")


@pytest.mark.parametrize(
    "current,cycle,expected",
    [
        ("2027-01-15", "Monthly", "2027-02-15"),
        ("2027-01-15", "Quarterly", "2027-04-15"),
        ("2027-01-15", "Half-Yearly", "2027-07-15"),
        ("2027-01-15", "Yearly", "2028-01-15"),
        ("2027-01-31", "Monthly", "2027-02-28"),
        ("2028-01-31", "Monthly", "2028-02-29"),
        ("2028-02-29", "Yearly", "2029-02-28"),
        ("2027-11-30", "Quarterly", "2028-02-29"),
    ],
)
def test_calendar_renewal(current, cycle, expected):
    result = calculate_next_renewal(
        date.fromisoformat(current),
        BillingCycle(cycle),
    )

    assert result == date.fromisoformat(expected)


def test_unused_license_half_cent_rounding():
    result = estimated_unused_license_cost(
        Decimal("0.04"),
        BillingCycle.QUARTERLY,
        8,
        5,
    )

    assert round_money(result) == Decimal("0.01")
