from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.enums import (
    BillingCycle,
    SubscriptionCategory,
    SubscriptionStatus,
)
from app.schemas.subscription import (
    SubscriptionCreate,
    SubscriptionResponse,
    SubscriptionUpdate,
)
from app.services import subscription as service

router = APIRouter(
    prefix="/subscriptions",
    tags=["Subscriptions"],
)

DatabaseSession = Annotated[Session, Depends(get_db)]
SubscriptionId = Annotated[int, Path(gt=0)]


@router.post(
    "",
    response_model=SubscriptionResponse,
    status_code=201,
)
def create_subscription(
    data: SubscriptionCreate,
    db: DatabaseSession,
):
    return service.create_subscription(db, data)


@router.get(
    "",
    response_model=list[SubscriptionResponse],
)
def list_subscriptions(
    db: DatabaseSession,
    category: SubscriptionCategory | None = None,
    status: SubscriptionStatus | None = None,
    billing_cycle: BillingCycle | None = None,
    search: Annotated[str | None, Query(max_length=150)] = None,
    sort_by: Literal[
        "subscription_cost",
        "next_renewal_date",
        "created_at",
    ] = "created_at",
    sort_order: Literal["asc", "desc"] = "desc",
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 100,
):
    return service.list_subscriptions(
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


@router.get(
    "/{id}",
    response_model=SubscriptionResponse,
)
def get_subscription(
    id: SubscriptionId,
    db: DatabaseSession,
):
    return service.get_subscription(db, id)


@router.patch(
    "/{id}",
    response_model=SubscriptionResponse,
)
def update_subscription(
    id: SubscriptionId,
    data: SubscriptionUpdate,
    db: DatabaseSession,
):
    return service.update_subscription(db, id, data)


@router.post(
    "/{id}/renew",
    response_model=SubscriptionResponse,
)
def renew_subscription(
    id: SubscriptionId,
    db: DatabaseSession,
):
    return service.renew_subscription(db, id)
