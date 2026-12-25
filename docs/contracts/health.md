# docs/contracts/health.md
Health check (v2)

```
ENDPOINT  GET /api/health/
AUTH      none (public)
200       { "status": "ok", "version": "0.1.0" }
405       any other method (DRF default)
```

No database or other checks: it only proves the API process answers. `version` is
`API_VERSION` from api/config/settings.py.
