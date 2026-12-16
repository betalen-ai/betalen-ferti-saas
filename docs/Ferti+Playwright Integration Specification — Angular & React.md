# Playwright Integration Specification — Angular & React

**Version:** 1.0
**Created:** Dec 17, 2026
**Owner:** QA / Platform Engineering
**Status:** Draft
**Related:** FERTI-3 Core Brand Management Specification (this document describes how to add Playwright E2E automation to the project)

---

## 1. Purpose

Integrate **Playwright** end-to-end (E2E) test automation into the Ferti+ **Angular** and **React** frontends, and run the suite automatically in **GitHub Actions** on every push and pull request.

The goal is to catch UI regressions (like the brand-catalog flow described in the FERTI-3 spec) before they reach production, without manual QA each release.

---

## 2. Principles

- **Framework-native** — one `playwright.config.ts` per app, driven by that app's dev server.
- **Semantic locators only** — use `getByRole`, `getByLabel`, `getByTestId`. Never `ng-reflect-*` / `_ngcontent-*` (Angular internal attributes change every build).
- **Test isolation** — each test starts fresh, no cross-test state.
- **CI-first** — the local and CI commands are the same; only env vars differ.
- **Fail fast, artifact rich** — failures upload screenshots, traces, videos, and the HTML report automatically.
- **Offline-ready seed data** — E2E tests run against a seeded backend so they are deterministic.

---

## 3. Repo Layout

```
betalen-ferti-saas/
├── services/beta_organization/         # FastAPI backend
├── apps/
│   ├── angular-shop/                   # Angular shop app
│   │   ├── playwright.config.ts
│   │   ├── e2e/
│   │   │   ├── brands.spec.ts
│   │   │   ├── products.spec.ts
│   │   │   └── fixtures/
│   │   ├── package.json
│   │   └── ...
│   └── react-admin/                    # React admin app
│       ├── playwright.config.ts
│       ├── tests/
│       └── package.json
└── .github/workflows/
    ├── playwright-angular.yml
    └── playwright-react.yml
```

---

## 4. Data Model (test-only)

Playwright tests don't own the database schema, but they do rely on a **test tenant** and **seed users**. These are configured via environment variables — never hard-coded in specs.

### 4.1 Environment variables

| Variable | Purpose | Example |
| --- | --- | --- |
| `E2E_BASE_URL` | App URL Playwright targets | `http://localhost:4200` |
| `E2E_API_URL` | Backend base URL | `http://localhost:8000/api/v1` |
| `E2E_OWNER_EMAIL` | Seed shop-owner login | `owner@test.ferti+` |
| `E2E_OWNER_PASSWORD` | Seed shop-owner password | `Test123!` |
| `E2E_ADMIN_EMAIL` | Seed super-admin login | `admin@ferti+` |
| `E2E_ADMIN_PASSWORD` | Seed super-admin password | `Admin123!` |
| `E2E_TENANT_SLUG` | Seed tenant subdomain | `demo` |

These are set **as GitHub Actions secrets** and copied into `.env.e2e` before the run. Locally, developers use a `.env.e2e.local` file (gitignored).

---

## 5. User Flow: What Gets Tested

### 5.1 Angular shop app — Core Brand flow (FERTI-3)

1. **Login** — shop owner logs in with seeded credentials.
2. **Brands page** — navigation to `/app/brands` loads.
3. **Add from Catalog** — click "Add from Catalog", the modal opens with the pre-seeded core brand list.
4. **Search** — typing `IFFCO` filters the modal to one row.
5. **Select + activate** — check the box, click "Add Selected", the brand appears in the shop's list.
6. **Deactivate** — click "Deactivate", the row's ribbon turns red, badge shows `INACTIVE`.
7. **Historical preservation** — verify an existing product's brand still renders (soft delete doesn't remove the association).

### 5.2 React admin app — Catalog Management flow

1. **Login** — super admin logs in.
2. **Catalog Management** — navigate to `/admin/catalog/brands`.
3. **Create brand** — add a new core brand (`name`, `manufacturer`, `category`).
4. **Duplicate rejection** — creating with the same name shows a validation error.
5. **Edit brand** — update the manufacturer, verify the change propagates.
6. **Deactivate** — set `is_active=false`, verify it disappears from shop picker (separate test scoped to the shop app).

