from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.employee import Employee
from app.models.enums import EmploymentStatus
from app.repositories import employee as repository
from app.schemas.employee import EmployeeCreate, EmployeeUpdate


def validate_unique_fields(
    db: Session,
    employee_code: str | None = None,
    email: str | None = None,
    exclude_id: int | None = None,
) -> None:

    if employee_code is not None:
        existing = repository.get_by_employee_code(db, employee_code)

        if existing and existing.id != exclude_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Employee ID already exists",
            )

    if email is not None:
        existing = repository.get_by_email(db, email)

        if existing and existing.id != exclude_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email address already exists",
            )


def commit_employee(
    db: Session,
    employee: Employee,
) -> Employee:

    try:
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Employee ID or email already exists",
            ) from exc

        raise

    db.refresh(employee)
    return employee


def create_employee(
    db: Session,
    data: EmployeeCreate,
) -> Employee:

    validate_unique_fields(
        db,
        employee_code=data.employee_id,
        email=data.email,
    )

    employee = Employee(**data.model_dump())

    repository.create(db, employee)

    return commit_employee(db, employee)


def get_employee(
    db: Session,
    employee_id: int,
    for_update: bool = False,
) -> Employee:

    employee = repository.get_by_id(
        db,
        employee_id,
        for_update=for_update,
    )

    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found",
        )

    return employee


def list_employees(
    db: Session,
    department: str | None = None,
    employment_status: EmploymentStatus | None = None,
    offset: int = 0,
    limit: int = 100,
) -> list[Employee]:

    return repository.get_all(
        db=db,
        department=department,
        employment_status=employment_status,
        offset=offset,
        limit=limit,
    )


def update_employee(
    db: Session,
    employee_id: int,
    data: EmployeeUpdate,
) -> Employee:

    employee = get_employee(db, employee_id, for_update=True)

    values = data.model_dump(exclude_unset=True)

    validate_unique_fields(
        db,
        employee_code=values.get("employee_id"),
        email=values.get("email"),
        exclude_id=employee_id,
    )

    repository.update(employee, values)

    return commit_employee(db, employee)
