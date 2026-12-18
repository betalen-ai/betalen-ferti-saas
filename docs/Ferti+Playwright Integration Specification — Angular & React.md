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
Based on your Angular routing, guards, auth service, and tenant model, here is the exact list of **E2E test cases** needed—broken into **Public (Static)** vs. **Authenticated (Tenant-Scoped)** flows.

---

## 1. Public / Static Site Tests (Before Login)

These run **without** authentication. They verify the marketing pages and guest guards.

| # | Test Case | Route | What to Assert |
|---|---|---|---|
| **P1** | Home page loads | `/` | `HomeComponent` renders, navbar visible, `Ferti+` brand visible |
| **P2** | About page loads | `/about` | `AboutComponent` content visible |
| **P3** | Products (marketing) page loads | `/products` | Marketing products content (note: this is **not** the tenant catalog) |
| **P4** | Pricing page loads | `/pricing` | Pricing cards visible |
| **P5** | Contact page loads | `/contact` | Contact form visible |
| **P6** | Unknown route shows 404 | `/does-not-exist` | `NotFoundComponent` renders |
| **P7** | Signin page is accessible when guest | `/signin` | Email tab visible, method tabs (`Email` / `Phone`) present |
| **P8** | Signup page is accessible when guest | `/signup` | Owner name, shop name, email, phone, password fields visible |
| **P9** | Guest guard redirects logged-in user away from `/signin` | login → visit `/signin` | Redirects to `/app/dashboard` |

**Note on P3:** `/products` (top-level) is your **public marketing** page. `/app/products` (under `/app`) is the **tenant-scoped catalog**. These are two different components—test both, but separately.

---

## 2. Signup & Onboarding Flow

| # | Test Case | Steps | Assert |
|---|---|---|---|
| **S1** | Signup with valid data creates tenant + redirects to dashboard | Fill all 6 fields → click **Create account** | Redirect to `/app/dashboard`, `tenantName()` shows the new shop name |
| **S2** | Signup rejects mismatched passwords | Fill passwords with mismatch → submit | Inline error: *"Passwords do not match."* — no network call made |
| **S3** | Signup rejects invalid phone (short / non-numeric) | Phone = `12345` → submit | Inline error: *"Enter exactly 10 digits."* |
| **S4** | Signup rejects invalid email | Email = `not-an-email` → submit | Inline error: *"Enter a valid email address."* |
| **S5** | Signup rejects password < 8 chars | Password = `123` → submit | Inline error: *"Use at least 8 characters."* |
| **S6** | Signup rejects duplicate email | Sign up with an already-used email | Banner: *"This email address is already registered."* |
| **S7** | Signup rejects duplicate shop name | Sign up with an existing shop name | Banner: *"The shop or owner account already exists."* |
| **S8** | Signup strips non-digits from phone input | Type `98765abc4321` | Field becomes `987654321` (10 digits only) |
| **S9** | After signup, tenant chip in topbar shows new shop name | After S1 | `.tenant-chip .tenant-name` = shop name entered |

---

## 3. Sign In Flow

| # | Test Case | Steps | Assert |
|---|---|---|---|
| **I1** | Sign in with valid owner credentials | `/signin` → fill email + password + tenant slug → click **Sign in** | Redirect to `/app/dashboard`, `authenticated()` is true |
| **I2** | Sign in without tenant slug (super admin) | Same but leave **Shop Subdomain / Tenant ID** blank | Succeeds for admin user; tenant chip shows admin tenant or fallback |
| **I3** | Sign in with wrong password | Correct email, wrong password | Error banner: *"The shop, email or password is incorrect."* |
| **I4** | Sign in with unknown email | Random email | Same *"incorrect"* error |
| **I5** | Sign in with malformed email | `abc` → submit | Inline validation error, no API call |
| **I6** | Sign in with password < 8 chars | `1234567` → submit | Inline error *"Password must be at least 8 characters."* |
| **I7** | Phone tab: send OTP | Switch to **Phone** tab → enter 10-digit phone → **Send OTP** | UI shows 6-digit OTP field, `resendSeconds = 30` countdown starts, OTP expiry countdown shows `05:00` |
| **I8** | Phone tab: verify OTP (demo `123456`) | Enter `123456` → **Verify and sign in** | Redirects to `/app/dashboard` |
| **I9** | Phone tab: invalid OTP | Enter `000000` | Error: *"That code is not correct."* (or demo mock accepts only `123456`) |
| **I10** | Phone tab: resend is disabled during cooldown | After Send OTP | **Resend code** button disabled, text *"Resend code in NNs"* |
| **I11** | Phone tab: max 5 attempts | Enter wrong OTP 5 times | Button disabled after 5 attempts, hint shows *"Attempts remaining: 0"* |
| **I12** | Switch tabs resets OTP state | Send OTP → switch to Email → back to Phone | OTP input cleared, `otpSent = false` |
| **I13** | Show / Hide password toggle | Click **Show** | Password input becomes `type="text"`, button label becomes **Hide** |

