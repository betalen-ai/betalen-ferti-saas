# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: brands.spec.ts >> Brands page — mocked catalog >> empty search state is handled gracefully
- Location: e2e\brands.spec.ts:94:3

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: locator('.brand-row').first()
Expected: visible
Timeout: 10000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" locator('.brand-row').first() with timeout 10000ms
  - waiting for locator('.brand-row').first()

```

```yaml
- main:
  - link "Ferti+ dashboard":
    - /url: /app/dashboard
    - text: 
    - strong: Ferti+
  - text: 
  - searchbox "Search"
  - text:  Demo Agro Center Free
  - button "S Account "
  - complementary:
    - text: SHOP
    - link " Dashboard":
      - /url: /app/dashboard
    - link " New Sale":
      - /url: /app/pos
    - link " Products":
      - /url: /app/products
    - link " Brands":
      - /url: /app/brands
    - link " Stock":
      - /url: /app/stock
    - link " Farmers":
      - /url: /app/farmers
    - link " Khata":
      - /url: /app/khata
    - link " Bills":
      - /url: /app/bills
    - link " Seasons":
      - /url: /app/seasons
    - link " Settings":
      - /url: /app/settings
    - button " Collapse menu"
  - main:
    - text: PRODUCT CATALOG
    - heading "Brands" [level=1]
    - paragraph: Manage the manufacturers and brands carried by your shop.
    - button " Add Brand"
    - heading "Brand list" [level=2]
    - text: 3 brands
    - table:
      - rowgroup:
        - row "Brand Manufacturer Products Status Actions":
          - columnheader "Brand"
          - columnheader "Manufacturer"
          - columnheader "Products"
          - columnheader "Status"
          - columnheader "Actions"
      - rowgroup:
        - row "IFFCO Indian Farmers Fertiliser Cooperative 0 Active Edit Deactivate":
          - cell "IFFCO"
          - cell "Indian Farmers Fertiliser Cooperative"
          - cell "0"
          - cell "Active"
          - cell "Edit Deactivate":
            - button "Edit"
            - button "Deactivate"
        - row "Coromandel Gromor Coromandel International 0 Active Edit Deactivate":
          - cell "Coromandel Gromor"
          - cell "Coromandel International"
          - cell "0"
          - cell "Active"
          - cell "Edit Deactivate":
            - button "Edit"
            - button "Deactivate"
        - row "RCF Rashtriya Chemicals 0 Inactive Edit":
          - cell "RCF"
          - cell "Rashtriya Chemicals"
          - cell "0"
          - cell "Inactive"
          - cell "Edit":
            - button "Edit"
  - text: " Online  Today: 17 Dec 2026  Cash drawer: ₹0"
  - link " Help & settings":
    - /url: /app/settings
