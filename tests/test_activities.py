import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client(monkeypatch):
    test_activity = {
        "description": "Test activity description",
        "schedule": "Mondays, 3:00 PM - 4:00 PM",
        "max_participants": 3,
        "participants": ["first@example.com"],
    }
    monkeypatch.setitem(activities, "Test Activity", test_activity)
    with TestClient(app) as test_client:
        yield test_client


def test_get_activities_returns_activity_details(client):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json()["Test Activity"] == {
        "description": "Test activity description",
        "schedule": "Mondays, 3:00 PM - 4:00 PM",
        "max_participants": 3,
        "participants": ["first@example.com"],
    }


def test_signup_adds_participant(client):
    response = client.post(
        "/activities/Test Activity/signup", params={"email": "new@example.com"}
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Signed up new@example.com for Test Activity"
    }
    assert activities["Test Activity"]["participants"] == [
        "first@example.com",
        "new@example.com",
    ]


def test_signup_unknown_activity_returns_not_found(client):
    response = client.post(
        "/activities/Unknown/signup", params={"email": "new@example.com"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_duplicate_participant_returns_bad_request(client):
    response = client.post(
        "/activities/Test Activity/signup", params={"email": "first@example.com"}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert activities["Test Activity"]["participants"] == ["first@example.com"]
