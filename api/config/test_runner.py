# api/config/test_runner.py
import os
import unittest

from django.conf import settings
from django.test.runner import DiscoverRunner


class RepoTestRunner(DiscoverRunner):
    """Runs the api/ tests plus the repo-level test folders in EXTRA_TEST_DIRS.

    DiscoverRunner only finds tests inside api/, so QA's tests in tests/api/
    would never run with `python manage.py test`. Extra folders are discovered
    with their own loader, so their modules do not mix with api/ discovery.
    """

    def _extra_test_dirs(self):
        return [
            str(path)
            for path in getattr(settings, "EXTRA_TEST_DIRS", [])
            if os.path.isdir(str(path))
        ]

    def build_suite(self, test_labels=None, **kwargs):
        if test_labels:
            labels = test_labels
        else:
            labels = [str(settings.BASE_DIR)] + self._extra_test_dirs()
        return super().build_suite(labels, **kwargs)

    def load_tests_for_label(self, label, discover_kwargs):
        if label in self._extra_test_dirs():
            return unittest.TestLoader().discover(
                start_dir=label,
                pattern=discover_kwargs.get("pattern") or "test*.py",
                top_level_dir=label,
            )
        return super().load_tests_for_label(label, discover_kwargs)