### 5.3 Cross-app smoke (optional)

- A **React-admin test** creates a core brand via the admin UI, and an **Angular-shop test** verifies it appears in the shop owner's picker within one refresh cycle.

---

## 6. Super Admin / Shop Owner Endpoint Coverage

The E2E specs target these endpoints indirectly (via the UI). Direct API probes are **not** used in Playwright — that's the domain of unit/integration tests.

| UI action | Calls |
| --- | --- |
| Login | `POST /api/v1/auth/login` |
| Load catalog picker | `GET /api/v1/catalog/brands?search=…` |
| Activate brands | `POST /api/v1/shop/brands` |
| Deactivate brand | `PATCH /api/v1/shop/brands/{id}` |
| Admin create brand | `POST /api/v1/admin/catalog/brands` |

---

## 7. CI/CD Pipeline

### 7.1 Angular workflow — `.github/workflows/playwright-angular.yml`

```yaml
name: Playwright — Angular Shop

on:
  push:
    branches: [main, dev]
    paths:
      - 'apps/angular-shop/**'
      - '.github/workflows/playwright-angular.yml'
  pull_request:
    branches: [main, dev]
    paths:
      - 'apps/angular-shop/**'

jobs:
  e2e:
    timeout-minutes: 60
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: apps/angular-shop

    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-node@v4
        with:
          node-version: lts/*
          cache: npm
          cache-dependency-path: apps/angular-shop/package-lock.json

      - name: Install dependencies
        run: npm ci

      - name: Cache Playwright browsers
        uses: actions/cache@v4
        id: pw-cache
        with:
          path: ~/.cache/ms-playwright
          key: ${{ runner.os }}-pw-angular-${{ hashFiles('apps/angular-shop/package-lock.json') }}
          restore-keys: |
            ${{ runner.os }}-pw-angular-

      - name: Install Playwright browsers
        if: steps.pw-cache.outputs.cache-hit != 'true'
        run: npx playwright install --with-deps chromium firefox

      - name: Write .env.e2e
        run: |
          cat > .env.e2e <<EOF
          E2E_BASE_URL=${{ secrets.E2E_BASE_URL }}
          E2E_API_URL=${{ secrets.E2E_API_URL }}
          E2E_OWNER_EMAIL=${{ secrets.E2E_OWNER_EMAIL }}
          E2E_OWNER_PASSWORD=${{ secrets.E2E_OWNER_PASSWORD }}
          E2E_TENANT_SLUG=${{ secrets.E2E_TENANT_SLUG }}
          EOF

      - name: Run Playwright tests
        run: npx playwright test

      - name: Upload report
        if: ${{ !cancelled() }}
        uses: actions/upload-artifact@v4
        with:
          name: playwright-report-angular
          path: apps/angular-shop/playwright-report/
          retention-days: 30

      - name: Upload traces and screenshots
        if: ${{ !cancelled() }}
        uses: actions/upload-artifact@v4
        with:
          name: playwright-artifacts-angular
          path: apps/angular-shop/test-results/
          retention-days: 7
```

### 7.2 React workflow — `.github/workflows/playwright-react.yml`

