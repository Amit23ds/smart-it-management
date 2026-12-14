from datetime import date
from decimal import Decimal

from pydantic import BaseModel

from app.schemas.asset import AssetResponse
from app.schemas.subscription import SubscriptionResponse


class DashboardSummary(BaseModel):
    total_it_assets: int
    assigned_assets: int
    available_assets: int
    assets_under_maintenance: int

    total_asset_purchase_value: Decimal

    active_subscriptions: int

    estimated_monthly_subscription_expenses: Decimal
    estimated_annual_subscription_expenses: Decimal

    subscriptions_renewing_within_30_days: int
    warranties_expiring_within_30_days: int

    total_unused_licenses: int
    estimated_monthly_unused_license_cost: Decimal


class ExpenseBreakdown(BaseModel):
    name: str
    monthly_cost: Decimal
    annual_cost: Decimal


class AssetDistribution(BaseModel):
    name: str
    count: int


class LicenseUtilizationItem(BaseModel):
    subscription_id: int
    subscription_name: str
    total_licenses: int
    used_licenses: int
    unused_licenses: int
    utilization_percentage: Decimal
    low_utilization: bool


class DashboardExpenses(BaseModel):
    currency: str = "INR"

    total_monthly_cost: Decimal
    total_annual_cost: Decimal
    estimated_monthly_unused_license_cost: Decimal

    expenses_by_category: list[ExpenseBreakdown]
    expenses_by_provider: list[ExpenseBreakdown]

    assets_by_category: list[AssetDistribution]
    assets_by_status: list[AssetDistribution]

    license_utilization: list[LicenseUtilizationItem]


class DashboardUpcoming(BaseModel):
    from_date: date
    to_date: date

    upcoming_renewals: list[SubscriptionResponse]
    upcoming_warranty_expirations: list[AssetResponse]
