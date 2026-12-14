from datetime import date, timedelta
from decimal import Decimal

import pytest

from app.services import dashboard as dashboard_service

TODAY = date(2026, 12, 14)


@pytest.fixture(autouse=True)
def freeze_dashboard_date(monkeypatch):
    monkeypatch.setattr(
        dashboard_service,
        "today_ist",
        lambda: TODAY,
    )


def create_subscription(client, **overrides):

    payload = {
        "subscription_name": "Test Subscription",
        "service_provider": "Test Provider",
        "subscription_category": "Developer Tools",
        "subscription_cost": "10000.00",
        "billing_cycle": "Monthly",
        "subscription_start_date": "2026-01-01",
        "next_renewal_date": (TODAY + timedelta(days=10)).isoformat(),
        "total_licenses": 20,
        "used_licenses": 12,
        "subscription_status": "Active",
        "auto_renewal": True,
    }

    payload.update(overrides)

    response = client.post("/subscriptions", json=payload)

    assert response.status_code == 201, response.text

    return response.json()


def create_asset(client, code, **overrides):

    payload = {
        "asset_code": code,
        "asset_name": f"Test Asset {code}",
        "asset_category": "Laptop",
        "brand": "Dell",
        "model": "Latitude",
        "serial_number": f"SN-{code}",
        "purchase_date": "2026-01-01",
        "purchase_price": "50000.00",
        "warranty_expiry_date": (TODAY + timedelta(days=15)).isoformat(),
    }

    payload.update(overrides)

    response = client.post("/assets", json=payload)

    assert response.status_code == 201, response.text

    return response.json()


def test_empty_dashboard(client):

    response = client.get("/dashboard/summary")

    assert response.status_code == 200

    result = response.json()

    assert result["total_it_assets"] == 0
    assert result["assigned_assets"] == 0
    assert result["available_assets"] == 0
    assert result["assets_under_maintenance"] == 0
    assert result["active_subscriptions"] == 0
    assert result["total_unused_licenses"] == 0

    assert Decimal(result["total_asset_purchase_value"]) == Decimal("0.00")

    assert Decimal(result["estimated_monthly_subscription_expenses"]) == Decimal("0.00")

    assert Decimal(result["estimated_annual_subscription_expenses"]) == Decimal("0.00")


def test_dashboard_asset_summary(client):

    assigned_asset = create_asset(client, "DASH001")

    create_asset(
        client,
        "DASH002",
        purchase_price="30000.00",
    )

    maintenance_asset = create_asset(
        client,
        "DASH003",
        purchase_price="20000.00",
    )

    retired_asset = create_asset(
        client,
        "DASH004",
        purchase_price="10000.00",
    )

    response = client.post(
        "/employees",
        json={
            "employee_id": "DASH-EMP001",
            "employee_name": "Dashboard Employee",
            "email": "dashboard@example.com",
            "department": "Engineering",
            "employment_status": "Active",
        },
    )

    assert response.status_code == 201

    employee_id = response.json()["id"]

    response = client.post(
        f"/assets/{assigned_asset['id']}/assign",
        json={"employee_id": employee_id},
    )

    assert response.status_code == 200

    response = client.patch(
        f"/assets/{maintenance_asset['id']}",
        json={"asset_status": "Under Maintenance"},
    )

    assert response.status_code == 200

    response = client.patch(
        f"/assets/{retired_asset['id']}",
        json={"asset_status": "Retired"},
    )

    assert response.status_code == 200

    response = client.get("/dashboard/summary")

    assert response.status_code == 200

    result = response.json()

    assert result["total_it_assets"] == 4
    assert result["assigned_assets"] == 1
    assert result["available_assets"] == 1
    assert result["assets_under_maintenance"] == 1

    assert Decimal(result["total_asset_purchase_value"]) == Decimal("110000.00")


def test_dashboard_subscription_expenses(client):

    create_subscription(
        client,
        subscription_name="Google Workspace",
        service_provider="Google",
        subscription_category="Productivity Software",
        subscription_cost="10000.00",
        billing_cycle="Monthly",
        total_licenses=20,
        used_licenses=12,
    )

    create_subscription(
        client,
        subscription_name="GitHub",
        service_provider="GitHub",
        subscription_cost="24000.00",
        billing_cycle="Yearly",
        total_licenses=20,
        used_licenses=8,
    )

    create_subscription(
        client,
        subscription_name="Cloud Hosting",
        service_provider="AWS",
        subscription_category="Cloud Infrastructure",
        subscription_cost="30000.00",
        billing_cycle="Quarterly",
        total_licenses=10,
        used_licenses=10,
    )

    response = client.get("/dashboard/summary")

    assert response.status_code == 200

    result = response.json()

    assert result["active_subscriptions"] == 3

    assert Decimal(result["estimated_monthly_subscription_expenses"]) == Decimal(
        "22000.00"
    )

    assert Decimal(result["estimated_annual_subscription_expenses"]) == Decimal(
        "264000.00"
    )

    assert result["total_unused_licenses"] == 20

    assert Decimal(result["estimated_monthly_unused_license_cost"]) == Decimal(
        "5200.00"
    )


def test_inactive_subscriptions_excluded(client):

    create_subscription(
        client,
        subscription_name="Active Subscription",
    )

    create_subscription(
        client,
        subscription_name="Expired Subscription",
        subscription_status="Expired",
        subscription_cost="50000.00",
    )

    create_subscription(
        client,
        subscription_name="Cancelled Subscription",
        subscription_status="Cancelled",
        subscription_cost="30000.00",
    )

    response = client.get("/dashboard/summary")

    assert response.status_code == 200

    result = response.json()

    assert result["active_subscriptions"] == 1
    assert result["total_unused_licenses"] == 8

    assert Decimal(result["estimated_monthly_subscription_expenses"]) == Decimal(
        "10000.00"
    )

    assert Decimal(result["estimated_annual_subscription_expenses"]) == Decimal(
        "120000.00"
    )

    assert Decimal(result["estimated_monthly_unused_license_cost"]) == Decimal(
        "4000.00"
    )


