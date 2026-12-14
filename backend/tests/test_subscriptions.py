from decimal import Decimal

import pytest


@pytest.fixture
def subscription_data():
    return {
        "subscription_name": "Test GitHub",
        "service_provider": "GitHub",
        "subscription_category": "Developer Tools",
        "subscription_cost": "24000.00",
        "billing_cycle": "Yearly",
        "subscription_start_date": "2026-01-15",
        "next_renewal_date": "2027-01-15",
        "total_licenses": 20,
        "used_licenses": 8,
        "subscription_status": "Active",
        "auto_renewal": True,
        "notes": "Test subscription",
    }


@pytest.fixture
def subscription(client, subscription_data):
    response = client.post(
        "/subscriptions",
        json=subscription_data,
    )

    assert response.status_code == 201

    return response.json()


def test_create_subscription(client, subscription_data):
    response = client.post(
        "/subscriptions",
        json=subscription_data,
    )

    assert response.status_code == 201

    result = response.json()

    assert result["subscription_name"] == "Test GitHub"
    assert result["subscription_status"] == "Active"

    assert Decimal(result["monthly_equivalent_cost"]) == Decimal("2000.00")

    assert Decimal(result["annual_equivalent_cost"]) == Decimal("24000.00")

    assert result["unused_licenses"] == 12

    assert Decimal(result["license_utilization"]) == Decimal("40.00")

    assert Decimal(result["estimated_monthly_unused_license_cost"]) == Decimal(
        "1200.00"
    )

    assert result["low_utilization"] is True


@pytest.mark.parametrize(
    "field,value",
    [
        ("subscription_cost", 0),
        ("subscription_cost", -500),
        ("subscription_cost", "100.123"),
        ("total_licenses", 0),
        ("used_licenses", -1),
        ("used_licenses", 21),
        ("billing_cycle", "Weekly"),
        ("subscription_status", "Unknown"),
        ("subscription_category", "Unknown"),
        ("subscription_name", ""),
        ("service_provider", "   "),
        ("next_renewal_date", "2025-01-01"),
    ],
)
def test_invalid_subscription(client, subscription_data, field, value):
    subscription_data[field] = value

    response = client.post(
        "/subscriptions",
        json=subscription_data,
    )

    assert response.status_code == 422


def test_get_subscription(client, subscription):
    response = client.get(f"/subscriptions/{subscription['id']}")

    assert response.status_code == 200
    assert response.json()["subscription_name"] == "Test GitHub"


def test_subscription_not_found(client):
    response = client.get("/subscriptions/999999")

    assert response.status_code == 404


def test_list_subscriptions(client, subscription):
    response = client.get("/subscriptions")

    assert response.status_code == 200

    assert any(item["id"] == subscription["id"] for item in response.json())


@pytest.mark.parametrize(
    "params",
    [
        {"status": "Active"},
        {"billing_cycle": "Yearly"},
        {"category": "Developer Tools"},
        {"search": "github"},
        {"search": "TEST GITHUB"},
    ],
)
def test_subscription_filters(client, subscription, params):
    response = client.get(
        "/subscriptions",
        params=params,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1

    assert response.json()[0]["id"] == subscription["id"]


def test_update_subscription(client, subscription):
    response = client.patch(
        f"/subscriptions/{subscription['id']}",
        json={
            "used_licenses": 15,
            "subscription_cost": "30000.00",
            "auto_renewal": False,
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["used_licenses"] == 15
    assert result["unused_licenses"] == 5
    assert result["auto_renewal"] is False

    assert Decimal(result["monthly_equivalent_cost"]) == Decimal("2500.00")

    assert Decimal(result["license_utilization"]) == Decimal("75.00")

    assert result["low_utilization"] is False


@pytest.mark.parametrize(
    "payload",
    [
        {"used_licenses": 21},
        {"total_licenses": 5},
        {"next_renewal_date": "2025-01-01"},
        {"subscription_start_date": "2028-01-01"},
        {"subscription_cost": None},
    ],
)
def test_invalid_subscription_update(client, subscription, payload):
    response = client.patch(
        f"/subscriptions/{subscription['id']}",
        json=payload,
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "cycle,expected",
    [
        ("Monthly", "2027-02-15"),
        ("Quarterly", "2027-04-15"),
        ("Half-Yearly", "2027-07-15"),
        ("Yearly", "2028-01-15"),
    ],
)
def test_renew_subscription(client, subscription_data, cycle, expected):
    subscription_data["billing_cycle"] = cycle

    created = client.post(
        "/subscriptions",
        json=subscription_data,
    )

    assert created.status_code == 201

    subscription_id = created.json()["id"]

    response = client.post(f"/subscriptions/{subscription_id}/renew")

    assert response.status_code == 200

    assert response.json()["next_renewal_date"] == expected


@pytest.mark.parametrize(
    "status",
    ["Expired", "Cancelled"],
)
def test_cannot_renew_inactive_subscription(client, subscription_data, status):
    subscription_data["subscription_status"] = status

    created = client.post(
        "/subscriptions",
        json=subscription_data,
    )

    assert created.status_code == 201

    subscription_id = created.json()["id"]

    response = client.post(f"/subscriptions/{subscription_id}/renew")

    assert response.status_code == 409


def test_renew_missing_subscription(client):
    response = client.post("/subscriptions/999999/renew")

    assert response.status_code == 404


def test_low_utilization_boundary(client, subscription):
    response = client.patch(
        f"/subscriptions/{subscription['id']}",
        json={"used_licenses": 10},
    )

    assert response.status_code == 200
    assert response.json()["low_utilization"] is False


def test_clear_subscription_notes(client, subscription):
    response = client.patch(
        f"/subscriptions/{subscription['id']}",
        json={"notes": None},
    )

    assert response.status_code == 200
    assert response.json()["notes"] is None


def test_sort_subscriptions(client, subscription, subscription_data):
    subscription_data["subscription_name"] = "Test Slack"
    subscription_data["subscription_cost"] = "12000.00"

    response = client.post(
        "/subscriptions",
        json=subscription_data,
    )

    assert response.status_code == 201

    response = client.get(
        "/subscriptions",
        params={
            "sort_by": "subscription_cost",
            "sort_order": "asc",
        },
    )

    assert response.status_code == 200

    costs = [Decimal(item["subscription_cost"]) for item in response.json()]

    assert len(costs) == 2
    assert costs == sorted(costs)
