# tests/api/test_repo_test_runner.py
import tempfile
import unittest
from pathlib import Path

from config.test_runner import RepoTestRunner
from django.conf import settings
from django.test import SimpleTestCase, override_settings

HEALTH_TEST = "test_health.HealthVersionTests.test_get_returns_status_ok_and_version"
CONTACT_TEST = "contact.tests.ContactEndpointTests.test_valid_message_returns_201"


def flatten_ids(suite):
    ids = []
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            ids.extend(flatten_ids(item))
        else:
            ids.append(item.id())
    return ids


def build_ids(labels):
    return flatten_ids(RepoTestRunner().build_suite(labels))


class RepoTestRunnerSuiteTests(SimpleTestCase):
    def test_default_suite_contains_tests_api_health_test(self):
        self.assertIn(HEALTH_TEST, build_ids([]))

    def test_default_suite_contains_contact_test(self):
        self.assertIn(CONTACT_TEST, build_ids([]))

    def test_default_suite_with_none_labels_also_contains_both(self):
        ids = build_ids(None)

        self.assertIn(HEALTH_TEST, ids)
        self.assertIn(CONTACT_TEST, ids)

    def test_contact_label_contains_contact_tests(self):
        self.assertIn(CONTACT_TEST, build_ids(["contact"]))

    def test_contact_label_contains_no_tests_from_tests_api(self):
        ids = build_ids(["contact"])

        self.assertTrue(ids)
        self.assertNotIn(HEALTH_TEST, ids)
        self.assertTrue(all(i.startswith("contact.") for i in ids))

    def test_missing_extra_dir_does_not_raise_and_keeps_contact_tests(self):
        missing = str(Path(tempfile.gettempdir()) / "qa114_does_not_exist_dir")

        with override_settings(EXTRA_TEST_DIRS=[missing]):
            ids = build_ids([])

        self.assertIn(CONTACT_TEST, ids)
        self.assertNotIn(HEALTH_TEST, ids)

    def test_empty_extra_dirs_keeps_contact_tests(self):
        with override_settings(EXTRA_TEST_DIRS=[]):
            ids = build_ids([])

        self.assertIn(CONTACT_TEST, ids)

    def test_settings_register_the_runner_and_tests_api_folder(self):
        self.assertEqual(settings.TEST_RUNNER, "config.test_runner.RepoTestRunner")
        self.assertIn(
            (settings.BASE_DIR.parent / "tests" / "api").resolve(),
            [Path(str(p)).resolve() for p in settings.EXTRA_TEST_DIRS],
        )
