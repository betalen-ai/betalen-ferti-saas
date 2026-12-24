# CI/CD Pipeline — betalen-ferti-saas

## 1. Overview

This document describes the complete CI/CD architecture for the **betalen-ferti-saas** platform.

**Stack**

| Layer | Technology |
|---|---|
| CI/CD | GitHub Actions |
| Container Registry | GitHub Container Registry (GHCR) |
| Hosting | Render Web Services (free tier, image-backed) |
| Database | Neon PostgreSQL (`fertiplus_prod`, `fertiplus_dev`) |
| Backend | FastAPI (Python 3.11), SQLAlchemy 2.x, asyncpg, Alembic |
| Frontend | Angular (`shop-pos-angular`), React (`backoffice-react`) |
| Local orchestration | Docker Compose |

**Workflows**

| Workflow | File | Trigger | Purpose |
|---|---|---|---|
| CI | `.github/workflows/ci.yml` | Pull request to `main` | Unit tests, image build (no push), compose validation |
| Publish images | `.github/workflows/docker-publish.yml` | Push to `main`, tags `v*.*.*`, manual | Build + push images to GHCR, trigger Render deploys |
| Playwright — Angular Shop | `.github/workflows/playwright-angular.yml` | Push / PR affecting Angular, gateway, org, inventory | End-to-end tests against docker compose |

**Services deployed**

- `api-gateway` (8000)
- `beta_organization` (8001)
- `beta_billing` (8002)
- `beta_inventory` (8003)
- `beta_reports` (8004)
- `beta_email` (8005)
- `shop-pos-angular` (nginx, `$PORT`)
- `backoffice-react` (not yet deployed)

---

## 2. Repository Structure

```
betalen-ferti-saas/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       ├── docker-publish.yml
│       └── playwright-angular.yml
├── frontends/
│   ├── shop-pos-angular/
│   │   ├── Dockerfile
│   │   ├── nginx.conf.template
│   │   ├── angular.json
│   │   └── src/environments/
│   │       ├── environment.ts
│   │       └── environment.prod.ts
│   └── backoffice-react/
├── services/
│   ├── api-gateway/
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   └── app/
│   │       ├── main.py
│   │       ├── config.py
│   │       └── db.py
│   ├── beta_organization/
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   ├── alembic.ini
│   │   ├── alembic/
│   │   │   ├── env.py
│   │   │   └── versions/
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── config.py
│   │   │   ├── db.py
│   │   │   ├── models/
│   │   │   └── routes/
│   │   └── scripts/
│   │       └── seed_brands.py
│   ├── beta_billing/
│   ├── beta_inventory/
│   ├── beta_reports/
│   └── beta_email/
├── postgres/
│   └── init/
│       └── 01-init.sql
├── docker-compose.yml
└── .env.example
```

---

## 3. Workflow 1 — CI

**File**: `.github/workflows/ci.yml`

**Trigger**: Pull requests targeting `main`

**Concurrency**: group `ci-${{ github.ref }}`, cancel in progress

**Permissions**: `contents: read`

**Jobs**

1. **`test`** — matrix over `api-gateway`, `beta_organization`, `beta_billing`, `beta_inventory`, `beta_reports`
   - Python 3.11, pip cache
   - `pip install -r requirements.txt`
   - `pytest tests/ -v --cov=app --cov-report=term-missing`
   - `DATABASE_URL=postgresql+asyncpg://test:test@localhost:5432/betalen_test`

2. **`docker-build`** — matrix over 6 services, `needs: test`
   - `docker/setup-buildx-action@v3`
   - `docker/build-push-action@v6` with `push: false`
   - Cache: `type=gha,scope=${{ matrix.name }}`

3. **`compose-validate`**
   - `cp .env.example .env`
   - `docker compose -f docker-compose.yml config -q`
   - `docker compose -f docker-compose.test.yml config -q`

---

## 4. Workflow 2 — Publish images + Deploy

**File**: `.github/workflows/docker-publish.yml`

