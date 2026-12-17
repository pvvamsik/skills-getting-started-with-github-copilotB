import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        activity = {
            "description": "Test",
            "schedule": "Test",
            "max_participants": 3,
            "participants": ["first@example.com", "second@example.com"],
        }
        self.activities_patch = patch.dict(activities, {"Test Activity": activity})
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)
        self.client = TestClient(app)

    def test_unregister_removes_only_the_requested_participant(self):
        response = self.client.delete(
            "/activities/Test Activity/signup", params={"email": "first@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["message"], "Unregistered first@example.com from Test Activity")
        self.assertEqual(
            self.client.get("/activities").json()["Test Activity"]["participants"],
            ["second@example.com"],
        )

    def test_unregister_unknown_activity(self):
        response = self.client.delete(
            "/activities/Unknown/signup", params={"email": "first@example.com"}
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Activity not found")

    def test_unregister_missing_participant(self):
        response = self.client.delete(
            "/activities/Test Activity/signup", params={"email": "missing@example.com"}
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Student not signed up for this activity")
        self.assertEqual(
            activities["Test Activity"]["participants"],
            ["first@example.com", "second@example.com"],
        )