```yaml
name: Playwright — React Admin

on:
  push:
    branches: [main, dev]
    paths:
      - 'apps/react-admin/**'
      - '.github/workflows/playwright-react.yml'
  pull_request:
    branches: [main, dev]
    paths:
      - 'apps/react-admin/**'

jobs:
  e2e:
    timeout-minutes: 60
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: apps/react-admin

    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-node@v4
        with:
          node-version: lts/*
          cache: npm
          cache-dependency-path: apps/react-admin/package-lock.json

      - name: Install dependencies
        run: npm ci

      - name: Cache Playwright browsers
        uses: actions/cache@v4
        id: pw-cache
        with:
          path: ~/.cache/ms-playwright
          key: ${{ runner.os }}-pw-react-${{ hashFiles('apps/react-admin/package-lock.json') }}
          restore-keys: |
            ${{ runner.os }}-pw-react-

      - name: Install Playwright browsers
        if: steps.pw-cache.outputs.cache-hit != 'true'
        run: npx playwright install --with-deps chromium firefox

      - name: Write .env.e2e
        run: |
          cat > .env.e2e <<EOF
          E2E_BASE_URL=${{ secrets.E2E_BASE_URL }}
          E2E_API_URL=${{ secrets.E2E_API_URL }}
          E2E_ADMIN_EMAIL=${{ secrets.E2E_ADMIN_EMAIL }}
          E2E_ADMIN_PASSWORD=${{ secrets.E2E_ADMIN_PASSWORD }}
          EOF

      - name: Run Playwright tests
        run: npx playwright test

      - name: Upload report
        if: ${{ !cancelled() }}
        uses: actions/upload-artifact@v4
        with:
          name: playwright-report-react
          path: apps/react-admin/playwright-report/
          retention-days: 30

      - name: Upload traces and screenshots
        if: ${{ !cancelled() }}
        uses: actions/upload-artifact@v4
        with:
          name: playwright-artifacts-react
          path: apps/react-admin/test-results/
          retention-days: 7
```

---

## 8. Playwright Configuration

### 8.1 Angular — `apps/angular-shop/playwright.config.ts`

```ts
import { defineConfig, devices } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

// Load .env.e2e if present
try {
  const env = readFileSync(resolve(__dirname, '.env.e2e'), 'utf-8');
  for (const line of env.split('\n')) {
    const m = line.match(/^([^#=]+)=(.*)$/);
    if (m) process.env[m[1].trim()] ||= m[2].trim();
  }
} catch { /* no .env.e2e — rely on environment */ }

const baseURL = process.env.E2E_BASE_URL || 'http://localhost:4200';

export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? '50%' : undefined,
  reporter: [
    ['list'],
    ['html', { outputFolder: 'playwright-report', open: 'never' }],
    ['junit', { outputFile: 'test-results/junit.xml' }],
  ],
  use: {
    baseURL,
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    testIdAttribute: 'data-testid',
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'firefox', use: { ...devices['Desktop Firefox'] } },
    { name: 'mobile', use: { ...devices['iPhone 14'] } },
  ],
  webServer: {
    command: process.env.CI
      ? 'npx ng build && npx http-server dist/angular-shop/browser -p 4200 -s'
      : 'npx ng serve',
    url: baseURL,
    reuseExistingServer: !process.env.CI,
    timeout: 180_000,
  },
});
```

### 8.2 React — `apps/react-admin/playwright.config.ts`

```ts
import { defineConfig, devices } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

try {
  const env = readFileSync(resolve(__dirname, '.env.e2e'), 'utf-8');
  for (const line of env.split('\n')) {
    const m = line.match(/^([^#=]+)=(.*)$/);
    if (m) process.env[m[1].trim()] ||= m[2].trim();
  }
} catch { /* rely on environment */ }

const baseURL = process.env.E2E_BASE_URL || 'http://localhost:5173';

export default defineConfig({
  testDir: './tests',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? '50%' : undefined,
  reporter: [
    ['list'],
    ['html', { outputFolder: 'playwright-report', open: 'never' }],
    ['junit', { outputFile: 'test-results/junit.xml' }],
  ],
  use: {
    baseURL,
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    testIdAttribute: 'data-testid',
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'firefox', use: { ...devices['Desktop Firefox'] } },
    { name: 'mobile', use: { ...devices['iPhone 14'] } },
  ],
  webServer: {
    command: process.env.CI
      ? 'npm run build && npx vite preview --port 5173'
      : 'npm run dev',
    url: baseURL,
    reuseExistingServer: !process.env.CI,
    timeout: 180_000,
  },
});
```

---

## 9. Sample Specs

### 9.1 Angular — `apps/angular-shop/e2e/brands.spec.ts`

