# Plan: Clean up and harden the landing page and API

Goal: corp_playground can be trusted and extended: web/ has tests and lint, all API calls go through one place, legacy files are gone, local env files cannot be committed, the API has production security settings and a rate limit on the contact form, and `cd api && python manage.py test` runs every API test. No new features.

Project goal served: trust and maintainability (owner's code check, 2026-12-28). Guardrail: the landing page and contact form keep working exactly as now for visitors.

Out of scope:
- Storing or mailing contact messages (owner decides separately)
- Real business copy, new pages, deployment
- Moving api/contact/tests.py into tests/ (that is QA's folder; QA can move it later)
- Replacing plain `<a>` links with next/link, Bootstrap link colours, contrast checks

## Ticket 1: Web quality tooling
Level: normal
Area: frontend
Depends on: nothing
Context: web/ has no `test` or `lint` script, so QA cannot test any web ticket. QA's tests live in the repo root `tests/web/`, outside web/, so the runner must find them there and resolve packages from web/node_modules. This ticket adds tooling only, no app code.
Files:
- read: web/package.json, web/tsconfig.json
- change: web/package.json, web/README.md
- create: web/vitest.config.mts, web/vitest.setup.ts, web/eslint.config.mjs
Packages:
- web/package.json: vitest (dev), @vitejs/plugin-react (dev), jsdom (dev), @testing-library/react (dev), @testing-library/dom (dev), @testing-library/jest-dom (dev), eslint@^9 (dev), eslint-config-next@^15 (dev), @eslint/eslintrc@^3 (dev)
Scripts:
- web/package.json: test = vitest run
- web/package.json: lint = next lint
Steps:
1. web/package.json: add the devDependencies listed under Packages and the scripts `"test": "vitest run"` and `"lint": "next lint"`. Change nothing else.
2. web/vitest.config.mts (first line `// web/vitest.config.mts`): `defineConfig` from `vitest/config` with `plugins: [react()]` (@vitejs/plugin-react); `webDir` = this folder and `repoDir` = its parent (via `fileURLToPath(new URL('.', import.meta.url))` and `'..'`); `resolve.alias: { '@': webDir }`; `resolve.dedupe: ['react', 'react-dom', '@testing-library/react', '@testing-library/dom', '@testing-library/jest-dom', 'vitest']` (so files in tests/web resolve packages from web/node_modules); `server.fs.allow: [repoDir]`; `test: { environment: 'jsdom', globals: true, setupFiles: ['./vitest.setup.ts'], dir: repoDir, include: ['tests/web/**/*.test.{ts,tsx}'], passWithNoTests: true }`.
3. web/vitest.setup.ts (first line `// web/vitest.setup.ts`): `import '@testing-library/jest-dom/vitest';` and an `afterEach(() => cleanup())` from @testing-library/react.
4. web/eslint.config.mjs (first line `// web/eslint.config.mjs`): flat config using `FlatCompat` from @eslint/eslintrc with `baseDirectory` = this folder, exporting `[...compat.extends('next/core-web-vitals'), { ignores: ['.next/**', 'out/**', 'node_modules/**', 'vitest.config.mts'] }]`.
5. Existing web files: fix whatever `next lint` reports as an error, without changing behaviour or visible text. If nothing is reported, change nothing.
6. web/README.md: in About, add the lines `Test: npm test (Vitest + Testing Library, tests in the repo's tests/web/)` and `Lint: npm run lint`; in Structure, add `vitest.config.mts`, `vitest.setup.ts`, `eslint.config.mjs` to the tooling line.
Done when:
- A file tests/web/smoke.test.tsx that renders `<Hero />` (imported as `@/components/Hero`) with @testing-library/react and expects the hero heading to be in the document is found by `cd web && npm test` and passes
- `cd web && npm test` with no test files in tests/web exits 0
- `cd web && npm run lint` exits 0 on the current code
- `cd web && npm run build` still succeeds and writes web/out/index.html

## Ticket 2: All web API calls in lib/
Level: normal
Area: frontend
Depends on: 1
Context: web/components/FinalCta.tsx fetches /api/health/ itself and repeats the base URL logic of web/lib/contactApi.ts. After this ticket every API call lives in web/lib/, the footer is its own client component, and FinalCta is a server component again. Contracts: docs/contracts/health.md (v2), docs/contracts/contact.md. Visible text and markup stay the same.
Files:
- read: docs/contracts/health.md, web/content/landing.ts
- create: web/lib/apiBase.ts, web/lib/healthApi.ts, web/components/Footer.tsx
- change: web/lib/contactApi.ts, web/components/FinalCta.tsx, web/app/page.tsx, web/README.md
Packages: none
Steps:
1. web/lib/apiBase.ts: export `apiUrl(path: string): string` that reads `process.env.NEXT_PUBLIC_API_BASE_URL` inside the function (so tests can change it), strips trailing slashes, and returns base + path. Unset or empty base gives the path as is. Keep the comment about .env.local and same origin.
2. web/lib/healthApi.ts: export `fetchHealthVersion(signal?: AbortSignal): Promise<string | null>`: GET `apiUrl('/api/health/')` with header `Accept: application/json`; returns `version` when the response is 200 and `version` is a string; returns null on any other status, a non-string version, invalid JSON or a network error. Never throws, except that an abort may resolve null too.
3. web/lib/contactApi.ts: remove the local `API_BASE_URL` constant and use `apiUrl('/api/contact/')`. Nothing else changes.
4. web/components/Footer.tsx: `'use client'` component, default export `Footer`, with exactly the current `<footer>` markup from FinalCta (text, ` · `, the "API status" link with `href={apiUrl(footer.health.path)}`, and ` · API v{version}` only when known). Load the version in `useEffect` with `fetchHealthVersion(controller.signal)` and abort on unmount.
5. web/components/FinalCta.tsx: remove `'use client'`, the hooks, the fetch and the `<footer>`; it renders only the CTA `<section>`, unchanged.
6. web/app/page.tsx: import `Footer` and render `<Footer />` right after `</main>`, before `<ScrollReveal />`.
7. web/README.md: Structure: `FinalCta` without "(with footer)", add `Footer` (client: health link and API version); `lib/`: `apiBase.ts` (`apiUrl()`, the only place that reads the API base URL), `healthApi.ts` (`fetchHealthVersion()`), `contactApi.ts`; replace "the only place that calls the API" by "all API calls live in lib/".
Done when:
- With NEXT_PUBLIC_API_BASE_URL `http://api.example:8000/`, `apiUrl('/api/health/')` returns `http://api.example:8000/api/health/`; with it unset it returns `/api/health/`
- `fetchHealthVersion()` resolves `'0.1.0'` when fetch answers 200 `{"status": "ok", "version": "0.1.0"}`, and resolves null when fetch answers 500, rejects with a network error, or answers 200 `{"status": "ok", "version": 1}`
- `<Footer />` renders the link "API status" to `<base>/api/health/` and, after the mocked health answer above, the text "API v0.1.0"; when fetch rejects it shows the link and no "API v"
- `<FinalCta />` renders the heading "Klaar om te beginnen?" and no `footer` element, and web/components/FinalCta.tsx does not contain `'use client'`
- `sendContact({name: 'Sanne', message: 'Hallo'})` with NEXT_PUBLIC_API_BASE_URL `http://api.example:8000` calls fetch with `http://api.example:8000/api/contact/`
- `cd web && npm run lint` and `npm run build` still pass

## Ticket 3: Web clean-up
Level: simple
Area: frontend
Depends on: 2
Context: three unused legacy files, a .gitignore that misses some local env files, and a start script that downloads an unpinned `serve` each run.
Files:
- delete: web/contact.html, web/contact.js, web/config.js
- change: web/.gitignore, web/package.json, web/README.md
Packages:
- web/package.json: serve@^14 (dev)
Scripts:
- web/package.json: start = serve out
Steps:
1. Delete web/contact.html, web/contact.js and web/config.js.
2. web/.gitignore: keep every current line and add `.env*.local`, `.env.production` and `.env.development`. Do not ignore `.env.example`.
3. web/package.json: add `serve` (^14) to devDependencies and change the start script to `"start": "serve out"`.
4. web/README.md: remove the section "Legacy files, to delete"; in About, add `Preview the build: npm run build && npm start (serves out/ on http://localhost:3000)`.
Done when:
- web/contact.html, web/contact.js and web/config.js do not exist, and web/README.md has no "Legacy" section
- web/.gitignore contains the lines `.env`, `.env.local`, `.env*.local` and `.env.production`, and no line that matches `.env.example`
- web/package.json has `"start": "serve out"` and `serve` in devDependencies, and no script contains `npx`
- `cd web && npm run build` still succeeds

## Ticket 4: API test command runs tests/api too
Level: simple
Area: backend
Depends on: nothing
Context: `cd api && python manage.py test` only discovers tests inside api/, so QA's tests in tests/api/ (test_health.py) do not run locally. Fix it with a test runner, not by moving test files.
Files:
- read: api/config/settings.py, tests/api/test_health.py
- create: api/config/test_runner.py
- change: api/config/settings.py
Packages: none
Steps:
1. api/config/settings.py: add `EXTRA_TEST_DIRS = [BASE_DIR.parent / "tests" / "api"]` and `TEST_RUNNER = "config.test_runner.RepoTestRunner"`.
2. api/config/test_runner.py (first line `# api/config/test_runner.py`): class `RepoTestRunner(DiscoverRunner)`. Override `build_suite(self, test_labels=None, **kwargs)`: when `test_labels` is empty, use `[str(settings.BASE_DIR)]` plus `str(path)` for every path in `settings.EXTRA_TEST_DIRS` that is a directory, then call `super().build_suite(labels, **kwargs)`; with labels, just call super. Override `load_tests_for_label(self, label, discover_kwargs)`: for a label that is one of the extra dirs, return `unittest.TestLoader().discover(start_dir=label, pattern=discover_kwargs.get("pattern") or "test*.py", top_level_dir=label)` (a fresh loader, so the api/ discovery is not mixed up); otherwise call super. Short docstring saying why.
Done when:
- `RepoTestRunner().build_suite([])` contains `test_health.HealthVersionTests.test_get_returns_status_ok_and_version` and `contact.tests.ContactEndpointTests.test_valid_message_returns_201`
- `RepoTestRunner().build_suite(["contact"])` contains contact tests and no test from tests/api
- With `EXTRA_TEST_DIRS` set to a folder that does not exist, `RepoTestRunner().build_suite([])` raises nothing and still contains the contact tests
- `cd api && python manage.py test` passes

## Ticket 5: API settings from env (security, version)
Level: normal
Area: backend
Depends on: 4
Context: production security settings and API_VERSION come from env. Every security setting defaults to off, so local use and tests over plain http keep working; the owner turns them on in the production api/.env. DEBUG=true forces them off. Contract: docs/contracts/health.md (v2).
Files:
- read: docs/contracts/health.md
- change: api/config/settings.py, api/.env.example
Packages: none
Steps:
1. api/config/settings.py: add helpers `env_bool(name, default=False)` (true for "true", "1", "yes", case-insensitive) and `env_int(name, default)` (raises `ImproperlyConfigured("<name> must be a whole number.")` on a non-integer value), next to `env_list`.
2. api/config/settings.py: replace `API_VERSION = "0.1.0"` by `API_VERSION = os.environ.get("API_VERSION", "").strip() or "0.1.0"`.
3. api/config/settings.py: add a "Production security" block: `SECURE_SSL_REDIRECT = not DEBUG and env_bool("SECURE_SSL_REDIRECT")`; `SECURE_HSTS_SECONDS = 0 if DEBUG else env_int("SECURE_HSTS_SECONDS", 0)`; `SECURE_HSTS_INCLUDE_SUBDOMAINS = not DEBUG and env_bool("SECURE_HSTS_INCLUDE_SUBDOMAINS")`; `SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = not DEBUG and env_bool("SECURE_COOKIES")`; `SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https") if env_bool("USE_X_FORWARDED_PROTO") else None`; `SECURE_CONTENT_TYPE_NOSNIFF = True`.
4. api/.env.example: add, each with a one-line comment above it and the safe local value: `API_VERSION=0.1.0`, `SECURE_SSL_REDIRECT=false`, `SECURE_HSTS_SECONDS=0`, `SECURE_HSTS_INCLUDE_SUBDOMAINS=false`, `SECURE_COOKIES=false`, `USE_X_FORWARDED_PROTO=false`; plus one comment line: `# Production behind nginx with https: SECURE_SSL_REDIRECT=true, SECURE_HSTS_SECONDS=31536000, SECURE_COOKIES=true, USE_X_FORWARDED_PROTO=true`.
Done when:
- Reloading config.settings with env API_VERSION=`1.2.3` gives `API_VERSION == "1.2.3"`; with it unset or empty it gives `"0.1.0"`, and GET /api/health/ still returns 200 `{"status": "ok", "version": "0.1.0"}`
- Reloading with DEBUG=false, SECURE_SSL_REDIRECT=true, SECURE_HSTS_SECONDS=31536000, SECURE_COOKIES=true, USE_X_FORWARDED_PROTO=true gives SECURE_SSL_REDIRECT True, SECURE_HSTS_SECONDS 31536000, SESSION_COOKIE_SECURE and CSRF_COOKIE_SECURE True, SECURE_PROXY_SSL_HEADER `("HTTP_X_FORWARDED_PROTO", "https")`
- The same env with DEBUG=true gives SECURE_SSL_REDIRECT False, SECURE_HSTS_SECONDS 0, SESSION_COOKIE_SECURE False
- With none of these set: SECURE_SSL_REDIRECT False, SECURE_HSTS_SECONDS 0, SECURE_PROXY_SSL_HEADER None
- Reloading with SECURE_HSTS_SECONDS=`abc` raises ImproperlyConfigured
- `cd api && python manage.py test` passes

## Ticket 6: Rate limit on the contact endpoint
Level: normal
Area: backend
Depends on: 5
Context: POST /api/contact/ gets a per-IP rate limit with DRF throttling (no new package), as in docs/contracts/contact.md v1.1: 429 `{"detail": "Too many requests", "code": "throttled"}` with Retry-After. The throttle stores counts in Django's local-memory cache. Existing contact tests post more than 5 times in one run, so they must clear the cache per test.
Files:
- read: docs/contracts/contact.md
- create: api/contact/throttles.py
- change: api/config/settings.py, api/contact/views.py, api/contact/tests.py, api/.env.example
Packages: none
Steps:
1. api/config/settings.py: add `CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache", "LOCATION": "corp-playground"}}`; `CONTACT_RATE_LIMIT = os.environ.get("CONTACT_RATE_LIMIT", "5/min").strip()`; in REST_FRAMEWORK add `"NUM_PROXIES": env_int("NUM_PROXIES", 0)`.
2. api/contact/throttles.py (first line `# api/contact/throttles.py`): `ContactRateThrottle(SimpleRateThrottle)` with `scope = "contact"`; `get_rate()` returns `settings.CONTACT_RATE_LIMIT or None` (read per request, empty = no limit); `get_cache_key(request, view)` returns `self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}`.
3. api/contact/views.py: `throttle_classes = [ContactRateThrottle]` on ContactView; override `handle_exception(self, exc)`: for `exceptions.Throttled` return `Response({"detail": "Too many requests", "code": "throttled"}, status=429, headers={"Retry-After": str(math.ceil(exc.wait))} if exc.wait is not None else {})`, else `super().handle_exception(exc)`. Update the docstring to contract v1.1.
4. api/contact/tests.py: only add `from django.core.cache import cache` and `cache.clear()` as the first line of both `setUp` methods. Change no test.
5. api/.env.example: add `CONTACT_RATE_LIMIT=5/min` (comment: DRF rate per client IP, empty = off) and `NUM_PROXIES=0` (comment: set to 1 behind nginx so X-Forwarded-For is used).
Done when:
- With the default rate, 5 valid POSTs to /api/contact/ from one client return 201 and the 6th returns 429 with body `{"detail": "Too many requests", "code": "throttled"}` and a Retry-After header
- With `override_settings(CONTACT_RATE_LIMIT="2/min")` the 3rd POST returns 429; with `CONTACT_RATE_LIMIT=""` 10 POSTs all return 201
- Two clients with different REMOTE_ADDR each get their own 5 POSTs; with NUM_PROXIES 0 a changing X-Forwarded-For header does not reset the limit
- 20 GETs to /api/health/ all return 200
- All tests in api/contact/tests.py and tests/api/ pass with `cd api && python manage.py test`

## Risks and open questions
- Owner: keep the contact form discarding messages (my proposal), or plan storage or mail separately.
- Vitest is my choice for the web test runner (standard with Vite/Next, fast, no config for TS).
- New dev packages and scripts in tickets 1 and 3, and web/vitest.config.mts (a build-tool config file): approving this plan approves exactly those.
- Ticket 1 adds eslint; if the current code has lint errors, the engineer fixes them in that ticket (no behaviour change).
- The rate limit counts per gunicorn worker (local-memory cache): with 3 workers a client can send up to 15 a minute. Good enough without a database; a shared cache (Redis) is a later choice.
- Security settings default to off: they only work once the owner sets them in the production api/.env.
