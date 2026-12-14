from typing import Literal

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.asset import Asset
from app.models.enums import AssetCategory, AssetStatus


def get_by_id(
    db: Session,
    asset_id: int,
    for_update: bool = False,
) -> Asset | None:

    stmt = select(Asset).where(Asset.id == asset_id)

    if for_update:
        stmt = stmt.with_for_update()
    else:
        stmt = stmt.options(selectinload(Asset.assigned_employee))

    return db.scalar(stmt)


def get_by_code(
    db: Session,
    asset_code: str,
) -> Asset | None:

    return db.scalar(select(Asset).where(Asset.asset_code == asset_code))


def get_all(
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

    stmt = select(Asset).options(selectinload(Asset.assigned_employee))

    if category is not None:
        stmt = stmt.where(Asset.asset_category == category)

    if status is not None:
        stmt = stmt.where(Asset.asset_status == status)

    if assigned_employee_id is not None:
        stmt = stmt.where(Asset.assigned_employee_id == assigned_employee_id)

    if search and search.strip():
        term = search.strip().lower()

        stmt = stmt.where(
            or_(
                func.lower(Asset.asset_name).contains(term, autoescape=True),
                func.lower(Asset.asset_code).contains(term, autoescape=True),
                func.lower(Asset.serial_number).contains(term, autoescape=True),
            )
        )

    sort_columns = {
        "purchase_price": Asset.purchase_price,
        "purchase_date": Asset.purchase_date,
        "created_at": Asset.created_at,
    }

    column = sort_columns[sort_by]

    ordering = column.asc() if sort_order == "asc" else column.desc()

    stmt = stmt.order_by(ordering, Asset.id.asc()).offset(offset).limit(limit)

    return list(db.scalars(stmt).all())


def create(db: Session, asset: Asset) -> Asset:
    db.add(asset)
    return asset


def update(asset: Asset, values: dict) -> Asset:
    for field, value in values.items():
        setattr(asset, field, value)

    return asset
