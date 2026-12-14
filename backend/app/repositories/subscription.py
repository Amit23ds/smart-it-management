from typing import Literal

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.enums import (
    BillingCycle,
    SubscriptionCategory,
    SubscriptionStatus,
)
from app.models.subscription import Subscription


def get_by_id(
    db: Session,
    subscription_id: int,
    for_update: bool = False,
) -> Subscription | None:

    stmt = select(Subscription).where(Subscription.id == subscription_id)

    if for_update:
        stmt = stmt.with_for_update()

    return db.scalar(stmt)


def get_all(
    db: Session,
    category: SubscriptionCategory | None = None,
    status: SubscriptionStatus | None = None,
    billing_cycle: BillingCycle | None = None,
    search: str | None = None,
    sort_by: Literal[
        "subscription_cost",
        "next_renewal_date",
        "created_at",
    ] = "created_at",
    sort_order: Literal["asc", "desc"] = "desc",
    offset: int = 0,
    limit: int = 100,
) -> list[Subscription]:

    stmt = select(Subscription)

    if category is not None:
        stmt = stmt.where(Subscription.subscription_category == category)

    if status is not None:
        stmt = stmt.where(Subscription.subscription_status == status)

    if billing_cycle is not None:
        stmt = stmt.where(Subscription.billing_cycle == billing_cycle)

    if search and search.strip():
        term = search.strip().lower()

        stmt = stmt.where(
            or_(
                func.lower(Subscription.subscription_name).contains(
                    term, autoescape=True
                ),
                func.lower(Subscription.service_provider).contains(
                    term, autoescape=True
                ),
            )
        )

    sort_columns = {
        "subscription_cost": Subscription.subscription_cost,
        "next_renewal_date": Subscription.next_renewal_date,
        "created_at": Subscription.created_at,
    }

    column = sort_columns[sort_by]

    ordering = column.asc() if sort_order == "asc" else column.desc()

    stmt = stmt.order_by(ordering, Subscription.id.asc()).offset(offset).limit(limit)

    return list(db.scalars(stmt).all())


def create(
    db: Session,
    subscription: Subscription,
) -> Subscription:

    db.add(subscription)
    return subscription


def update(
    subscription: Subscription,
    values: dict,
) -> Subscription:

    for field, value in values.items():
        setattr(subscription, field, value)

    return subscription
