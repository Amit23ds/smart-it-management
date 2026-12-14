from typing import Literal

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.asset import Asset
from app.models.enums import (
    AssetCategory,
    AssetStatus,
    EmploymentStatus,
)
from app.repositories import asset as repository
from app.repositories import employee as employee_repository
from app.schemas.asset import AssetCreate, AssetUpdate


def get_asset(
    db: Session,
    asset_id: int,
    for_update: bool = False,
) -> Asset:

    asset = repository.get_by_id(db, asset_id, for_update=for_update)

    if asset is None:
        raise HTTPException(
            status_code=404,
            detail="Asset not found",
        )

    return asset


def validate_unique_code(
    db: Session,
    asset_code: str,
    exclude_id: int | None = None,
) -> None:

    existing = repository.get_by_code(db, asset_code)

    if existing and existing.id != exclude_id:
        raise HTTPException(
            status_code=409,
            detail="Asset ID already exists",
        )


def commit_asset(db: Session, asset: Asset) -> Asset:

    try:
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise HTTPException(
                status_code=409,
                detail="Asset ID already exists",
            ) from exc

        raise

    db.refresh(asset)

    return asset


def create_asset(
    db: Session,
    data: AssetCreate,
) -> Asset:

    validate_unique_code(db, data.asset_code)

    asset = Asset(**data.model_dump())

    repository.create(db, asset)

    return commit_asset(db, asset)


def list_assets(
    db: Session,
    category: AssetCategory | None = None,
    status: AssetStatus | None = None,
    assigned_employee_id: int | None = None,
    search: str | None = None,
    sort_by: Literal["purchase_price", "purchase_date", "created_at"] = "created_at",
    sort_order: Literal["asc", "desc"] = "desc",
    offset: int = 0,
    limit: int = 100,
) -> list[Asset]:

    return repository.get_all(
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


def update_asset(
    db: Session,
    asset_id: int,
    data: AssetUpdate,
) -> Asset:

    asset = get_asset(db, asset_id, for_update=True)

    values = data.model_dump(exclude_unset=True)

    if "asset_code" in values:
        validate_unique_code(
            db,
            values["asset_code"],
            exclude_id=asset_id,
        )

    purchase_date = values.get("purchase_date", asset.purchase_date)

    warranty_expiry_date = values.get(
        "warranty_expiry_date",
        asset.warranty_expiry_date,
    )

    if warranty_expiry_date < purchase_date:
        raise HTTPException(
            status_code=422,
            detail=("Warranty expiry date cannot be earlier than purchase date"),
        )

    new_status = values.get("asset_status", asset.asset_status)

    if (
        asset.asset_status == AssetStatus.ASSIGNED
        and new_status != AssetStatus.ASSIGNED
    ):
        raise HTTPException(
            status_code=409,
            detail="Unassign the asset before changing its status",
        )

    if (
        asset.asset_status != AssetStatus.ASSIGNED
        and new_status == AssetStatus.ASSIGNED
    ):
        raise HTTPException(
            status_code=409,
            detail="Use the assignment endpoint to assign an asset",
        )

    repository.update(asset, values)

    return commit_asset(db, asset)


def assign_asset(
    db: Session,
    asset_id: int,
    employee_id: int,
) -> Asset:

    asset = get_asset(db, asset_id, for_update=True)

    if asset.asset_status != AssetStatus.AVAILABLE:
        raise HTTPException(
            status_code=409,
            detail=(f"Cannot assign asset with status '{asset.asset_status.value}'"),
        )

    employee = employee_repository.get_by_id(
        db,
        employee_id,
        for_update=True,
    )

    if employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found",
        )

    if employee.employment_status != EmploymentStatus.ACTIVE:
        raise HTTPException(
            status_code=409,
            detail="Assets cannot be assigned to inactive employees",
        )

    asset.assigned_employee_id = employee.id
    asset.assigned_employee = employee
    asset.asset_status = AssetStatus.ASSIGNED

    return commit_asset(db, asset)


def unassign_asset(
    db: Session,
    asset_id: int,
) -> Asset:

    asset = get_asset(db, asset_id, for_update=True)

    if asset.asset_status != AssetStatus.ASSIGNED:
        raise HTTPException(
            status_code=409,
            detail="Asset is not currently assigned",
        )

    asset.assigned_employee_id = None
    asset.assigned_employee = None
    asset.asset_status = AssetStatus.AVAILABLE

    return commit_asset(db, asset)
