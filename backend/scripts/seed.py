from datetime import datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models import Asset, Employee, Subscription
from app.models.enums import (
    AssetCategory,
    AssetStatus,
    BillingCycle,
    EmploymentStatus,
    SubscriptionCategory,
    SubscriptionStatus,
)

TODAY = datetime.now(ZoneInfo("Asia/Kolkata")).date()


def seed_employees(db: Session) -> dict[str, Employee]:
    records = [
        ("EMP001", "Arjun Sharma", "Engineering", "Active"),
        ("EMP002", "Priya Verma", "Finance", "Active"),
        ("EMP003", "Rahul Mehta", "Operations", "Active"),
        ("EMP004", "Sneha Patel", "Human Resources", "Active"),
        ("EMP005", "Vikram Rao", "Engineering", "Inactive"),
    ]

    employees = {}

    for code, name, department, status in records:
        employee = db.scalar(select(Employee).where(Employee.employee_id == code))

        if employee is None:
            employee = Employee(
                employee_id=code,
                employee_name=name,
                email=f"{code.lower()}@example.com",
                department=department,
                employment_status=EmploymentStatus(status),
            )

            db.add(employee)

        employees[code] = employee

    db.flush()

    return employees


def seed_assets(
    db: Session,
    employees: dict[str, Employee],
) -> None:

    records = [
        (
            "AST001",
            "MacBook Pro",
            "Laptop",
            "Apple",
            "M4 Pro",
            "145000",
            "Assigned",
            "EMP001",
            15,
        ),
        (
            "AST002",
            "ThinkPad E14",
            "Laptop",
            "Lenovo",
            "E14",
            "65000",
            "Assigned",
            "EMP002",
            120,
        ),
        (
            "AST003",
            "Dell OptiPlex",
            "Desktop",
            "Dell",
            "7020",
            "58000",
            "Available",
            None,
            20,
        ),
        (
            "AST004",
            "Dell UltraSharp",
            "Monitor",
            "Dell",
            "U2723QE",
            "32000",
            "Assigned",
            "EMP003",
            180,
        ),
        (
            "AST005",
            "iPhone 15",
            "Mobile Phone",
            "Apple",
            "15",
            "68000",
            "Under Maintenance",
            None,
            10,
        ),
        (
            "AST006",
            "Network Switch",
            "Networking Equipment",
            "Cisco",
            "CBS350",
            "25000",
            "Available",
            None,
            300,
        ),
        (
            "AST007",
            "Wireless Keyboard",
            "Accessories",
            "Logitech",
            "MX Keys",
            "9500",
            "Available",
            None,
            60,
        ),
        (
            "AST008",
            "HP EliteBook",
            "Laptop",
            "HP",
            "840 G7",
            "55000",
            "Retired",
            None,
            -90,
        ),
        (
            "AST009",
            "Samsung Monitor",
            "Monitor",
            "Samsung",
            "S27",
            "18000",
            "Assigned",
            "EMP004",
            25,
        ),
        (
            "AST010",
            "UPS Backup",
            "Other",
            "APC",
            "BX1100",
            "11000",
            "Available",
            None,
            200,
        ),
    ]

    for (
        code,
        name,
        category,
        brand,
        model,
        price,
        status,
        employee_code,
        warranty_days,
    ) in records:
        existing = db.scalar(select(Asset).where(Asset.asset_code == code))

        if existing is not None:
            continue

        employee = employees.get(employee_code)
        asset_status = AssetStatus(status)

        if asset_status == AssetStatus.ASSIGNED:
            if (
                employee is None
                or employee.employment_status != EmploymentStatus.ACTIVE
            ):
                employee = None
                asset_status = AssetStatus.AVAILABLE

        asset = Asset(
            asset_code=code,
            asset_name=name,
            asset_category=AssetCategory(category),
            brand=brand,
            model=model,
            serial_number=f"SN-{code}",
            purchase_date=TODAY - timedelta(days=365),
            purchase_price=Decimal(price),
            warranty_expiry_date=TODAY + timedelta(days=warranty_days),
            asset_status=asset_status,
            assigned_employee_id=(employee.id if employee else None),
            notes="Illustrative inventory record.",
        )

        db.add(asset)


def seed_subscriptions(db: Session) -> None:
    records = [
        (
            "Google Workspace",
            "Google",
            "Productivity Software",
            "10000",
            "Monthly",
            20,
            16,
            "Active",
            8,
            True,
        ),
        (
            "GitHub Team",
            "GitHub",
            "Developer Tools",
            "24000",
            "Yearly",
            20,
            8,
            "Active",
            20,
            True,
        ),
        (
            "AWS Cloud",
            "Amazon Web Services",
            "Cloud Infrastructure",
            "30000",
            "Quarterly",
            10,
            10,
            "Active",
            12,
            True,
        ),
        (
            "OpenAI API",
            "OpenAI",
            "Artificial Intelligence",
            "15000",
            "Monthly",
            5,
            3,
            "Active",
            18,
            False,
        ),
        (
            "Slack Business",
            "Slack",
            "Communication",
            "36000",
            "Half-Yearly",
            30,
            22,
            "Active",
            80,
            True,
        ),
        (
            "Cloudflare Pro",
            "Cloudflare",
            "Security",
            "12000",
            "Yearly",
            5,
            2,
            "Active",
            150,
            True,
        ),
        (
            "Domain Hosting",
            "GoDaddy",
            "Domain and Hosting",
            "5000",
            "Yearly",
            1,
            0,
            "Expired",
            -15,
            False,
        ),
        (
            "Project Management",
            "Atlassian",
            "Productivity Software",
            "8000",
            "Monthly",
            15,
            3,
            "Cancelled",
            -5,
            False,
        ),
    ]

    for (
        name,
        provider,
        category,
        cost,
        cycle,
        total,
        used,
        status,
        renewal_days,
        auto_renewal,
    ) in records:
        existing = db.scalar(
            select(Subscription.id)
            .where(
                Subscription.subscription_name == name,
                Subscription.service_provider == provider,
            )
            .limit(1)
        )

        if existing is not None:
            continue

        subscription = Subscription(
            subscription_name=name,
            service_provider=provider,
            subscription_category=SubscriptionCategory(category),
            subscription_cost=Decimal(cost),
            billing_cycle=BillingCycle(cycle),
            subscription_start_date=(TODAY - timedelta(days=365)),
            next_renewal_date=(TODAY + timedelta(days=renewal_days)),
            total_licenses=total,
            used_licenses=used,
            subscription_status=SubscriptionStatus(status),
            auto_renewal=auto_renewal,
            notes="Illustrative subscription record.",
        )

        db.add(subscription)


def main() -> None:
    with SessionLocal.begin() as db:
        employees = seed_employees(db)
        seed_assets(db, employees)
        seed_subscriptions(db)

    print("Database seeded successfully.")


if __name__ == "__main__":
    main()
