# tests/api/test_health.py
from django.test import SimpleTestCase
from rest_framework.test import APIClient


class HealthVersionTests(SimpleTestCase):
    def setUp(self):
        self.client = APIClient()

    def test_get_returns_status_ok_and_version(self):
        response = self.client.get("/api/health/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok", "version": "0.1.0"})

    def test_post_is_not_allowed(self):
        response = self.client.post("/api/health/", {}, format="json")

        self.assertEqual(response.status_code, 405)
