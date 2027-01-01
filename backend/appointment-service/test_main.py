# Tests for the appointment endpoints in main.py. Run them with:
#   python -m pytest
#
# pytest finds files named test_*.py and runs every function in them whose
# name starts with test_. Each test sends a request, then checks the response.
#
# The "assert" keyword means "this must be true":
#   - if the condition is true, nothing happens, and the test keeps going
#   - if it's false, Python raises an AssertionError. The test stops there and
#     fails, and pytest shows the values it compared (such as "assert 1 == 2")
# A test passes when it reaches the end without an error.

# TestClient: a pretend phone. It sends requests to the app in memory, so the
# server doesn't need to be running.
from fastapi.testclient import TestClient
from main import app
import pytest

# The whole module is imported too, so the fixture can reset main.next_id.
# "from main import next_id" would make a separate name, and changing that
# wouldn't change the real counter.
import main


# A fixture is setup code that pytest runs for the tests. autouse=True runs it
# before every test, so each one starts clean and doesn't depend on the others.
@pytest.fixture(autouse=True)
def reset_appointments():
    # Reset the appointments list and next_id before each test
    main.appointments.clear()
    main.next_id = 1


client = TestClient(app)


# With nothing saved, GET returns 200 (OK) and an empty list.
def test_get_appointments():
    response = client.get("/appointments")
    assert response.status_code == 200
    assert response.json() == []  # json() turns the JSON body into Python data


# A valid POST returns 201 (Created) and the saved appointment: everything we
# sent, plus the id the server picked.
def test_create_appointment():
    appointment_data = {
        "title": "Doctor's Appointment",
        "starts_at": "2024-06-15T10:00:00",
        "location": "Clinic",
        "notes": "Bring medical records"
    }
    # json= sends the dictionary as the JSON body of the request
    response = client.post("/appointments", json=appointment_data)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == appointment_data["title"]
    assert data["starts_at"] == appointment_data["starts_at"]
    assert data["location"] == appointment_data["location"]
    assert data["notes"] == appointment_data["notes"]


# Two POSTs get different ids, and GET then returns both appointments. This
# catches the bug where the counter restarted at 1 on every request.
def test_create_and_get_two_appointments():
    appointment_data = {
        "title": "Doctor's Appointment",
        "starts_at": "2024-06-15T10:00:00",
        "location": "Clinic",
        "notes": "Bring medical records"
    }

    response = client.post("/appointments", json=appointment_data)
    assert response.status_code == 201

    appointment_data_2 = {
        "title": "Meeting with Client",
        "starts_at": "2024-06-16T14:00:00",
        "location": "Office",
        "notes": "Discuss project scope"
    }
    response2 = client.post("/appointments", json=appointment_data_2)
    assert response2.status_code == 201

    response = client.get("/appointments")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2  # len() counts the items in the list
    assert data[0]["id"] == 1  # lists start at 0, so data[0] is the first item
    assert data[1]["id"] == 2


# Bad data is rejected: the min_length=1 rule in models.py doesn't allow an
# empty title, so create_appointment never runs.
def test_create_appointment_with_empty_title_returns_422():
    appointment_data = {
        "title": "",  # Empty title, which is invalid
        "starts_at": "2024-06-17T09:00:00",
        "location": "Gym",
        "notes": "Leg Day"
    }
    response = client.post("/appointments", json=appointment_data)
    assert response.status_code == 422  # Unprocessable Entity
    data = response.json()
    assert "detail" in data  # FastAPI lists what was wrong under "detail"

def test_create_one_early_appointment_and_one_late_appointment():
    early_appointment_data = {
        "title": "Early Appointment",
        "starts_at": "2024-06-15T08:00:00",
        "location": "Early Clinic",
        "notes": "Early checkup"
    }
    late_appointment_data = {
        "title": "Late Appointment",
        "starts_at": "2024-06-15T18:00:00",
        "location": "Late Clinic",
        "notes": "Evening checkup"
    }

    response2 = client.post("/appointments", json=late_appointment_data)
    assert response2.status_code == 201
    response1 = client.post("/appointments", json=early_appointment_data)
    assert response1.status_code == 201

    response = client.get("/appointments")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["title"] == early_appointment_data["title"]
    assert data[1]["title"] == late_appointment_data["title"]

def test_get_an_appointment_by_id():
    appointment_data = {
        "title": "Doctor's Appointment",
        "starts_at": "2024-06-15T10:00:00",
        "location": "Clinic",
        "notes": "Bring medical records"
    }
    response = client.post("/appointments", json=appointment_data)
    assert response.status_code == 201
    appointment_id = response.json()["id"]

    response = client.get(f"/appointments/{appointment_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == appointment_id
    assert data["title"] == appointment_data["title"]

def test_get_an_appointment_by_id_not_found():
    missing_id = 999
    response = client.get(f"/appointments/{missing_id}")  # Non-existent ID
    assert response.status_code == 404
    data = response.json()
    assert data["detail"] == "Appointment not found"
