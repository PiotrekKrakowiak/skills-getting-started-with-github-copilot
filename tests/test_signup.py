from copy import deepcopy
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class SignupTests(unittest.TestCase):
    def setUp(self):
        self.activities = {
            "Chess Club": {"participants": ["other@example.com"]},
            "Art Club": {"participants": []},
        }
        self.original_activities = deepcopy(self.activities)
        self.activities_patch = patch.dict(activities, self.activities, clear=True)
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)
        self.client = self.enterContext(TestClient(app))

    def test_signup_adds_only_the_requested_registration(self):
        response = self.client.post(
            "/activities/Chess%20Club/signup", params={"email": "student@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"message": "Signed up student@example.com for Chess Club"},
        )
        self.assertEqual(
            activities["Chess Club"]["participants"],
            ["other@example.com", "student@example.com"],
        )
        self.assertEqual(activities["Art Club"], self.original_activities["Art Club"])
        listing = self.client.get("/activities")
        self.assertEqual(listing.status_code, 200)
        self.assertEqual(listing.json(), activities)

    def test_duplicate_signup_returns_bad_request_without_changing_activities(self):
        response = self.client.post(
            "/activities/Chess%20Club/signup", params={"email": "other@example.com"}
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(), {"detail": "Student already signed up for this activity"}
        )
        self.assertEqual(activities, self.original_activities)

    def test_unknown_activity_returns_not_found_without_changing_activities(self):
        response = self.client.post(
            "/activities/Missing%20Club/signup", params={"email": "student@example.com"}
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {"detail": "Activity not found"})
        self.assertEqual(activities, self.original_activities)

    def test_missing_email_returns_validation_error_without_changing_activities(self):
        response = self.client.post("/activities/Chess%20Club/signup")

        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json()["detail"][0]["loc"], ["query", "email"])
        self.assertEqual(activities, self.original_activities)
