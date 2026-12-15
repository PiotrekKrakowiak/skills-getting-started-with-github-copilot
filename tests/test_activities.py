from copy import deepcopy
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class ActivitiesTests(unittest.TestCase):
    def test_listing_returns_activity_details_and_current_participants(self):
        expected = {
            "Chess Club": {
                "description": "Play chess",
                "schedule": "Fridays",
                "max_participants": 12,
                "participants": ["student@example.com"],
            },
            "Art Club": {
                "description": "Make art",
                "schedule": "Wednesdays",
                "max_participants": 20,
                "participants": [],
            },
        }
        with patch.dict(activities, deepcopy(expected), clear=True), TestClient(app) as client:
            response = client.get("/activities")

            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), expected)
            self.assertEqual(activities, expected)