**Trigger**: push to `main`, tag push `v*.*.*`, `workflow_dispatch`

**Permissions**: `contents: read`, `packages: write`

**Env**: `REGISTRY: ghcr.io`

**Jobs**

1. **`publish`** — matrix over 6 images (`api-gateway`, `beta_organization`, `beta_billing`, `beta_inventory`, `beta_reports`, `shop-pos-angular`)
   - Login to GHCR with `GITHUB_TOKEN`
   - `docker/metadata-action@v5`
     - tags: `latest` (default branch), `sha`, semver `{{version}}`
   - `docker/build-push-action@v6` with `push: true`, GHA cache

2. **`deploy`** — `needs: [publish]`, `if: github.ref == 'refs/heads/main'`
   - Loop through 6 Render Deploy Hook URLs
   - `curl -fsS -X POST "$hook"`

Database migrations are **not** run in this workflow — they run at container startup inside Render (see §6).

---

## 5. Workflow 3 — Playwright E2E (Angular)

**File**: `.github/workflows/playwright-angular.yml`

**Trigger**: push and PR targeting `main`, `dev` on paths:
- `docker-compose.yml`
- `frontends/shop-pos-angular/**`
- `services/api-gateway/**`
- `services/beta_organization/**`
- `services/beta_inventory/**`
- the workflow file itself

**Jobs**: single `e2e` (timeout 60 min)

**Steps**
1. Checkout
2. Write `.env` (`POSTGRES_*`, `DATABASE_URL`, `REDIS_URL`, `JWT_SECRET`)
3. `docker compose up -d --build postgres redis api-gateway beta_organization beta_inventory shop-pos-angular`
4. Wait for Angular on `:4200` and gateway on `:8000/health` (polling loop, 45 iterations × 2s)
5. Seed E2E data
   - `docker compose exec -T beta_organization alembic upgrade head || true`
   - `docker compose exec -T beta_organization python -m app.scripts.seed_e2e || true`
6. Node 20, `npm ci` in `frontends/shop-pos-angular`
7. Cache Playwright browsers
8. Install Chromium (if not cached)
9. Write `.env.e2e`
10. `npx playwright test`
11. Upload artifacts: report, traces, screenshots
12. Dump docker compose logs on failure
13. `docker compose down -v`

---

## 6. Database Strategy (Neon + Alembic + seed)

### 6.1 Databases

| Environment | Neon branch |
|---|---|
| Prod | `fertiplus_prod` |
| Dev / QA | `fertiplus_dev` |

### 6.2 Connection URL

`DATABASE_URL=postgresql+asyncpg://neondb_owner:<pw>@<host>/fertiplus_prod?sslmode=require`

### 6.3 asyncpg SSL fix

SQLAlchemy's asyncpg dialect rejects `sslmode` as a keyword argument. Both `app/db.py` and `alembic/env.py` translate it:

- Strip `sslmode=` from the URL query string
- Pass `connect_args={"ssl": True}` to `create_async_engine`

### 6.4 Migration setup (`beta_organization`)

**`alembic/env.py`**:
- `TARGET_SCHEMAS = ["ferti", "org"]`
- `VERSION_SCHEMA = "public"`
- `VERSION_TABLE = "alembic_version_beta_organization"`
- `do_run_migrations` executes before any revision:
  - `CREATE SCHEMA IF NOT EXISTS ferti`
  - `CREATE SCHEMA IF NOT EXISTS org`
  - `CREATE EXTENSION IF NOT EXISTS "uuid-ossp"`
- `run_async_migrations` calls `await connection.commit()` after `run_sync(do_run_migrations)` — **required**; SQLAlchemy 2.x async rolls back on connection close otherwise

**Dockerfile CMD**:

```dockerfile
CMD ["sh", "-c", "alembic upgrade head && python -m scripts.seed_brands && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8001}"]
```

### 6.5 Seed scripts

