# tests/api/test_contact_rate_limit.py
from django.conf import settings
from django.core.cache import cache
from django.test import SimpleTestCase, override_settings
from rest_framework.test import APIClient

URL = "/api/contact/"
VALID = {"name": "Sanne", "message": "Hallo, ik heb een vraag."}


class ContactRateLimitTests(SimpleTestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)
        self.client = APIClient()

    def post(self, data=VALID, **extra):
        return self.client.post(URL, data, format="json", **extra)

    def test_sixth_post_with_default_rate_returns_429_with_body_and_retry_after(self):
        for _ in range(5):
            self.assertEqual(self.post().status_code, 201)

        response = self.post()

        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.json(), {"detail": "Too many requests", "code": "throttled"})
        self.assertIn("Retry-After", response)
        self.assertGreaterEqual(int(response["Retry-After"]), 1)
        self.assertLessEqual(int(response["Retry-After"]), 60)

    def test_invalid_posts_also_count_towards_the_limit(self):
        for _ in range(5):
            self.assertEqual(self.post({}).status_code, 400)

        self.assertEqual(self.post().status_code, 429)

    @override_settings(CONTACT_RATE_LIMIT="2/min")
    def test_custom_rate_limit_blocks_third_post(self):
        self.assertEqual(self.post().status_code, 201)
        self.assertEqual(self.post().status_code, 201)

        response = self.post()

        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.json(), {"detail": "Too many requests", "code": "throttled"})

    @override_settings(CONTACT_RATE_LIMIT="")
    def test_empty_rate_limit_disables_throttling(self):
        for _ in range(10):
            self.assertEqual(self.post().status_code, 201)

    def test_each_client_ip_gets_its_own_limit(self):
        for _ in range(5):
            self.assertEqual(self.post(REMOTE_ADDR="10.0.0.1").status_code, 201)
        self.assertEqual(self.post(REMOTE_ADDR="10.0.0.1").status_code, 429)

        for _ in range(5):
            self.assertEqual(self.post(REMOTE_ADDR="10.0.0.2").status_code, 201)
        self.assertEqual(self.post(REMOTE_ADDR="10.0.0.2").status_code, 429)

    @override_settings(REST_FRAMEWORK={**settings.REST_FRAMEWORK, "NUM_PROXIES": 0})
    def test_changing_x_forwarded_for_does_not_reset_limit_without_proxies(self):
        for i in range(5):
            response = self.post(REMOTE_ADDR="10.0.0.3", HTTP_X_FORWARDED_FOR=f"1.2.3.{i}")
            self.assertEqual(response.status_code, 201)

        response = self.post(REMOTE_ADDR="10.0.0.3", HTTP_X_FORWARDED_FOR="9.9.9.9")

        self.assertEqual(response.status_code, 429)


class HealthNotThrottledTests(SimpleTestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)
        self.client = APIClient()

    def test_twenty_health_requests_all_return_200(self):
        for _ in range(20):
            self.assertEqual(self.client.get("/api/health/").status_code, 200)

    def test_contact_throttle_does_not_block_health(self):
        for _ in range(6):
            self.client.post(URL, VALID, format="json")

        self.assertEqual(self.client.get("/api/health/").status_code, 200)
