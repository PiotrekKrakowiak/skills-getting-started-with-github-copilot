import unittest

from fastapi.testclient import TestClient

from src.app import app


class RootTests(unittest.TestCase):
    def test_root_redirects_to_static_index(self):
        with TestClient(app) as client:
            response = client.get("/", follow_redirects=False)

        self.assertEqual(response.status_code, 307)
        self.assertEqual(response.headers["location"], "/static/index.html")
