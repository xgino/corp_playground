# tests/api/health/test_health.py
from rest_framework.test import APITestCase


class HealthEndpointTests(APITestCase):
    def test_returns_status_ok_and_service_name(self):
        response = self.client.get("/api/health/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok", "service": "corp_playground"})

    def test_is_public_without_login(self):
        response = self.client.get("/api/health/")

        self.assertEqual(response.status_code, 200)

    def test_rejects_post(self):
        response = self.client.post("/api/health/", {})

        self.assertEqual(response.status_code, 405)