- `scripts/seed_brands.py` — uses `SessionLocal` from `app.db`, `pg_insert(...).on_conflict_do_nothing(index_elements=[Brand.name])`
- Idempotent; safe on repeated restarts
- Note: the `999999999999_brands_shared_global` migration also bulk-inserts brands; the separate script is a safety net

---

## 7. Render Deployment

### 7.1 Service model

Image-backed Web Services:

| Field | Value |
|---|---|
| Source | Existing Image |
| Image URL | `ghcr.io/betalen-ai/betalen-ferti-saas/<service>` |
| Credential | `ghcr-cred` (GitHub PAT, `read:packages`) |
| Region | Oregon (US West) |
| Plan | Free |
| Health Check Path | `/health` (Python) / `/` (Angular) |

### 7.2 Required environment variables

**Per Python backend**:

```
DATABASE_URL=postgresql+asyncpg://neondb_owner:<pw>@<host>/fertiplus_prod?sslmode=require
JWT_SECRET=<random 32+ char>
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=120
PORT=8001   # 8002 / 8003 / 8004 per service
```

**`api-gateway`** additionally:

```
CORS_ORIGINS=["https://shop-pos-angular.onrender.com"]
ORG_SERVICE_URL=http://beta_organization:8001
BILLING_SERVICE_URL=http://beta_billing:8002
INVENTORY_SERVICE_URL=http://beta_inventory:8003
REPORTS_SERVICE_URL=http://beta_reports:8004
```

**`shop-pos-angular`**: no env vars; nginx template reads `$PORT` injected by Render

### 7.3 Deploy Hooks

Generated in Render → Settings → Deploy Hook. Stored as GitHub Secrets:

- `RENDER_DEPLOY_HOOK_API_GATEWAY`
- `RENDER_DEPLOY_HOOK_BETA_ORGANIZATION`
- `RENDER_DEPLOY_HOOK_BETA_BILLING`
- `RENDER_DEPLOY_HOOK_BETA_INVENTORY`
- `RENDER_DEPLOY_HOOK_BETA_REPORTS`
- `RENDER_DEPLOY_HOOK_SHOP_POS_ANGULAR`

**Image-backed services do not auto-deploy** when `:latest` updates. The Deploy Hook is the only trigger.

---

## 8. End-to-End Flow

### 8.1 Pull request

```
Developer pushes branch
        │
        ▼
Open PR to main
        │
        ├──► CI workflow
        │     ├─ test (5 services)
        │     ├─ docker-build (6 images, no push)
        │     └─ compose-validate
        │
        └──► Playwright (if paths match)
              ├─ docker compose up
              ├─ alembic upgrade head
              ├─ seed E2E
              └─ Playwright run
```

Merge is blocked until all checks pass.

### 8.2 Merge to main

```
PR merged to main
        │
        ▼
Publish images workflow
        │
        ├──► publish (6 images)
        │     └─ build + push to ghcr.io
        │        tags: latest, sha, semver
        │
        └──► deploy
              └─ curl 6 Render Deploy Hooks
                    │
                    ▼
              Render pulls :latest
                    │
                    ▼
              Container starts
                    ├─ alembic upgrade head
                    │    ├─ CREATE SCHEMA IF NOT EXISTS
                    │    ├─ CREATE EXTENSION uuid-ossp
                    │    ├─ run revisions
                    │    └─ commit transaction
                    ├─ python -m scripts.seed_brands
                    └─ uvicorn app.main:app
```

### 8.3 Rollback

Render Dashboard → service → Deploys → select previous deploy → Rollback. Previous images remain in GHCR; no rebuild needed.

---

## 9. Required GitHub Secrets

| Secret | Used by |
|---|---|
| `RENDER_DEPLOY_HOOK_API_GATEWAY` | docker-publish.yml |
| `RENDER_DEPLOY_HOOK_BETA_ORGANIZATION` | docker-publish.yml |
| `RENDER_DEPLOY_HOOK_BETA_BILLING` | docker-publish.yml |
| `RENDER_DEPLOY_HOOK_BETA_INVENTORY` | docker-publish.yml |
| `RENDER_DEPLOY_HOOK_BETA_REPORTS` | docker-publish.yml |
| `RENDER_DEPLOY_HOOK_SHOP_POS_ANGULAR` | docker-publish.yml |
| `E2E_OWNER_EMAIL` | playwright-angular.yml |
| `E2E_OWNER_PASSWORD` | playwright-angular.yml |
| `E2E_TENANT_SLUG` | playwright-angular.yml |

