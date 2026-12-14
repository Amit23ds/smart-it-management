from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.enums import AssetCategory, AssetStatus
from app.schemas.asset import (
    AssetAssign,
    AssetCreate,
    AssetResponse,
    AssetUpdate,
)
from app.services import asset as service

router = APIRouter(
    prefix="/assets",
    tags=["Assets"],
)

DatabaseSession = Annotated[Session, Depends(get_db)]
AssetId = Annotated[int, Path(gt=0)]


@router.post(
    "",
    response_model=AssetResponse,
    status_code=201,
)
def create_asset(
    data: AssetCreate,
    db: DatabaseSession,
):
    return service.create_asset(db, data)


@router.get(
    "",
    response_model=list[AssetResponse],
)
def list_assets(
    db: DatabaseSession,
    category: AssetCategory | None = None,
    status: AssetStatus | None = None,
    assigned_employee_id: Annotated[int | None, Query(gt=0)] = None,
    search: Annotated[str | None, Query(max_length=150)] = None,
    sort_by: Literal[
        "purchase_price",
        "purchase_date",
        "created_at",
    ] = "created_at",
    sort_order: Literal["asc", "desc"] = "desc",
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 100,
):
    return service.list_assets(
        db=db,
        category=category,
        status=status,
        assigned_employee_id=assigned_employee_id,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
        offset=offset,
        limit=limit,
    )


@router.get(
    "/{id}",
    response_model=AssetResponse,
)
def get_asset(
    id: AssetId,
    db: DatabaseSession,
):
    return service.get_asset(db, id)


@router.patch(
    "/{id}",
    response_model=AssetResponse,
)
def update_asset(
    id: AssetId,
    data: AssetUpdate,
    db: DatabaseSession,
):
    return service.update_asset(db, id, data)


@router.post(
    "/{id}/assign",
    response_model=AssetResponse,
)
def assign_asset(
    id: AssetId,
    data: AssetAssign,
    db: DatabaseSession,
):
    return service.assign_asset(db, id, data.employee_id)


@router.post(
    "/{id}/unassign",
    response_model=AssetResponse,
)
def unassign_asset(
    id: AssetId,
    db: DatabaseSession,
):
    return service.unassign_asset(db, id)
