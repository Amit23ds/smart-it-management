from concurrent.futures import ThreadPoolExecutor
from datetime import date
from decimal import Decimal
from threading import Barrier
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models import Asset, Employee
from app.models.enums import (
    AssetCategory,
    AssetStatus,
    EmploymentStatus,
)
from app.services.asset import assign_asset


def test_concurrent_asset_assignment(test_engine):

    suffix = uuid4().hex[:12]

    asset_code = f"CON-AST-{suffix}"

    employee_codes = [
        f"CON-EMP1-{suffix}",
        f"CON-EMP2-{suffix}",
    ]

    barrier = Barrier(2)

    try:
        with Session(test_engine) as db:
            employees = [
                Employee(
                    employee_id=code,
                    employee_name=f"Employee {index}",
                    email=f"{code.lower()}@example.com",
                    department="Engineering",
                    employment_status=EmploymentStatus.ACTIVE,
                )
                for index, code in enumerate(employee_codes)
            ]

            asset = Asset(
                asset_code=asset_code,
                asset_name="Concurrent Test Laptop",
                asset_category=AssetCategory.LAPTOP,
                brand="Dell",
                model="Latitude",
                serial_number=f"SN-{suffix}",
                purchase_date=date(2026, 1, 1),
                purchase_price=Decimal("50000.00"),
                warranty_expiry_date=date(2027, 1, 1),
                asset_status=AssetStatus.AVAILABLE,
            )

            db.add_all([*employees, asset])
            db.flush()

            asset_id = asset.id
            employee_ids = [employee.id for employee in employees]

            db.commit()

        def attempt_assignment(employee_id: int) -> int:
            with Session(test_engine) as db:
                barrier.wait(timeout=10)

                try:
                    assign_asset(db, asset_id, employee_id)
                    return 200

                except HTTPException as exc:
                    db.rollback()
                    return exc.status_code

        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(
                executor.map(
                    attempt_assignment,
                    employee_ids,
                )
            )

        assert sorted(results) == [200, 409]

        with Session(test_engine) as db:
            stored_asset = db.get(Asset, asset_id)

            assert stored_asset is not None
            assert stored_asset.asset_status == AssetStatus.ASSIGNED
            assert stored_asset.assigned_employee_id in employee_ids

    finally:
        with test_engine.begin() as connection:
            connection.execute(delete(Asset).where(Asset.asset_code == asset_code))

            connection.execute(
                delete(Employee).where(Employee.employee_id.in_(employee_codes))
            )
