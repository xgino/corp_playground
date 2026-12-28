# corp_playground

Shared overview for everyone who works on this repo, people and AI employees.
Read this first. Kept current by the CTO.

## About

A business landing page (Next.js) with a contact form, and a small Django API behind it.
Copy is placeholder Dutch (informal, je/jij) until the owner gives the real business text.
The contact form validates and then discards the message: nothing is stored or mailed.

## Structure

```
api/                 Django + DRF, JSON only, no database (backend)
  manage.py
  config/            settings (all from env), urls
  contact/           POST /api/contact/ (validate only, no storage); tests in contact/tests.py
  health/            GET /api/health/ -> {"status": "ok", "version": ...}
  .env.example       SECRET_KEY, DEBUG, ALLOWED_HOSTS, CORS_ALLOWED_ORIGINS, CONTACT_*_MAX_LENGTH
web/                 Next.js 15 (App Router, TypeScript, Bootstrap), static export (frontend)
  app/               routes: / (landing page), /contact (form)
  components/        Hero, Showcase, Process, FinalCta (+ footer), ScrollReveal, ContactForm
  content/           all page text: landing.ts, contact.ts (Dutch)
  lib/contactApi.ts  client for POST /api/contact/
  .env.example       NEXT_PUBLIC_API_BASE_URL
tests/               QA's tests (only QA writes here)
  api/               API tests, e.g. test_health.py
docs/plans/          approved plans
docs/contracts/      API contracts: contact.md (v1.1), health.md (v2)
```

| Endpoint | Auth | Success | Errors |
|---|---|---|---|
| POST /api/contact/ | none | 201 `{ "detail", "code": "received" }` | 400 `invalid`, 405, 429 `throttled` (once the rate limit is built) |
| GET /api/health/ | none | 200 `{ "status": "ok", "version": "0.1.0" }` | 405 |

## Run it

API (terminal 1):

    cd api
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env        # set DEBUG=true for local use
    python manage.py test
    python manage.py runserver  # http://localhost:8000/api/health/

Web (terminal 2):

    cd web
    cp .env.example .env.local  # NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
    npm install                 # commit the package-lock.json it creates
    npm run dev                 # http://localhost:3000 and /contact
    npm run build               # static site in web/out/

CORS: `CORS_ALLOWED_ORIGINS` in api/.env must include the site origin (http://localhost:3000).

## Open questions

- Contact form: keep discarding messages (current), or store / mail them later.
- Real business name, offer, outcomes, steps and accent colour.
