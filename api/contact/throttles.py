# api/contact/throttles.py
from django.conf import settings
from rest_framework.throttling import SimpleRateThrottle


class ContactRateThrottle(SimpleRateThrottle):
    """Per-client-IP limit for the contact form. Rate comes from CONTACT_RATE_LIMIT."""

    scope = "contact"

    def get_rate(self):
        # Read per request so the setting can change; empty means no limit.
        return settings.CONTACT_RATE_LIMIT or None

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}
