from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.dashboard import (
    DashboardExpenses,
    DashboardSummary,
    DashboardUpcoming,
)
from app.services import dashboard as service

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)

DatabaseSession = Annotated[Session, Depends(get_db)]


@router.get(
    "/summary",
    response_model=DashboardSummary,
)
def get_dashboard_summary(db: DatabaseSession):

    return service.get_summary(db)


@router.get(
    "/expenses",
    response_model=DashboardExpenses,
)
def get_dashboard_expenses(db: DatabaseSession):

    return service.get_expenses(db)


@router.get(
    "/upcoming-renewals",
    response_model=DashboardUpcoming,
)
def get_upcoming_renewals(db: DatabaseSession):

    return service.get_upcoming(db)