def test_expense_breakdown(client):

    create_subscription(
        client,
        subscription_name="GitHub",
        service_provider="GitHub",
        subscription_cost="24000.00",
        billing_cycle="Yearly",
        total_licenses=20,
        used_licenses=8,
    )

    create_subscription(
        client,
        subscription_name="GitHub Additional",
        service_provider="GitHub",
        subscription_cost="12000.00",
        billing_cycle="Yearly",
    )

    create_subscription(
        client,
        subscription_name="AWS",
        service_provider="AWS",
        subscription_category="Cloud Infrastructure",
        subscription_cost="30000.00",
        billing_cycle="Quarterly",
    )

    create_asset(client, "CHART001")

    create_asset(
        client,
        "CHART002",
        asset_category="Monitor",
    )

    response = client.get("/dashboard/expenses")

    assert response.status_code == 200

    result = response.json()

    assert result["currency"] == "INR"

    assert Decimal(result["total_monthly_cost"]) == Decimal("13000.00")

    assert Decimal(result["total_annual_cost"]) == Decimal("156000.00")

    categories = {
        item["name"]: Decimal(item["monthly_cost"])
        for item in result["expenses_by_category"]
    }

    assert categories["Developer Tools"] == Decimal(3000)
    assert categories["Cloud Infrastructure"] == Decimal(10000)

    providers = {
        item["name"]: Decimal(item["monthly_cost"])
        for item in result["expenses_by_provider"]
    }

    assert providers["GitHub"] == Decimal(3000)
    assert providers["AWS"] == Decimal(10000)

    asset_categories = {
        item["name"]: item["count"] for item in result["assets_by_category"]
    }

    assert asset_categories["Laptop"] == 1
    assert asset_categories["Monitor"] == 1

    statuses = {item["name"]: item["count"] for item in result["assets_by_status"]}

    assert statuses["Available"] == 2

    github = next(
        item
        for item in result["license_utilization"]
        if item["subscription_name"] == "GitHub"
    )

    assert github["low_utilization"] is True

    assert Decimal(github["utilization_percentage"]) == Decimal("40.00")


def test_upcoming_renewal_boundaries(client):

    for days in [-1, 0, 15, 30, 31]:
        create_subscription(
            client,
            subscription_name=f"Renewal {days}",
            next_renewal_date=(TODAY + timedelta(days=days)).isoformat(),
        )

    create_subscription(
        client,
        subscription_name="Cancelled",
        subscription_status="Cancelled",
    )

    create_subscription(
        client,
        subscription_name="Expired",
        subscription_status="Expired",
    )

    response = client.get("/dashboard/upcoming-renewals")

    assert response.status_code == 200

    result = response.json()

    names = [item["subscription_name"] for item in result["upcoming_renewals"]]

    assert names == [
        "Renewal 0",
        "Renewal 15",
        "Renewal 30",
    ]

    assert result["from_date"] == TODAY.isoformat()

    assert result["to_date"] == (TODAY + timedelta(days=30)).isoformat()

    response = client.get("/dashboard/summary")

    assert response.json()["subscriptions_renewing_within_30_days"] == 3


def test_warranty_expiry_boundaries(client):

    for days in [-1, 0, 15, 30, 31]:
        create_asset(
            client,
            f"WARRANTY-{days}",
            warranty_expiry_date=(TODAY + timedelta(days=days)).isoformat(),
        )

    retired = create_asset(
        client,
        "WARRANTY-RETIRED",
    )

    response = client.patch(
        f"/assets/{retired['id']}",
        json={"asset_status": "Retired"},
    )

    assert response.status_code == 200

    response = client.get("/dashboard/upcoming-renewals")

    assert response.status_code == 200

    codes = [
        item["asset_code"] for item in response.json()["upcoming_warranty_expirations"]
    ]

    assert codes == [
        "WARRANTY-0",
        "WARRANTY-15",
        "WARRANTY-30",
    ]

    response = client.get("/dashboard/summary")

    assert response.json()["warranties_expiring_within_30_days"] == 3


def test_dashboard_financial_precision(client):

    for index in range(3):
        create_subscription(
            client,
            subscription_name=f"Quarterly {index}",
            subscription_cost="100.00",
            billing_cycle="Quarterly",
            total_licenses=10,
            used_licenses=0,
        )

    response = client.get("/dashboard/summary")

    assert response.status_code == 200

    result = response.json()

    assert Decimal(result["estimated_monthly_subscription_expenses"]) == Decimal(
        "100.00"
    )

    assert Decimal(result["estimated_annual_subscription_expenses"]) == Decimal(
        "1200.00"
    )

    assert Decimal(result["estimated_monthly_unused_license_cost"]) == Decimal("100.00")


def test_empty_expense_breakdown(client):

    response = client.get("/dashboard/expenses")

    assert response.status_code == 200

    result = response.json()

    assert result["expenses_by_category"] == []
    assert result["expenses_by_provider"] == []
    assert result["assets_by_category"] == []
    assert result["assets_by_status"] == []
    assert result["license_utilization"] == []

    assert Decimal(result["total_monthly_cost"]) == Decimal("0.00")


def test_empty_upcoming_events(client):

    response = client.get("/dashboard/upcoming-renewals")

    assert response.status_code == 200

    result = response.json()

    assert result["upcoming_renewals"] == []
    assert result["upcoming_warranty_expirations"] == []