---

## 4. Auth Guards & Session Restoration

| # | Test Case | Steps | Assert |
|---|---|---|---|
| **G1** | Visiting `/app/*` without session redirects to `/signin?returnUrl=…` | Fresh context → visit `/app/brands` | URL becomes `/signin?returnUrl=%2Fapp%2Fbrands` |
| **G2** | After login, `returnUrl` is honored | Fresh context → visit `/app/brands` → login | Ends at `/app/brands` (not dashboard) |
| **G3** | Session persists on page reload | Login → `page.reload()` | Still on `/app/*`, no redirect to `/signin` |
| **G4** | `restoreSession` succeeds via refresh token | Login → reload | `authenticated()` stays true, tenant chip still shows name |
| **G5** | Logged-in user visiting `/signin` gets redirected | Login → `page.goto('/signin')` | Redirects to `/app/dashboard` (guestGuard) |
| **G6** | Logged-in user visiting `/signup` gets redirected | Login → `page.goto('/signup')` | Redirects to `/app/dashboard` (guestGuard) |
| **G7** | 401 triggers silent refresh and retries request | Login → let access token expire → navigate to a page that calls API | Request is retried with new token; user stays logged in (no redirect) |
| **G8** | Refresh failure clears session and redirects | Login → break refresh token → trigger 401 | Redirects to `/signin` |
| **G9** | Sign out clears everything and redirects | Click **Account → Sign out** | Redirects to `/signin`, `/app/*` inaccessible afterwards |
| **G10** | After sign out, visiting `/app/brands` redirects | After G9 → visit `/app/brands` | `/signin?returnUrl=…` |
| **G11** | Unauthenticated API calls do not send `Authorization` header | Check network when hitting `/auth/login` | No `Authorization` header (interceptor skips PUBLIC_PATHS) |

---

## 5. Authenticated Shell (Tenant-Scoped UI)

