from datetime import timedelta
from decimal import Decimal

from sqlalchemy.orm import Session

from app.repositories import dashboard as repository
from app.schemas.asset import AssetResponse
from app.schemas.dashboard import (
    AssetDistribution,
    DashboardExpenses,
    DashboardSummary,
    DashboardUpcoming,
    ExpenseBreakdown,
    LicenseUtilizationItem,
)
from app.schemas.subscription import SubscriptionResponse
from app.utils.dates import today_ist
from app.utils.finance import license_utilization, round_money


def get_summary(db: Session) -> DashboardSummary:

    today = today_ist()
    end_date = today + timedelta(days=30)

    assets = repository.get_asset_summary(db)
    subscriptions = repository.get_subscription_summary(db)

    annual_cost = Decimal(subscriptions["annual_cost"])

    return DashboardSummary(
        total_it_assets=assets["total_it_assets"],
        assigned_assets=assets["assigned_assets"],
        available_assets=assets["available_assets"],
        assets_under_maintenance=assets["assets_under_maintenance"],
        total_asset_purchase_value=round_money(
            Decimal(assets["total_asset_purchase_value"])
        ),
        active_subscriptions=subscriptions["active_subscriptions"],
        estimated_monthly_subscription_expenses=round_money(annual_cost / Decimal(12)),
        estimated_annual_subscription_expenses=round_money(annual_cost),
        subscriptions_renewing_within_30_days=(
            repository.count_upcoming_renewals(db, today, end_date)
        ),
        warranties_expiring_within_30_days=(
            repository.count_upcoming_warranties(db, today, end_date)
        ),
        total_unused_licenses=subscriptions["total_unused_licenses"],
        estimated_monthly_unused_license_cost=round_money(
            Decimal(subscriptions["unused_license_cost"])
        ),
    )


def build_expense_breakdown(
    rows,
) -> list[ExpenseBreakdown]:

    return [
        ExpenseBreakdown(
            name=str(row["name"]),
            monthly_cost=round_money(Decimal(row["annual_cost"]) / Decimal(12)),
            annual_cost=round_money(Decimal(row["annual_cost"])),
        )
        for row in rows
    ]


def build_asset_distribution(
    rows,
) -> list[AssetDistribution]:

    return [
        AssetDistribution(
            name=str(row["name"]),
            count=row["count"],
        )
        for row in rows
    ]


def get_expenses(db: Session) -> DashboardExpenses:

    summary = repository.get_subscription_summary(db)

    annual_cost = Decimal(summary["annual_cost"])

    utilization = []

    for row in repository.get_license_utilization(db):
        total = row["total_licenses"]
        used = row["used_licenses"]

        utilization.append(
            LicenseUtilizationItem(
                subscription_id=row["subscription_id"],
                subscription_name=row["subscription_name"],
                total_licenses=total,
                used_licenses=used,
                unused_licenses=total - used,
                utilization_percentage=round_money(license_utilization(total, used)),
                low_utilization=used * 2 < total,
            )
        )

    return DashboardExpenses(
        total_monthly_cost=round_money(annual_cost / Decimal(12)),
        total_annual_cost=round_money(annual_cost),
        estimated_monthly_unused_license_cost=round_money(
            Decimal(summary["unused_license_cost"])
        ),
        expenses_by_category=build_expense_breakdown(
            repository.get_expenses_by_category(db)
        ),
        expenses_by_provider=build_expense_breakdown(
            repository.get_expenses_by_provider(db)
        ),
        assets_by_category=build_asset_distribution(
            repository.get_assets_by_category(db)
        ),
        assets_by_status=build_asset_distribution(repository.get_assets_by_status(db)),
        license_utilization=utilization,
    )


def get_upcoming(db: Session) -> DashboardUpcoming:

    today = today_ist()
    end_date = today + timedelta(days=30)

    renewals = repository.get_upcoming_renewals(db, today, end_date)

    warranties = repository.get_upcoming_warranties(db, today, end_date)

    return DashboardUpcoming(
        from_date=today,
        to_date=end_date,
        upcoming_renewals=[
            SubscriptionResponse.model_validate(item) for item in renewals
        ],
        upcoming_warranty_expirations=[
            AssetResponse.model_validate(item) for item in warranties
        ],
    )