---

## 10. Known Caveats & Gotchas

| Topic | Note |
|---|---|
| Async transaction commit | `await connection.commit()` after `run_sync(do_run_migrations)` in `alembic/env.py` is **required**; without it SQLAlchemy 2.x async rolls back on connection close and no tables persist |
| `sslmode` with asyncpg | asyncpg rejects the `sslmode` kwarg. Strip it from URL and pass `connect_args={"ssl": True}` |
| `uuid_generate_v4()` | Neon doesn't have `uuid-ossp` by default. `env.py` runs `CREATE EXTENSION IF NOT EXISTS "uuid-ossp"` before migrations |
| Schema auto-creation | `env.py` runs `CREATE SCHEMA IF NOT EXISTS` for `ferti`, `org` before migrations |
| Render free tier | Services spin down after 15 min inactivity; cold start ~50s; first request may time out |
| PORT mismatch | Render defaults to `PORT=10000`. If gateway calls `:8001`, the backend must have `PORT=8001` env var set |
| Image-backed services | Do not auto-deploy on `:latest` update. Deploy Hook or manual deploy required |
| CORS with 502 | FastAPI may not attach CORS headers to error responses from downstream failure. Browser reports a CORS block, but the real cause is 502 |
| Alembic version table | `beta_organization` uses `alembic_version_beta_organization` in `public`. Renaming forces replay from base |
| `extra="ignore"` | pydantic-settings configs use `extra="ignore"` so Render's injected env vars (`PORT`, `RENDER_*`) don't raise validation errors |

---

## 11. Local Development

### 11.1 Full stack

```bash
cp .env.example .env
docker compose up -d --build
```

Endpoints:
- `http://localhost:8000` — API gateway
- `http://localhost:8001` — beta_organization
- `http://localhost:8002` — beta_billing
- `http://localhost:8003` — beta_inventory
- `http://localhost:8004` — beta_reports
- `http://localhost:4200` — shop-pos-angular
- `http://localhost:8025` — Mailpit UI
- `localhost:5432` — Postgres (`betalen` / `betalen_db`)
- `localhost:6379` — Redis

### 11.2 Migrations

```bash
docker compose run --rm beta_organization sh -c "alembic upgrade head"
```

### 11.3 Seeds

```bash
docker compose run --rm beta_organization python -m scripts.seed_brands
```

### 11.4 Access Postgres

```bash
docker compose exec postgres psql -U betalen -d betalen_db
```

### 11.5 Reset local DB

```bash
docker compose exec postgres psql -U betalen -d betalen_db -c "DROP SCHEMA IF EXISTS org CASCADE; DROP SCHEMA IF EXISTS ferti CASCADE; DROP SCHEMA IF EXISTS email CASCADE; DROP SCHEMA IF EXISTS reports CASCADE; DROP TABLE IF EXISTS public.alembic_version CASCADE;"
docker compose exec postgres psql -U betalen -d betalen_db -c "CREATE SCHEMA IF NOT EXISTS org; CREATE SCHEMA IF NOT EXISTS ferti; CREATE SCHEMA IF NOT EXISTS email; CREATE SCHEMA IF NOT EXISTS reports;"
docker compose run --rm beta_organization sh -c "alembic upgrade head && python -m scripts.seed_brands"
```

---

## 12. Adding a New Service

1. Add to CI matrix in `.github/workflows/ci.yml` (`test.jobs.strategy.matrix.service`)
2. Add to publish matrix in `.github/workflows/docker-publish.yml` (`publish.jobs.strategy.matrix.include`)
3. Create Render Web Service (image-backed):
   - Image URL: `ghcr.io/betalen-ai/betalen-ferti-saas/<service>`
   - Credential: `ghcr-cred`
   - `PORT=<expected port>`
   - `DATABASE_URL`, `JWT_*`
