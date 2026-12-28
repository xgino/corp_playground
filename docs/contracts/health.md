# docs/contracts/health.md
Health check (v2)

```
ENDPOINT  GET /api/health/
AUTH      none (public), not rate limited
200       { "status": "ok", "version": "0.1.0" }
405       any other method (DRF default)
```

No database or other checks: it only proves the API process answers. `version` is
`settings.API_VERSION`, read from the env var `API_VERSION` (api/.env); unset or empty
means `"0.1.0"`. Same response shape as before, so no consumer changes.
