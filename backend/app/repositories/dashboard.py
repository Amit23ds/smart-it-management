from datetime import date
from decimal import Decimal

from sqlalchemy import Numeric, case, cast, func, select
from sqlalchemy.orm import Session, selectinload

from app.models.asset import Asset
from app.models.enums import AssetStatus, SubscriptionStatus
from app.models.subscription import Subscription
from app.utils.finance import BILLING_MONTHS

ANNUAL_MULTIPLIER = case(
    {cycle.value: 12 // months for cycle, months in BILLING_MONTHS.items()},
    value=Subscription.billing_cycle,
)

ANNUAL_COST = Subscription.subscription_cost * ANNUAL_MULTIPLIER

MONTHLY_COST = cast(ANNUAL_COST, Numeric(40, 20)) / Decimal(12)

UNUSED_LICENSES = Subscription.total_licenses - Subscription.used_licenses

UNUSED_LICENSE_COST = MONTHLY_COST * UNUSED_LICENSES / Subscription.total_licenses


def get_asset_summary(db: Session):

    stmt = select(
        func.count(Asset.id).label("total_it_assets"),
        func.count(Asset.id)
        .filter(Asset.asset_status == AssetStatus.ASSIGNED)
        .label("assigned_assets"),
        func.count(Asset.id)
        .filter(Asset.asset_status == AssetStatus.AVAILABLE)
        .label("available_assets"),
        func.count(Asset.id)
        .filter(Asset.asset_status == AssetStatus.UNDER_MAINTENANCE)
        .label("assets_under_maintenance"),
        func.coalesce(func.sum(Asset.purchase_price), 0).label(
            "total_asset_purchase_value"
        ),
    )

    return db.execute(stmt).mappings().one()


def get_subscription_summary(db: Session):

    stmt = select(
        func.count(Subscription.id).label("active_subscriptions"),
        func.coalesce(func.sum(ANNUAL_COST), 0).label("annual_cost"),
        func.coalesce(func.sum(UNUSED_LICENSES), 0).label("total_unused_licenses"),
        func.coalesce(func.sum(UNUSED_LICENSE_COST), 0).label("unused_license_cost"),
    ).where(Subscription.subscription_status == SubscriptionStatus.ACTIVE)

    return db.execute(stmt).mappings().one()


def count_upcoming_renewals(
    db: Session,
    start_date: date,
    end_date: date,
) -> int:

    stmt = select(func.count(Subscription.id)).where(
        Subscription.subscription_status == SubscriptionStatus.ACTIVE,
        Subscription.next_renewal_date.between(start_date, end_date),
    )

    return db.scalar(stmt) or 0


def count_upcoming_warranties(
    db: Session,
    start_date: date,
    end_date: date,
) -> int:

    stmt = select(func.count(Asset.id)).where(
        Asset.asset_status != AssetStatus.RETIRED,
        Asset.warranty_expiry_date.between(start_date, end_date),
    )

    return db.scalar(stmt) or 0


def get_expenses_by_category(db: Session):

    stmt = (
        select(
            Subscription.subscription_category.label("name"),
            func.sum(ANNUAL_COST).label("annual_cost"),
        )
        .where(Subscription.subscription_status == SubscriptionStatus.ACTIVE)
        .group_by(Subscription.subscription_category)
        .order_by(func.sum(ANNUAL_COST).desc())
    )

    return db.execute(stmt).mappings().all()


def get_expenses_by_provider(db: Session):

    stmt = (
        select(
            Subscription.service_provider.label("name"),
            func.sum(ANNUAL_COST).label("annual_cost"),
        )
        .where(Subscription.subscription_status == SubscriptionStatus.ACTIVE)
        .group_by(Subscription.service_provider)
        .order_by(func.sum(ANNUAL_COST).desc())
    )

    return db.execute(stmt).mappings().all()


def get_assets_by_category(db: Session):

    stmt = (
        select(
            Asset.asset_category.label("name"),
            func.count(Asset.id).label("count"),
        )
        .group_by(Asset.asset_category)
        .order_by(func.count(Asset.id).desc())
    )

    return db.execute(stmt).mappings().all()


def get_assets_by_status(db: Session):

    stmt = (
        select(
            Asset.asset_status.label("name"),
            func.count(Asset.id).label("count"),
        )
        .group_by(Asset.asset_status)
        .order_by(Asset.asset_status)
    )

    return db.execute(stmt).mappings().all()


def get_license_utilization(db: Session):

    stmt = (
        select(
            Subscription.id.label("subscription_id"),
            Subscription.subscription_name,
            Subscription.total_licenses,
            Subscription.used_licenses,
        )
        .where(Subscription.subscription_status == SubscriptionStatus.ACTIVE)
        .order_by(Subscription.subscription_name)
    )

    return db.execute(stmt).mappings().all()


def get_upcoming_renewals(
    db: Session,
    start_date: date,
    end_date: date,
) -> list[Subscription]:

    stmt = (
        select(Subscription)
        .where(
            Subscription.subscription_status == SubscriptionStatus.ACTIVE,
            Subscription.next_renewal_date.between(start_date, end_date),
        )
        .order_by(
            Subscription.next_renewal_date.asc(),
            Subscription.id.asc(),
        )
    )

    return list(db.scalars(stmt).all())


def get_upcoming_warranties(
    db: Session,
    start_date: date,
    end_date: date,
) -> list[Asset]:

    stmt = (
        select(Asset)
        .options(selectinload(Asset.assigned_employee))
        .where(
            Asset.asset_status != AssetStatus.RETIRED,
            Asset.warranty_expiry_date.between(start_date, end_date),
        )
        .order_by(
            Asset.warranty_expiry_date.asc(),
            Asset.id.asc(),
        )
    )

    return list(db.scalars(stmt).all())