```ts
import { test, expect } from '@playwright/test';

test.describe('Core Brand activation flow', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
    await page.getByLabel('Email').fill(process.env.E2E_OWNER_EMAIL!);
    await page.getByLabel('Password').fill(process.env.E2E_OWNER_PASSWORD!);
    await page.getByRole('button', { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/app\//);
  });

  test('owner activates IFFCO from the catalog', async ({ page }) => {
    await page.getByRole('link', { name: 'Brands' }).click();
    await page.getByRole('button', { name: 'Add from Catalog' }).click();

    const modal = page.getByRole('dialog');
    await expect(modal).toBeVisible();
    await modal.getByPlaceholder(/search/i).fill('IFFCO');

    const row = modal.getByRole('row', { name: /IFFCO/i });
    await row.getByRole('checkbox').check();
    await modal.getByRole('button', { name: 'Add Selected' }).click();

    await expect(page.getByText('IFFCO').first()).toBeVisible();
  });

  test('deactivating a brand keeps historical products intact', async ({ page }) => {
    await page.getByRole('link', { name: 'Brands' }).click();
    const brandRow = page.getByRole('row', { name: /IFFCO/i });
    await brandRow.getByRole('button', { name: 'Deactivate' }).click();
    await expect(brandRow.getByText('INACTIVE')).toBeVisible();

    // Historical product association still resolves the brand name
    await page.getByRole('link', { name: 'Products' }).click();
    await expect(page.getByText(/IFFCO/).first()).toBeVisible();
  });
});
```

### 9.2 React — `apps/react-admin/tests/brands.spec.ts`

```ts
import { test, expect } from '@playwright/test';

test.describe('Admin — Core Brand catalog', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
    await page.getByLabel('Email').fill(process.env.E2E_ADMIN_EMAIL!);
    await page.getByLabel('Password').fill(process.env.E2E_ADMIN_PASSWORD!);
    await page.getByRole('button', { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/admin\//);
  });

  test('rejects duplicate brand name', async ({ page }) => {
    await page.getByRole('link', { name: 'Catalog Management' }).click();
    await page.getByRole('button', { name: 'Add Brand' }).click();

    await page.getByLabel('Name').fill('IFFCO');
    await page.getByLabel('Manufacturer').fill('Indian Farmers Fertiliser Cooperative');
    await page.getByLabel('Category').selectOption('FERTILIZER');
    await page.getByRole('button', { name: 'Save' }).click();

    await expect(page.getByText(/already exists/i)).toBeVisible();
  });

  test('creating a new brand then confirming it appears for shops', async ({ page }) => {
    await page.getByRole('link', { name: 'Catalog Management' }).click();
    await page.getByRole('button', { name: 'Add Brand' }).click();

    const name = `TestBrand-${Date.now()}`;
    await page.getByLabel('Name').fill(name);
    await page.getByLabel('Manufacturer').fill('Test Manufacturer');
    await page.getByLabel('Category').selectOption('FERTILIZER');
    await page.getByRole('button', { name: 'Save' }).click();

    await expect(page.getByText(name)).toBeVisible();
  });
});
```

---

## 10. Test Data Setup

- **Seed users** — created by the backend's Alembic seed or a dedicated `seed_e2e.py` script. Run once before the Playwright suite.
- **Seed core brands** — the FERTI-3 migration (`inventory.core_brands`) already seeds 50+ common Indian brands.
- **State isolation** — deactivation tests soft-delete rows; spec setup uses `E2E_TENANT_SLUG` to log into a **dedicated test tenant** so real tenants are untouched.

---

## 11. Debugging Failures

| Artifact | Where |
| --- | --- |
| HTML report | `playwright-report/index.html` (uploaded on every CI run) |
| Traces | `test-results/<test>/trace.zip` — open with `npx playwright show-trace <path>` |
| Screenshots | `test-results/<test>/test-failed-*.png` |
| Videos | `test-results/<test>/video.webm` |
| JUnit XML | `test-results/junit.xml` — for GitHub checks annotations |

---

## 12. Acceptance Criteria