4. Save Deploy Hook as GitHub Secret `RENDER_DEPLOY_HOOK_<SERVICE>`
5. Add hook to deploy loop in `docker-publish.yml`
6. Add service to `docker-compose.yml`
7. If service has migrations:
   - Add `alembic/` + `alembic.ini`
   - `env.py`: `await connection.commit()`, `CREATE SCHEMA IF NOT EXISTS`, `CREATE EXTENSION IF NOT EXISTS "uuid-ossp"`, SSL handling
   - Dockerfile `CMD`: `alembic upgrade head && ... && uvicorn ...`
   - `TARGET_SCHEMAS` only that service's schemas
   - Unique `VERSION_TABLE` if multiple services share `public`

---

## 13. Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        GitHub Actions                           │
│                                                                 │
│  ┌──────────┐   ┌──────────────┐   ┌─────────────────────┐      │
│  │   CI     │   │ Publish imgs │   │ Playwright E2E      │      │
│  │ (PR)     │   │ (push main)  │   │ (PR + push)         │      │
│  └────┬─────┘   └──────┬───────┘   └──────────┬──────────┘      │
│       │                │                      │                 │
│  test + build    build + push          docker compose up        │
│  compose check   to GHCR + hooks       + Playwright run         │
└───────────────────────┬─────────────────────────────────────────┘
                        │
                        ▼
             ┌──────────────────┐
             │  GHCR (private)  │
             │  ghcr.io/betalen-│
             │  ai/betalen-ferti│
             │  -saas/<service> │
             └────────┬─────────┘
                      │ pull :latest
                      ▼
             ┌──────────────────┐
             │     Render       │
             │  ┌────────────┐  │
             │  │ gateway    │  │
             │  │ org        │  │
             │  │ billing    │  │
             │  │ inventory  │  │
             │  │ reports    │  │
             │  │ angular    │  │
             │  └────────────┘  │
             └────────┬─────────┘
                      │
                      ▼
             ┌──────────────────┐
             │      Neon        │
             │  fertiplus_prod  │
             └──────────────────┘
```

---

## 14. Error-Mapping Reference

| Symptom | Likely cause | Fix |
|---|---|---|
| Gateway `502 Service X unavailable` | `PORT` mismatch or service down | Set `PORT=8001` (etc.) on service, redeploy |
| Browser reports CORS block | Usually 502 or missing `CORS_ORIGINS` | Fix 502 first; verify `CORS_ORIGINS` JSON array on gateway |
| Alembic exits with no tables | Missing `await connection.commit()` | Add commit in `env.py` |
| `TypeError: connect() got an unexpected keyword argument 'sslmode'` | URL has `sslmode=require` | Strip in `env.py` and `db.py`, pass `ssl=True` |
| `uuid_generate_v4() does not exist` | Missing extension | `CREATE EXTENSION IF NOT EXISTS "uuid-ossp"` in `env.py` |
| Migration "Running upgrade" but no tables | Transaction rollback (asyncpg) | Add `await connection.commit()` |
| Login 500 `column tenants.subdomain does not exist` | Model vs DB schema mismatch | Update `Tenant` model, update `auth.py` query |
| Migration fails `relation X already exists` | Duplicate migration or stale DB | Make migration idempotent or reset DB |
| Render container fails to start | Migration failure | Check Render logs; fix migration; redeploy |
| `ModuleNotFoundError: No module named 'app'` when running `python /app/app/file.py` | `sys.path` doesn't include `/app` | Use `python -m app.file` from `/app` |
| `Could not determine revision id from filename` | Migration file missing `revision`/`down_revision` vars | Restore header at module level |
| `"hook" variable is not set` from `docker compose` | Workflow YAML (with `${{ secrets... }}`) pasted into `docker-compose.yml` | Keep workflow content only in `.github/workflows/` |

---

*End of document.*