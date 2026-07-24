from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app

BASE_ACTIVITIES = deepcopy(activities)


@pytest.fixture(autouse=True)
def reset_activities():
    activities.clear()
    activities.update(deepcopy(BASE_ACTIVITIES))


@pytest.fixture()
def client():
    return TestClient(app)


def test_get_activities_returns_activity_list(client):
    # Arrange
    endpoint = "/activities"

    # Act
    response = client.get(endpoint)

    # Assert
    assert response.status_code == 200
    payload = response.json()
    assert "Chess Club" in payload
    assert "participants" in payload["Chess Club"]


def test_signup_adds_participant(client):
    # Arrange
    endpoint = "/activities/Chess%20Club/signup?email=student@mergington.edu"

    # Act
    response = client.post(endpoint)

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == "Signed up student@mergington.edu for Chess Club"

    activities_response = client.get("/activities")
    assert "student@mergington.edu" in activities_response.json()["Chess Club"]["participants"]


def test_duplicate_signup_is_rejected(client):
    # Arrange
    endpoint = "/activities/Chess%20Club/signup?email=student@mergington.edu"

    # Act
    first_response = client.post(endpoint)
    second_response = client.post(endpoint)

    # Assert
    assert first_response.status_code == 200
    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Student is already signed up"


def test_unregister_removes_participant(client):
    # Arrange
    signup_endpoint = "/activities/Chess%20Club/signup?email=student@mergington.edu"
    unregister_endpoint = "/activities/Chess%20Club/unregister?email=student@mergington.edu"

    # Act
    client.post(signup_endpoint)
    response = client.delete(unregister_endpoint)

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == "Removed student@mergington.edu from Chess Club"

    activities_response = client.get("/activities")
    assert "student@mergington.edu" not in activities_response.json()["Chess Club"]["participants"]