```

# Test source

```ts
  1   | import { test, expect, Route } from '@playwright/test';
  2   | 
  3   | const FAKE_TOKEN = 'eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ0ZXN0Iiwicm9sZSI6Ik9XTkVSIn0.fake';
  4   | const FAKE_TENANT = {
  5   |   id: '00000000-0000-0000-0000-000000000001',
  6   |   name: 'Demo Agro Center',
  7   |   gstin: '29ABCDE1234F1Z5',
  8   |   status: 'ACTIVE',
  9   | };
  10  | const FAKE_BRANDS = [
  11  |   { id: 'b1', name: 'IFFCO', manufacturer: 'Indian Farmers Fertiliser Cooperative', active: true },
  12  |   { id: 'b2', name: 'Coromandel Gromor', manufacturer: 'Coromandel International', active: true },
  13  |   { id: 'b3', name: 'RCF', manufacturer: 'Rashtriya Chemicals', active: false },
  14  | ];
  15  | 
  16  | // If brand.service.ts expects a wrapped response, change this one line, e.g.
  17  | // const BRANDS_BODY = { items: FAKE_BRANDS };   or   { data: FAKE_BRANDS }
  18  | const BRANDS_BODY: unknown = FAKE_BRANDS;
  19  | 
  20  | const ORIGIN = 'http://localhost:4200';
  21  | 
  22  | function corsHeaders(route: Route): Record<string, string> {
  23  |   const requested = route.request().headers()['access-control-request-headers'];
  24  |   return {
  25  |     'Access-Control-Allow-Origin': ORIGIN,
  26  |     'Access-Control-Allow-Credentials': 'true',
  27  |     // Reflect whatever headers the app sends (X-Tenant-ID, etc.) so preflight never fails
  28  |     'Access-Control-Allow-Headers': requested || 'Authorization, Content-Type',
  29  |     'Access-Control-Allow-Methods': 'GET, POST, PATCH, PUT, DELETE, OPTIONS',
  30  |   };
  31  | }
  32  | 
  33  | function json(route: Route, body: unknown, status = 200) {
  34  |   return route.fulfill({
  35  |     status,
  36  |     headers: corsHeaders(route),
  37  |     contentType: 'application/json',
  38  |     body: JSON.stringify(body),
  39  |   });
  40  | }
  41  | 
  42  | test.describe('Brands page — mocked catalog', () => {
  43  |   test.beforeEach(async ({ page }) => {
  44  |     // Diagnostics: shows what the app really requests and what fails
  45  |     page.on('request', r => r.url().includes('/api/') && console.log('>>', r.method(), r.url()));
  46  |     page.on('response', r => r.url().includes('/api/') && console.log('<<', r.status(), r.url()));
  47  |     page.on('requestfailed', r => console.log('FAILED', r.url(), r.failure()?.errorText));
  48  |     page.on('console', m => m.type() === 'error' && console.log('BROWSER:', m.text()));
  49  |     page.on('pageerror', e => console.log('PAGE ERROR:', e.message));
  50  | 
  51  |     // One handler for all API calls (avoids route-order surprises)
  52  |     await page.route('**/api/v1/**', route => {
  53  |       const req = route.request();
  54  | 
  55  |       if (req.method() === 'OPTIONS') {
  56  |         return route.fulfill({ status: 204, headers: corsHeaders(route) });
  57  |       }
  58  | 
  59  |       const path = new URL(req.url()).pathname.replace(/\/+$/, '');
  60  | 
  61  |       if (path.endsWith('/auth/refresh')) {
  62  |         return json(route, { access_token: FAKE_TOKEN, refresh_token: 'fake-refresh', expires_in: 3600 });
  63  |       }
  64  |       if (path.endsWith('/tenants/me')) {
  65  |         return json(route, FAKE_TENANT);
  66  |       }
  67  |       if (path.endsWith('/brands')) {
  68  |         return json(route, BRANDS_BODY);
  69  |       }
  70  |       if (path.endsWith('/products')) {
  71  |         return json(route, []);
  72  |       }
  73  | 
  74  |       console.log('UNMOCKED API CALL:', req.method(), req.url());
  75  |       return json(route, { message: 'not mocked' }, 404);
  76  |     });
  77  |   });
  78  | 
  79  |   test('brands page renders mocked brands', async ({ page }) => {
  80  |     await page.goto('/app/brands');
  81  |     await expect(page).toHaveURL(/\/app\/brands/, { timeout: 15_000 });
  82  |     await expect(page.locator('.brand-row')).toHaveCount(3, { timeout: 10_000 });
  83  |     await expect(page.locator('.brand-row').first()).toContainText('IFFCO');
  84  |   });
  85  | 
  86  |   test('search filters mocked brands', async ({ page }) => {
  87  |     await page.goto('/app/brands');
  88  |     await expect(page.locator('.brand-row').first()).toBeVisible({ timeout: 10_000 });
  89  |     await page.getByPlaceholder(/search brands/i).fill('IFFCO');
  90  |     await expect(page.locator('.brand-row')).toHaveCount(1);
  91  |     await expect(page.locator('.brand-row')).toContainText('IFFCO');
  92  |   });
  93  | 
  94  |   test('empty search state is handled gracefully', async ({ page }) => {
  95  |     await page.goto('/app/brands');
> 96  |     await expect(page.locator('.brand-row').first()).toBeVisible({ timeout: 10_000 });
      |                                                      ^ Error: expect(locator).toBeVisible() failed
  97  |     await page.getByPlaceholder(/search brands/i).fill('__nope__');
  98  |     await expect(page.locator('.empty')).toContainText(/no brands found/i);
  99  |   });
  100 | });
```