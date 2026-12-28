# api/contact/views.py
import math

from rest_framework import exceptions, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import ContactSerializer
from .throttles import ContactRateThrottle


class ContactView(APIView):
    """Public endpoint (contract v1.1). Validates name and message; stores, logs and sends nothing.

    Rate limited per client IP: 429 {"detail", "code": "throttled"} with Retry-After.
    """

    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    throttle_classes = [ContactRateThrottle]
    http_method_names = ["post", "options"]

    def handle_exception(self, exc):
        if isinstance(exc, exceptions.Throttled):
            headers = {"Retry-After": str(math.ceil(exc.wait))} if exc.wait is not None else {}
            return Response(
                {"detail": "Too many requests", "code": "throttled"},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
                headers=headers,
            )
        return super().handle_exception(exc)

    def post(self, request):
        serializer = ContactSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"detail": "Invalid input", "code": "invalid", "errors": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(
            {"detail": "Message received", "code": "received"},
            status=status.HTTP_201_CREATED,
        )
