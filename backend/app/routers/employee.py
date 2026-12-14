from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.enums import EmploymentStatus
from app.schemas.employee import (
    EmployeeCreate,
    EmployeeResponse,
    EmployeeUpdate,
)
from app.services import employee as service

router = APIRouter(
    prefix="/employees",
    tags=["Employees"],
)

DatabaseSession = Annotated[Session, Depends(get_db)]
EmployeeId = Annotated[int, Path(gt=0)]


@router.post(
    "",
    response_model=EmployeeResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_employee(
    data: EmployeeCreate,
    db: DatabaseSession,
):
    return service.create_employee(db, data)


@router.get(
    "",
    response_model=list[EmployeeResponse],
)
def list_employees(
    db: DatabaseSession,
    department: str | None = None,
    employment_status: EmploymentStatus | None = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 100,
):
    return service.list_employees(
        db=db,
        department=department,
        employment_status=employment_status,
        offset=offset,
        limit=limit,
    )


@router.get(
    "/{id}",
    response_model=EmployeeResponse,
)
def get_employee(
    id: EmployeeId,
    db: DatabaseSession,
):
    return service.get_employee(db, id)


@router.patch(
    "/{id}",
    response_model=EmployeeResponse,
)
def update_employee(
    id: EmployeeId,
    data: EmployeeUpdate,
    db: DatabaseSession,
):
    return service.update_employee(db, id, data)
