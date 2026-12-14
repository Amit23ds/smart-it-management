from datetime import datetime
from typing import Annotated, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    StringConstraints,
    field_validator,
    model_validator,
)

from app.models.enums import EmploymentStatus

EmployeeCode = Annotated[str, StringConstraints(min_length=1, max_length=50)]

EmployeeName = Annotated[str, StringConstraints(min_length=1, max_length=150)]

Department = Annotated[str, StringConstraints(min_length=1, max_length=100)]


class EmployeeBase(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    employee_id: EmployeeCode
    employee_name: EmployeeName
    email: EmailStr
    department: Department
    employment_status: EmploymentStatus = EmploymentStatus.ACTIVE

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        if len(value) > 255:
            raise ValueError("Email must not exceed 255 characters")
        return value.lower()


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    employee_id: EmployeeCode | None = None
    employee_name: EmployeeName | None = None
    email: EmailStr | None = None
    department: Department | None = None
    employment_status: EmploymentStatus | None = None

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str | None) -> str | None:
        if value is not None:
            if len(value) > 255:
                raise ValueError("Email must not exceed 255 characters")
            return value.lower()
        return value

    @model_validator(mode="after")
    def validate_update(self) -> Self:
        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self


class EmployeeResponse(EmployeeBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
