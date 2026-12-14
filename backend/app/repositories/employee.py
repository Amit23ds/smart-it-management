from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.employee import Employee
from app.models.enums import EmploymentStatus


def get_by_id(
    db: Session,
    employee_id: int,
    for_update: bool = False,
) -> Employee | None:

    stmt = select(Employee).where(Employee.id == employee_id)

    if for_update:
        stmt = stmt.with_for_update()

    return db.scalar(stmt)


def get_by_employee_code(
    db: Session,
    employee_code: str,
) -> Employee | None:

    return db.scalar(select(Employee).where(Employee.employee_id == employee_code))


def get_by_email(
    db: Session,
    email: str,
) -> Employee | None:

    return db.scalar(select(Employee).where(Employee.email == email))


def get_all(
    db: Session,
    department: str | None = None,
    employment_status: EmploymentStatus | None = None,
    offset: int = 0,
    limit: int = 100,
) -> list[Employee]:

    stmt = select(Employee)

    if department:
        stmt = stmt.where(Employee.department.ilike(department))

    if employment_status:
        stmt = stmt.where(Employee.employment_status == employment_status)

    stmt = stmt.order_by(Employee.id.desc()).offset(offset).limit(limit)

    return list(db.scalars(stmt).all())


def create(
    db: Session,
    employee: Employee,
) -> Employee:

    db.add(employee)
    return employee


def update(
    employee: Employee,
    values: dict,
) -> Employee:

    for field, value in values.items():
        setattr(employee, field, value)

    return employee
