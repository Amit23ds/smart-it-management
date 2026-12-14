from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)

from app.models.enums import AssetCategory, AssetStatus

AssetCode = Annotated[str, StringConstraints(min_length=1, max_length=50)]

AssetName = Annotated[str, StringConstraints(min_length=1, max_length=150)]

ShortText = Annotated[str, StringConstraints(min_length=1, max_length=100)]

Money = Annotated[
    Decimal,
    Field(gt=0, max_digits=14, decimal_places=2),
]


class AssetBase(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    asset_code: AssetCode
    asset_name: AssetName
    asset_category: AssetCategory
    brand: ShortText
    model: ShortText
    serial_number: ShortText
    purchase_date: date
    purchase_price: Money
    warranty_expiry_date: date
    asset_status: AssetStatus = AssetStatus.AVAILABLE
    notes: str | None = None

    @model_validator(mode="after")
    def validate_dates(self) -> Self:
        if self.warranty_expiry_date < self.purchase_date:
            raise ValueError(
                "Warranty expiry date cannot be earlier than purchase date"
            )
        return self


class AssetCreate(AssetBase):
    @model_validator(mode="after")
    def validate_initial_status(self) -> Self:
        if self.asset_status == AssetStatus.ASSIGNED:
            raise ValueError("Use the assignment endpoint to assign an asset")
        return self


class AssetUpdate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    asset_code: AssetCode | None = None
    asset_name: AssetName | None = None
    asset_category: AssetCategory | None = None
    brand: ShortText | None = None
    model: ShortText | None = None
    serial_number: ShortText | None = None
    purchase_date: date | None = None
    purchase_price: Money | None = None
    warranty_expiry_date: date | None = None
    asset_status: AssetStatus | None = None
    notes: str | None = None

    @model_validator(mode="after")
    def validate_update(self) -> Self:
        for field in self.model_fields_set:
            if field != "notes" and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")

        return self


class AssetAssign(BaseModel):
    model_config = ConfigDict(extra="forbid")

    employee_id: Annotated[int, Field(gt=0)]


class AssignedEmployeeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: str
    employee_name: str
    department: str


class AssetResponse(AssetBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    assigned_employee_id: int | None
    assigned_employee: AssignedEmployeeResponse | None

    created_at: datetime
    updated_at: datetime
