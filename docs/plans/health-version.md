# Plan: Health shows the API version

Goal: GET /api/health/ also returns the API version, and the site footer shows it next to the health link.

Out of scope:
- Reading the version from git tags or a build step
- Database or other checks in the health endpoint

## Ticket 1: Version in the health endpoint
Level: simple
Area: backend
Depends on: nothing
Context: The contract is docs/contracts/health.md (v2).
Files:
- read: docs/contracts/health.md
- change: api/config/settings.py, api/health/views.py
Steps:
1. api/config/settings.py: add `API_VERSION = "0.1.0"` below INSTALLED_APPS.
2. api/health/views.py: import `settings` from django.conf and return {"status": "ok", "version": settings.API_VERSION}.
Done when:
- GET /api/health/ returns 200 with {"status": "ok", "version": "0.1.0"}
- POST /api/health/ returns 405

## Ticket 2: Version in the footer
Level: simple
Area: frontend
Depends on: 1
Files:
- read: web/components/FinalCta.tsx, web/config.js
- change: web/components/FinalCta.tsx
Steps:
1. web/components/FinalCta.tsx: on the client, fetch `${API_BASE_URL}/api/health/` once and keep `version` from the answer.
2. web/components/FinalCta.tsx: show "API v<version>" after the health link; show nothing extra while loading or when the fetch fails.
Done when:
- With the API answering, the footer shows "API v0.1.0" after the health link
- With the API off, the footer shows only the health link, without an error

## Risks and open questions
- The version is typed by hand in settings.py; a build step could set it later.
