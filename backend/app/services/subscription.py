from typing import Literal

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.enums import (
    BillingCycle,
    SubscriptionCategory,
    SubscriptionStatus,
)
from app.models.subscription import Subscription
from app.repositories import subscription as repository
from app.schemas.subscription import (
    SubscriptionCreate,
    SubscriptionUpdate,
)
from app.utils.dates import calculate_next_renewal


def get_subscription(
    db: Session,
    subscription_id: int,
    for_update: bool = False,
) -> Subscription:

    subscription = repository.get_by_id(
        db,
        subscription_id,
        for_update=for_update,
    )

    if subscription is None:
        raise HTTPException(
            status_code=404,
            detail="Subscription not found",
        )

    return subscription


def commit_subscription(
    db: Session,
    subscription: Subscription,
) -> Subscription:

    try:
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        if getattr(exc.orig, "sqlstate", None) == "23514":
            raise HTTPException(
                status_code=422,
                detail="Subscription violates a validation constraint",
            ) from exc

        raise

    db.refresh(subscription)

    return subscription


def create_subscription(
    db: Session,
    data: SubscriptionCreate,
) -> Subscription:

    subscription = Subscription(**data.model_dump())

    repository.create(db, subscription)

    return commit_subscription(db, subscription)


def list_subscriptions(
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

    return repository.get_all(
        db=db,
        category=category,
        status=status,
        billing_cycle=billing_cycle,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
        offset=offset,
        limit=limit,
    )


def update_subscription(
    db: Session,
    subscription_id: int,
    data: SubscriptionUpdate,
) -> Subscription:

    subscription = get_subscription(
        db,
        subscription_id,
        for_update=True,
    )

    values = data.model_dump(exclude_unset=True)

    total_licenses = values.get(
        "total_licenses",
        subscription.total_licenses,
    )

    used_licenses = values.get(
        "used_licenses",
        subscription.used_licenses,
    )

    if used_licenses > total_licenses:
        raise HTTPException(
            status_code=422,
            detail=("Used licenses cannot exceed purchased licenses"),
        )

    start_date = values.get(
        "subscription_start_date",
        subscription.subscription_start_date,
    )

    renewal_date = values.get(
        "next_renewal_date",
        subscription.next_renewal_date,
    )

    if renewal_date < start_date:
        raise HTTPException(
            status_code=422,
            detail=("Next renewal date cannot be earlier than subscription start date"),
        )

    repository.update(subscription, values)

    return commit_subscription(db, subscription)


def renew_subscription(
    db: Session,
    subscription_id: int,
) -> Subscription:

    subscription = get_subscription(
        db,
        subscription_id,
        for_update=True,
    )

    if subscription.subscription_status != SubscriptionStatus.ACTIVE:
        raise HTTPException(
            status_code=409,
            detail="Only active subscriptions can be renewed",
        )

    try:
        subscription.next_renewal_date = calculate_next_renewal(
            subscription.next_renewal_date,
            subscription.billing_cycle,
        )

    except (ValueError, OverflowError) as exc:
        raise HTTPException(
            status_code=422,
            detail="Next renewal date is outside the supported range",
        ) from exc

    return commit_subscription(db, subscription)
