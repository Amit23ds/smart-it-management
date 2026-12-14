from decimal import Decimal

import pytest


@pytest.fixture
def asset_data():
    return {
        "asset_code": "TEST-AST001",
        "asset_name": "Test Laptop",
        "asset_category": "Laptop",
        "brand": "Dell",
        "model": "Latitude",
        "serial_number": "TEST-SN001",
        "purchase_date": "2026-01-01",
        "purchase_price": "50000.00",
        "warranty_expiry_date": "2027-01-01",
        "notes": "Test asset",
    }


@pytest.fixture
def employee(client):
    response = client.post(
        "/employees",
        json={
            "employee_id": "ASSET-EMP001",
            "employee_name": "Asset Test Employee",
            "email": "asset-test@example.com",
            "department": "Engineering",
            "employment_status": "Active",
        },
    )

    assert response.status_code == 201
    return response.json()


@pytest.fixture
def asset(client, asset_data):
    response = client.post("/assets", json=asset_data)

    assert response.status_code == 201
    return response.json()


def test_create_asset(client, asset_data):
    response = client.post("/assets", json=asset_data)

    assert response.status_code == 201

    result = response.json()

    assert result["asset_code"] == "TEST-AST001"
    assert result["asset_status"] == "Available"
    assert result["assigned_employee_id"] is None


def test_duplicate_asset_code(client, asset_data, asset):
    response = client.post("/assets", json=asset_data)

    assert response.status_code == 409


@pytest.mark.parametrize(
    "field,value",
    [
        ("purchase_price", 0),
        ("purchase_price", -100),
        ("purchase_price", "100.123"),
        ("asset_name", ""),
        ("asset_category", "Unknown"),
        ("warranty_expiry_date", "2025-01-01"),
        ("asset_status", "Assigned"),
    ],
)
def test_invalid_asset(client, asset_data, field, value):
    asset_data[field] = value

    response = client.post("/assets", json=asset_data)

    assert response.status_code == 422


def test_get_asset(client, asset):
    response = client.get(f"/assets/{asset['id']}")

    assert response.status_code == 200
    assert response.json()["asset_name"] == "Test Laptop"


def test_asset_not_found(client):
    response = client.get("/assets/999999")

    assert response.status_code == 404


def test_list_assets(client, asset):
    response = client.get("/assets")

    assert response.status_code == 200
    assert any(item["id"] == asset["id"] for item in response.json())


def test_filter_category(client, asset):
    response = client.get("/assets?category=Laptop")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["asset_category"] == "Laptop"


def test_filter_status(client, asset):
    response = client.get("/assets?status=Available")

    assert response.status_code == 200
    assert len(response.json()) == 1


@pytest.mark.parametrize(
    "term",
    ["test laptop", "test-ast001", "test-sn001"],
)
def test_search_asset(client, asset, term):
    response = client.get("/assets", params={"search": term})

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_sort_assets(client, asset, asset_data):
    asset_data["asset_code"] = "TEST-AST002"
    asset_data["purchase_price"] = "20000.00"

    response = client.post("/assets", json=asset_data)

    assert response.status_code == 201

    response = client.get("/assets?sort_by=purchase_price&sort_order=asc")

    assert response.status_code == 200

    prices = [Decimal(item["purchase_price"]) for item in response.json()]

    assert len(prices) == 2
    assert prices == sorted(prices)


def test_update_asset(client, asset):
    response = client.patch(
        f"/assets/{asset['id']}",
        json={
            "asset_name": "Updated Laptop",
            "purchase_price": "55000.00",
        },
    )

    assert response.status_code == 200
    assert response.json()["asset_name"] == "Updated Laptop"
    assert Decimal(response.json()["purchase_price"]) == Decimal("55000.00")


def test_update_invalid_warranty(client, asset):
    response = client.patch(
        f"/assets/{asset['id']}",
        json={"warranty_expiry_date": "2025-01-01"},
    )

    assert response.status_code == 422


def test_update_null_field(client, asset):
    response = client.patch(
        f"/assets/{asset['id']}",
        json={"asset_name": None},
    )

    assert response.status_code == 422


def test_assign_asset(client, asset, employee):
    response = client.post(
        f"/assets/{asset['id']}/assign",
        json={"employee_id": employee["id"]},
    )

    assert response.status_code == 200

    result = response.json()

    assert result["asset_status"] == "Assigned"
    assert result["assigned_employee_id"] == employee["id"]
    assert result["assigned_employee"]["employee_name"] == employee["employee_name"]


def test_assign_to_inactive_employee(client, asset, employee):
    response = client.patch(
        f"/employees/{employee['id']}",
        json={"employment_status": "Inactive"},
    )

    assert response.status_code == 200

    response = client.post(
        f"/assets/{asset['id']}/assign",
        json={"employee_id": employee["id"]},
    )

    assert response.status_code == 409


def test_assign_to_missing_employee(client, asset):
    response = client.post(
        f"/assets/{asset['id']}/assign",
        json={"employee_id": 999999},
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    "asset_status",
    ["Under Maintenance", "Retired"],
)
def test_cannot_assign_unavailable_asset(client, asset, employee, asset_status):
    response = client.patch(
        f"/assets/{asset['id']}",
        json={"asset_status": asset_status},
    )

    assert response.status_code == 200

    response = client.post(
        f"/assets/{asset['id']}/assign",
        json={"employee_id": employee["id"]},
    )

    assert response.status_code == 409


def test_cannot_assign_twice(client, asset, employee):
    endpoint = f"/assets/{asset['id']}/assign"

    response = client.post(
        endpoint,
        json={"employee_id": employee["id"]},
    )

    assert response.status_code == 200

    response = client.post(
        endpoint,
        json={"employee_id": employee["id"]},
    )

    assert response.status_code == 409


def test_unassign_asset(client, asset, employee):
    response = client.post(
        f"/assets/{asset['id']}/assign",
        json={"employee_id": employee["id"]},
    )

    assert response.status_code == 200

    response = client.post(f"/assets/{asset['id']}/unassign")

    assert response.status_code == 200

    result = response.json()

    assert result["asset_status"] == "Available"
    assert result["assigned_employee_id"] is None
    assert result["assigned_employee"] is None


def test_unassign_available_asset(client, asset):
    response = client.post(f"/assets/{asset['id']}/unassign")

    assert response.status_code == 409


def test_filter_assets_by_employee(client, asset, employee):
    response = client.post(
        f"/assets/{asset['id']}/assign",
        json={"employee_id": employee["id"]},
    )

    assert response.status_code == 200

    response = client.get(f"/assets?assigned_employee_id={employee['id']}")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == asset["id"]


def test_cannot_bypass_assignment(client, asset):
    response = client.patch(
        f"/assets/{asset['id']}",
        json={"asset_status": "Assigned"},
    )

    assert response.status_code == 409


def test_unassign_before_maintenance(client, asset, employee):
    response = client.post(
        f"/assets/{asset['id']}/assign",
        json={"employee_id": employee["id"]},
    )

    assert response.status_code == 200

    response = client.patch(
        f"/assets/{asset['id']}",
        json={"asset_status": "Under Maintenance"},
    )

    assert response.status_code == 409