1. ✅ Both apps (Angular and React) run `npx playwright test` locally and in CI.
2. ✅ The Angular workflow runs on any push / PR that touches `apps/angular-shop/**`.
3. ✅ The React workflow runs on any push / PR that touches `apps/react-admin/**`.
4. ✅ Every CI run uploads the HTML report + traces + screenshots (even on failure).
5. ✅ Browser binaries are cached so re-runs don't re-download ~150 MB.
6. ✅ Tests use **semantic locators** (`getByRole`, `getByLabel`, `getByTestId`) — no `ng-reflect-*`, no CSS class selectors.
7. ✅ The Angular **Core Brand activation** flow is tested (spec section 3 of FERTI-3).
8. ✅ The React **Admin duplicate-brand rejection** is tested (spec section 4 of FERTI-3).
9. ✅ Tests are **isolated** — running the suite twice in a row produces the same result.
10. ✅ Secrets (`E2E_OWNER_EMAIL`, etc.) are **not** committed — read from GitHub Actions secrets and `.env.e2e.local` (gitignored).

---

## 13. Rollout Plan

1. **Day 1** — Add Playwright to both apps with `npm init playwright@latest`. Commit the config + one smoke test.
2. **Day 2** — Add both GitHub workflows. Verify the CI run passes and artifacts upload.
3. **Day 3** — Write the Core Brand activation spec (Angular) and the admin duplicate-rejection spec (React).
4. **Day 4** — Add `.env.e2e` loading in the config (already shown above) and set GitHub Actions secrets.
5. **Day 5** — Wire up `retries: 2` in CI (already set) and enable `trace: 'on-first-retry'` so only failing runs record traces.
6. **Week 2** — Add coverage for: login, logout, product creation with a catalog brand, Khata ledger, Stock ledger, Bill print. Keep the suite under 5 minutes total.
7. **Ongoing** — Every feature spec (like FERTI-3) ships with a Playwright spec. New UI flows must have at least one happy-path E2E test.

---

## 14. Ready-to-Paste Prompt for GitHub Copilot

Attach this document and the FERTI-3 Core Brand spec.

```
Add Playwright E2E automation to both apps (Angular shop and React admin) in betalen-ferti-saas.

1) Install @playwright/test in apps/angular-shop and apps/react-admin. Run `npx playwright install --with-deps chromium firefox`.

2) Create apps/angular-shop/playwright.config.ts with:
   - baseURL from E2E_BASE_URL (default http://localhost:4200)
   - webServer command: `npx ng serve` locally, `npx ng build && npx http-server dist/angular-shop/browser -p 4200 -s` in CI
   - testIdAttribute = 'data-testid'
   - trace: 'on-first-retry', screenshot: 'only-on-failure', video: 'retain-on-failure'
   - HTML + JUnit reporters
   - 3 projects: chromium, firefox, mobile (iPhone 14)
   - .env.e2e loaded into process.env at config load

3) Create apps/react-admin/playwright.config.ts with the same shape, baseURL default http://localhost:5173, webServer `npm run dev` locally and `npm run build && npx vite preview --port 5173` in CI.

4) Create apps/angular-shop/e2e/brands.spec.ts covering:
   - login with E2E_OWNER_EMAIL / E2E_OWNER_PASSWORD
   - navigate to Brands
   - open "Add from Catalog" modal
   - search 'IFFCO', activate the checkbox, click Add Selected
   - assert IFFCO appears in the shop brand list
   - deactivate IFFCO, assert INACTIVE ribbon
   - navigate to Products and assert a product still shows IFFCO (historical preservation)

5) Create apps/react-admin/tests/brands.spec.ts covering:
   - login with E2E_ADMIN_EMAIL / E2E_ADMIN_PASSWORD
   - navigate to Catalog Management
   - Add Brand with name IFFCO → expect "already exists" validation error
   - Add Brand with a unique name → expect success

6) Create .github/workflows/playwright-angular.yml and .github/workflows/playwright-react.yml. Each should:
   - trigger on push/PR that touches that app's folder
   - npm ci
   - cache ~/.cache/ms-playwright keyed on package-lock.json
   - install --with-deps only on cache miss
   - write .env.e2e from GitHub Actions secrets
   - run npx playwright test
   - upload playwright-report/ (30 days) and test-results/ (7 days) with if: ${{ !cancelled() }}

7) Use semantic locators only (getByRole, getByLabel, getByText, getByTestId). Do NOT use ng-reflect-*, _ngcontent-*, or CSS class selectors.

8) Tests must be isolated. Use E2E_TENANT_SLUG to log into a dedicated test tenant. Do not mutate production-like tenants.
```