| # | Test Case | Steps | Assert |
|---|---|---|---|
| **A1** | App shell renders with sidebar and topbar after login | Login | `.sidebar` visible, topbar with `Ferti+` brand visible |
| **A2** | Tenant name from `GET /tenants/me` is shown in topbar | Login | `.tenant-chip .tenant-name` matches the tenant's `name` |
| **A3** | Sidebar lists all 11 nav items | Login | Dashboard, New Sale, Products, Brands, Categories, Stock, Farmers, Khata, Bills, Seasons, Settings |
| **A4** | Clicking a sidebar link navigates and marks it active | Click **Brands** | URL = `/app/brands`, `.sidebar a.active` contains "Brands" |
| **A5** | Collapse sidebar toggles width class | Click **Collapse menu** | `.sidebar.collapsed` present, label becomes **Expand menu** |
| **A6** | Mobile: menu button opens drawer | Viewport ≤ 760px → click `.menu-button` | `.sidebar.drawer-open` visible, `.scrim` visible |
| **A7** | Mobile: clicking a nav item closes the drawer | Open drawer → click **Brands** | Drawer closes, navigated to `/app/brands` |
| **A8** | Escape closes drawer and profile menu | Open drawer → press Esc | Both close |
| **A9** | Profile menu opens on Account button | Click `.profile-button` | `.profile-menu` visible with name, *Profile and settings*, *Sign out* |
| **A10** | Profile menu **Profile and settings** navigates | Click it | URL = `/app/settings` |
| **A11** | Cash drawer in status bar shows from `ShopDataService` | Login | `.statusbar` shows `Cash drawer: ₹…` |
| **A12** | Topbar global search input is visible | Login | `input[aria-label="Search"]` visible |
| **A13** | **Tenant data isolation:** shop A cannot see shop B's products | Login as shop A → navigate to `/app/products` | Only shop A's products listed (verify count matches shop A's DB rows) |
| **A14** | **Tenant data isolation via API:** `GET /products` returns only own tenant | Login as shop A → Network tab | Response contains only shop A rows |

---

## 6. Tenant-Scoped Brands Page (`/app/brands`)

| # | Test Case | Steps | Assert |
|---|---|---|---|
| **B1** | Brands list loads on init | Navigate to `/app/brands` | `.brand-row` appears within 15s |
| **B2** | Brand list shows brand name, manufacturer, product count | Navigate | Each row has `.brand-name`, `.manufacturer`, `.product-count` |
| **B3** | Search filters by brand name | Type `IFFCO` | Only rows containing IFFCO visible (or empty state) |
| **B4** | Search filters by manufacturer | Type `Cooperative` | Only rows whose manufacturer matches |
| **B5** | Empty search shows empty state | Type `__zzz__` | `.empty` contains *"No brands found"* |
| **B6** | Active ribbon vs inactive ribbon | Any brand row | `.active-ribbon` if `brand.active`, `.inactive-ribbon` otherwise |
| **B7** | Brand row shows `ACTIVE` / `INACTIVE` label | Any brand row | `.corner-ribbon` text is one of the two |
| **B8** | Tenant B does not see Tenant A's brands | Login as tenant B → `/app/brands` | No brand from tenant A appears (if brands are global, this is a catalog test instead) |

**Important nuance:** In your current implementation, `brandService.refreshBrands()` calls `this.helper.url('/brands', query)` — which may or may not be tenant-scoped depending on backend. Verify which scope your brands endpoint returns before writing B8.

---

## 7. Tenant-Scoped Products Page (`/app/products`)

| # | Test Case | Steps | Assert |
|---|---|---|---|
| **PR1** | Products list loads on init | `/app/products` | Product rows appear |
| **PR2** | Product row shows name, brand, category, grade, HSN | Navigate | All present in `.manufacturer` line |
| **PR3** | Product row shows all packs in pack table | Navigate | `.packs-row` count = sum of all product packs |
| **PR4** | Low-stock chip shows when stock ≤ threshold | Navigate | `.meta-chip` with *"Low stock"* visible for such products |
| **PR5** | Search by product name | Type product name | Filtered rows |
| **PR6** | Search by brand name | Type brand | Filtered rows |
| **PR7** | Search by pack label | Type `50 kg` | Products with that pack shown |
| **PR8** | Add Product → Master Product picker autofills name/grade/HSN | Open add form → select master product | `productName`, `productGrade`, `productHsn` fields populated; grade & HSN `readonly` |
| **PR9** | Save product with packs | Fill form, add 2 packs, save | Product appears in list with 2 packs in pack table |
| **PR10** | Edit product keeps master product selection locked | Click Edit on a product | Master picker disabled, values shown |
| **PR11** | Deactivate product marks ribbon INACTIVE | Click Deactivate → confirm | Row ribbon becomes INACTIVE |
| **PR12** | Tenant isolation on products | Login as shop B | Shop A's products absent |

---

## 8. Tenant-Scoped Categories Page (`/app/categories`)

| # | Test Case | Steps | Assert |
|---|---|---|---|
| **C1** | Categories list loads | `/app/categories` | `.brand-row` rows present |
| **C2** | Category search filters by name/type | Type category name | Filtered |
| **C3** | Category shows product count | Navigate | `.product-count` shows correct number |
| **C4** | Tenant isolation | Login as shop B | Shop A's categories absent |

---

## 9. Tenant-Scoped Stock Page (`/app/stock`)

| # | Test Case | Steps | Assert |
|---|---|---|---|
| **ST1** | Stock by product and pack list loads | `/app/stock` | `.brand-row` rows present |
| **ST2** | Low-stock rows show LOW ribbon | Navigate | Row with `baseStock ≤ low_stock_level` has `.inactive-ribbon` |
| **ST3** | Stock ledger list loads | Navigate | `.brand-row` rows present |
| **ST4** | Record Stock → stock-in flow | Click **Record Stock** → mode = Stock in → choose product/pack → qty → save | Stock ledger gains a new entry with green ribbon |
| **ST5** | Stock adjustment flow | Record Stock → mode = Adjustment → choose lot → negative qty → reason → save | Ledger entry appears with red ribbon |
| **ST6** | Adjustment that would go negative asks for confirm | Attempt negative stock beyond current balance | `confirm()` dialog appears |
| **ST7** | Search filters stock rows | Type product name | Filtered |

---

## 10. Tenant-Scoped Farmers & Khata Pages (`/app/farmers`, `/app/khata`)

| # | Test Case | Steps | Assert |
|---|---|---|---|
| **F1** | Farmers list loads | `/app/farmers` | Rows visible |
| **F2** | Farmer row shows balance | Navigate | `.meta-chip` *"Outstanding: ₹…"* present |
| **F3** | Farmer with dues shows DUE ribbon | Navigate | `.inactive-ribbon` for such rows |
| **F4** | Search by name / mobile / village | Type mobile | Filtered |
| **F5** | Add farmer flow | **Add Farmer** → fill → save | New farmer visible |
| **F6** | Duplicate mobile warning | Add farmer with existing mobile | Inline `.warn` *"A farmer with this mobile number already exists."* |
| **K1** | Khata page — Balances due list | `/app/khata` | Only farmers with balance > 0 |
| **K2** | Receive Payment flow | **Receive Payment** → choose farmer → amount → save | Balance decreases, ledger gains a **CREDIT** entry |
| **K3** | Fill full balance button | Open payment form for a farmer | Click **Fill full balance** → amount prefilled |
| **K4** | Ledger search | Type description text | Filtered |
| **K5** | Void bill reverses stock | Not on Khata — see Bills |

---

## 11. Bills & POS Pages (`/app/bills`, `/app/pos`)

| # | Test Case | Steps | Assert |
|---|---|---|---|
| **BL1** | Bills list loads | `/app/bills` | `.brand-row` per bill |
| **BL2** | Bill row ribbon color by status | Navigate | `PAID` (green), `CREDIT` (yellow), `VOID` / `HELD` (red) |
| **BL3** | Search by bill number / customer / amount | Type bill number | Filtered |
| **BL4** | Print A4 invoice opens popup with correct totals | Click **Print A4** | New window opens with line items, subtotal, tax, total, balance |
| **BL5** | Print 80mm invoice opens popup | Click **Print 80mm** | Same content, thermal page size in CSS |
| **BL6** | Share WhatsApp opens wa.me with correct text | Click **Share WhatsApp** | New tab URL starts with `https://wa.me/?text=` |
| **BL7** | Void bill requires reason | Click **Void bill** → dismiss prompt | No change; provide reason → bill marked VOID |
| **POS1** | Create a sale via POS (New Sale) | `/app/pos` → add items → choose farmer → payment type → save | New bill appears in `/app/bills` with correct total |

---

## 12. Seasons Page (`/app/seasons`)

| # | Test Case | Steps | Assert |
|---|---|---|---|
| **SE1** | Seasons list loads with seeded Kharif/Rabi/Zaid rows | `/app/seasons` | Rows with correct names visible |
| **SE2** | Current season shows green ribbon | Navigate | A season whose `start_date ≤ today ≤ end_date` has `.active-ribbon` `ACTIVE` |
| **SE3** | Past season shows red ribbon | Navigate | `.inactive-ribbon` `PAST` |
| **SE4** | Upcoming season shows yellow ribbon | Navigate | `.upcoming-ribbon` `UPCOMING` |
| **SE5** | Search filters seasons | Type `Kharif` | Filtered |
| **SE6** | No add/edit/delete UI is present | Navigate | No "Add Season" button, no Deactivate action |

---

## 13. Settings Page (`/app/settings`)

| # | Test Case | Steps | Assert |
|---|---|---|---|
| **SET1** | Settings page loads | `/app/settings` | Tenant name and GSTIN shown |
| **SET2** | Update tenant name reflects in topbar | Update name → save | `.tenant-chip .tenant-name` updates immediately |
| **SET3** | Update tenant via `PATCH /tenants/{id}` | Save changes | Network call hits correct endpoint, response updates both `tenant` and `tenantDetails` signals |

---

## 14. Quick Start: Copy-Paste Starter for `e2e/auth.spec.ts`

Run these first — they unblock every other test by giving you a working `storageState`:

```ts
import { test, expect } from '@playwright/test';

const env = (globalThis as unknown as {
  process?: { env?: Record<string, string | undefined> };
}).process?.env ?? {};

const EMAIL = env['E2E_OWNER_EMAIL'] ?? 'owner@demo.com';
const PASSWORD = env['E2E_OWNER_PASSWORD'] ?? 'password123';

test.describe('Auth — sign in and guards', () => {
  test('I1 — sign in with valid credentials', async ({ page }) => {
    await page.goto('/signin');
    await page.getByLabel('Email address').fill(EMAIL);
    await page.getByLabel('Password', { exact: false }).fill(PASSWORD);
    await page.getByRole('button', { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/app\/dashboard/, { timeout: 15_000 });
  });

  test('G1 — protected route redirects to signin with returnUrl', async ({ page }) => {
    await page.goto('/app/brands');
    await expect(page).toHaveURL(/\/signin\?returnUrl=/);
  });

  test('G3 — session persists after reload', async ({ page }) => {
    await page.goto('/signin');
    await page.getByLabel('Email address').fill(EMAIL);
    await page.getByLabel('Password', { exact: false }).fill(PASSWORD);
    await page.getByRole('button', { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/app\//);
    await page.reload();
    await expect(page).toHaveURL(/\/app\//);
    await expect(page.locator('.brand-name')).toBeVisible();
  });
});
```

---

## Summary Table

| Category | Count |
|---|---|
| Public / static pages | 9 |
| Signup | 9 |
| Sign in | 13 |
| Guards & session | 11 |
| App shell (tenant-scoped UI) | 14 |
| Brands | 8 |
| Products | 12 |
| Categories | 4 |
| Stock | 7 |
| Farmers & Khata | 11 |
| Bills & POS | 8 |
| Seasons | 6 |
| Settings | 3 |
| **Total** | **~115** |

Start with **Sections 1, 3, 4, 5** — that covers "static site works" → "login works" → "tenant data appears". Everything else builds on top of a successful login + tenant load. Once those ~30 tests pass, expand into per-page scenarios (Sections 6–13).