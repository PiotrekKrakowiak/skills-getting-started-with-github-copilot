from copy import deepcopy
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.activities = {
            "Chess Club": {"participants": ["student@example.com", "other@example.com"]},
            "Art Club": {"participants": ["student@example.com"]},
        }
        self.original_activities = deepcopy(self.activities)
        self.activities_patch = patch.dict(activities, self.activities, clear=True)
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)
        self.client = self.enterContext(TestClient(app))

    def test_unregister_removes_only_the_requested_registration(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "student@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"message": "Unregistered student@example.com from Chess Club"},
        )
        self.assertEqual(activities["Chess Club"]["participants"], ["other@example.com"])
        self.assertEqual(activities["Art Club"]["participants"], ["student@example.com"])
        listing = self.client.get("/activities")
        self.assertEqual(listing.status_code, 200)
        self.assertEqual(listing.json(), activities)

    def test_unregister_removes_legacy_duplicate_registrations(self):
        activities["Chess Club"]["participants"].append("student@example.com")

        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "student@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(activities["Chess Club"]["participants"], ["other@example.com"])

    def test_missing_activity_or_participant_returns_not_found(self):
        for activity, email, detail in (
            ("Missing Club", "student@example.com", "Activity not found"),
            (
                "Chess Club",
                "missing@example.com",
                "Student is not signed up for this activity",
            ),
        ):
            with self.subTest(activity=activity, email=email):
                response = self.client.delete(
                    f"/activities/{activity}/signup", params={"email": email}
                )
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response.json(), {"detail": detail})
                self.assertEqual(activities, self.original_activities)

    def test_missing_email_returns_validation_error_without_changing_activities(self):
        response = self.client.delete("/activities/Chess%20Club/signup")

        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json()["detail"][0]["loc"], ["query", "email"])
        self.assertEqual(activities, self.original_activities)


if __name__ == "__main__":
    unittest.main()
