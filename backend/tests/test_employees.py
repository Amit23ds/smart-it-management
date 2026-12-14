import pytest


@pytest.fixture
def employee_data():
    return {
        "employee_id": "TEST001",
        "employee_name": "Test Employee",
        "email": "test@example.com",
        "department": "Engineering",
        "employment_status": "Active",
    }


def test_create_employee(client, employee_data):
    response = client.post("/employees", json=employee_data)

    assert response.status_code == 201
    assert response.json()["employee_id"] == "TEST001"
    assert response.json()["employment_status"] == "Active"


def test_duplicate_employee_id(client, employee_data):
    client.post("/employees", json=employee_data)

    employee_data["email"] = "another@example.com"

    response = client.post("/employees", json=employee_data)

    assert response.status_code == 409


def test_duplicate_email(client, employee_data):
    client.post("/employees", json=employee_data)

    employee_data["employee_id"] = "TEST002"

    response = client.post("/employees", json=employee_data)

    assert response.status_code == 409


def test_duplicate_email_case_insensitive(client, employee_data):
    client.post("/employees", json=employee_data)

    employee_data["employee_id"] = "TEST002"
    employee_data["email"] = "TEST@example.com"

    response = client.post("/employees", json=employee_data)

    assert response.status_code == 409


@pytest.mark.parametrize(
    "field,value",
    [
        ("email", "invalid-email"),
        ("employee_name", ""),
        ("employee_name", "   "),
        ("employee_id", ""),
        ("department", ""),
        ("employment_status", "Unknown"),
    ],
)
def test_invalid_employee(client, employee_data, field, value):
    employee_data[field] = value

    response = client.post("/employees", json=employee_data)

    assert response.status_code == 422


def test_get_employee(client, employee_data):
    created = client.post("/employees", json=employee_data).json()

    response = client.get(f"/employees/{created['id']}")

    assert response.status_code == 200
    assert response.json()["employee_name"] == "Test Employee"


def test_list_employees(client, employee_data):
    client.post("/employees", json=employee_data)

    response = client.get("/employees")

    assert response.status_code == 200
    assert any(employee["employee_id"] == "TEST001" for employee in response.json())


def test_filter_department(client, employee_data):
    client.post("/employees", json=employee_data)

    response = client.get("/employees?department=Engineering")

    assert response.status_code == 200
    assert len(response.json()) >= 1

    assert all(employee["department"] == "Engineering" for employee in response.json())


def test_update_employee(client, employee_data):
    created = client.post("/employees", json=employee_data).json()

    response = client.patch(
        f"/employees/{created['id']}",
        json={"department": "Finance"},
    )

    assert response.status_code == 200
    assert response.json()["department"] == "Finance"
    assert response.json()["employee_name"] == "Test Employee"


def test_deactivate_employee(client, employee_data):
    created = client.post("/employees", json=employee_data).json()

    response = client.patch(
        f"/employees/{created['id']}",
        json={"employment_status": "Inactive"},
    )

    assert response.status_code == 200
    assert response.json()["employment_status"] == "Inactive"


def test_employee_not_found(client):
    response = client.get("/employees/999999")

    assert response.status_code == 404


def test_update_null_field(client, employee_data):
    created = client.post("/employees", json=employee_data).json()

    response = client.patch(
        f"/employees/{created['id']}",
        json={"employee_name": None},
    )

    assert response.status_code == 422


def test_update_duplicate_email(client, employee_data):
    first = client.post("/employees", json=employee_data).json()

    employee_data["employee_id"] = "TEST002"
    employee_data["email"] = "second@example.com"

    second = client.post("/employees", json=employee_data).json()

    response = client.patch(
        f"/employees/{second['id']}",
        json={"email": first["email"]},
    )

    assert response.status_code == 409
