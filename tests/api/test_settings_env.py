# tests/api/test_settings_env.py
import importlib
import os
from unittest import mock

from config import settings as settings_module
from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase
from rest_framework.test import APIClient

MANAGED_KEYS = [
    "DEBUG",
    "API_VERSION",
    "SECURE_SSL_REDIRECT",
    "SECURE_HSTS_SECONDS",
    "SECURE_HSTS_INCLUDE_SUBDOMAINS",
    "SECURE_COOKIES",
    "USE_X_FORWARDED_PROTO",
]

PROD_ENV = {
    "DEBUG": "false",
    "SECURE_SSL_REDIRECT": "true",
    "SECURE_HSTS_SECONDS": "31536000",
    "SECURE_COOKIES": "true",
    "USE_X_FORWARDED_PROTO": "true",
}


def reload_settings(env):
    """Reload config.settings with only `env` set for the managed keys, no .env file."""
    clean = {k: v for k, v in os.environ.items() if k not in MANAGED_KEYS}
    clean["SECRET_KEY"] = "qa-test-secret-key"
    clean.update(env)
    with mock.patch.dict(os.environ, clean, clear=True):
        with mock.patch("dotenv.load_dotenv", lambda *a, **k: False):
            return importlib.reload(settings_module)


class SettingsEnvTestCase(SimpleTestCase):
    def tearDown(self):
        reload_settings({})
        super().tearDown()


class ApiVersionSettingTests(SettingsEnvTestCase):
    def test_api_version_is_read_from_env(self):
        self.assertEqual(reload_settings({"API_VERSION": "1.2.3"}).API_VERSION, "1.2.3")

    def test_api_version_defaults_when_unset(self):
        self.assertEqual(reload_settings({}).API_VERSION, "0.1.0")

    def test_api_version_defaults_when_empty(self):
        self.assertEqual(reload_settings({"API_VERSION": ""}).API_VERSION, "0.1.0")

    def test_api_version_defaults_when_blank(self):
        self.assertEqual(reload_settings({"API_VERSION": "   "}).API_VERSION, "0.1.0")

    def test_health_endpoint_still_returns_default_version(self):
        response = APIClient().get("/api/health/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok", "version": "0.1.0"})


class SecuritySettingsTests(SettingsEnvTestCase):
    def test_production_env_turns_security_settings_on(self):
        s = reload_settings(PROD_ENV)

        self.assertIs(s.SECURE_SSL_REDIRECT, True)
        self.assertEqual(s.SECURE_HSTS_SECONDS, 31536000)
        self.assertIs(s.SESSION_COOKIE_SECURE, True)
        self.assertIs(s.CSRF_COOKIE_SECURE, True)
        self.assertEqual(s.SECURE_PROXY_SSL_HEADER, ("HTTP_X_FORWARDED_PROTO", "https"))

    def test_hsts_include_subdomains_follows_env_in_production(self):
        s = reload_settings({**PROD_ENV, "SECURE_HSTS_INCLUDE_SUBDOMAINS": "true"})

        self.assertIs(s.SECURE_HSTS_INCLUDE_SUBDOMAINS, True)

    def test_debug_true_forces_security_settings_off(self):
        s = reload_settings({**PROD_ENV, "DEBUG": "true"})

        self.assertIs(s.SECURE_SSL_REDIRECT, False)
        self.assertEqual(s.SECURE_HSTS_SECONDS, 0)
        self.assertIs(s.SESSION_COOKIE_SECURE, False)
        self.assertIs(s.CSRF_COOKIE_SECURE, False)

    def test_defaults_are_off_when_nothing_is_set(self):
        s = reload_settings({})

        self.assertIs(s.SECURE_SSL_REDIRECT, False)
        self.assertEqual(s.SECURE_HSTS_SECONDS, 0)
        self.assertIs(s.SESSION_COOKIE_SECURE, False)
        self.assertIs(s.CSRF_COOKIE_SECURE, False)
        self.assertIsNone(s.SECURE_PROXY_SSL_HEADER)

    def test_empty_values_fall_back_to_off(self):
        s = reload_settings(
            {
                "SECURE_SSL_REDIRECT": "",
                "SECURE_HSTS_SECONDS": "",
                "SECURE_COOKIES": "",
                "USE_X_FORWARDED_PROTO": "",
            }
        )

        self.assertIs(s.SECURE_SSL_REDIRECT, False)
        self.assertEqual(s.SECURE_HSTS_SECONDS, 0)
        self.assertIs(s.SESSION_COOKIE_SECURE, False)
        self.assertIsNone(s.SECURE_PROXY_SSL_HEADER)

    def test_false_values_keep_proxy_header_off(self):
        s = reload_settings({"USE_X_FORWARDED_PROTO": "false"})

        self.assertIsNone(s.SECURE_PROXY_SSL_HEADER)

    def test_non_numeric_hsts_seconds_raises_improperly_configured(self):
        with self.assertRaises(ImproperlyConfigured):
            reload_settings({"DEBUG": "false", "SECURE_HSTS_SECONDS": "abc"})
