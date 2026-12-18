# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: brands.spec.ts >> Brands page — mocked catalog >> brands page renders mocked brands
- Location: e2e\brands.spec.ts:79:3

# Error details

```
Error: expect(locator).toHaveCount(expected) failed

Locator:  locator('.brand-row')
Expected: 3
Received: 0
Timeout:  10000ms

Call log:
  - Expect "toHaveCount" locator('.brand-row') with timeout 10000ms
  - waiting for locator('.brand-row')
    23 × locator resolved to 0 elements
       - unexpected value "0"

```

# Page snapshot

```yaml
- main [ref=e3]:
  - generic [ref=e5]:
    - generic [ref=e6]:
      - text: 
      - link "Ferti+ dashboard" [ref=e7] [cursor=pointer]:
        - /url: app/dashboard
        - generic [ref=e8]: 
        - strong [ref=e10]: Ferti+
      - generic [ref=e11]:
        - generic [ref=e12]: 
        - searchbox "Search" [ref=e13]
      - generic [ref=e14]:
        - generic "Demo Agro Center" [ref=e15]:
          - generic [ref=e16]: 
          - generic [ref=e18]: Free
        - button "S Account " [ref=e20] [cursor=pointer]:
          - generic [ref=e21]: S
          - generic [ref=e22]: Account
          - generic [ref=e23]: 
    - generic [ref=e24]:
      - complementary [ref=e25]:
        - generic [ref=e26]: SHOP
        - link " Dashboard" [ref=e27] [cursor=pointer]:
          - /url: app/dashboard
          - generic [ref=e28]: 
          - generic [ref=e29]: Dashboard
        - link " New Sale" [ref=e30] [cursor=pointer]:
          - /url: app/pos
          - generic [ref=e31]: 
          - generic [ref=e32]: New Sale
        - link " Products" [ref=e33] [cursor=pointer]:
          - /url: app/products
          - generic [ref=e34]: 
          - generic [ref=e35]: Products
        - link " Brands" [ref=e36] [cursor=pointer]:
          - /url: app/brands
          - generic [ref=e37]: 
          - generic [ref=e38]: Brands
        - link " Stock" [ref=e39] [cursor=pointer]:
          - /url: app/stock
          - generic [ref=e40]: 
          - generic [ref=e41]: Stock
        - link " Farmers" [ref=e42] [cursor=pointer]:
          - /url: app/farmers
          - generic [ref=e43]: 
          - generic [ref=e44]: Farmers
        - link " Khata" [ref=e45] [cursor=pointer]:
          - /url: app/khata
          - generic [ref=e46]: 
          - generic [ref=e47]: Khata
        - link " Bills" [ref=e48] [cursor=pointer]:
          - /url: app/bills
          - generic [ref=e49]: 
          - generic [ref=e50]: Bills
        - link " Seasons" [ref=e51] [cursor=pointer]:
          - /url: app/seasons
          - generic [ref=e52]: 
          - generic [ref=e53]: Seasons
        - link " Settings" [ref=e54] [cursor=pointer]:
          - /url: app/settings
          - generic [ref=e55]: 
          - generic [ref=e56]: Settings
        - button " Collapse menu" [ref=e57] [cursor=pointer]:
          - generic [ref=e58]: 
          - generic [ref=e59]: Collapse menu
      - main [ref=e60]:
        - generic [ref=e62]:
          - generic [ref=e63]:
            - generic [ref=e64]:
              - text: PRODUCT CATALOG
              - heading "Brands" [level=1] [ref=e65]
              - paragraph [ref=e66]: Manage the manufacturers and brands carried by your shop.
            - button " Add Brand" [ref=e67] [cursor=pointer]:
              - generic [ref=e68]: 
              - text: Add Brand
          - generic [ref=e69]:
            - generic [ref=e70]:
              - heading "Brand list" [level=2] [ref=e71]
              - generic [ref=e72]: 3 brands
            - table [ref=e74]:
              - rowgroup [ref=e75]:
                - row [ref=e76]:
                  - columnheader "Brand" [ref=e77]
                  - columnheader "Manufacturer" [ref=e78]
                  - columnheader "Products" [ref=e79]
                  - columnheader "Status" [ref=e80]
                  - columnheader "Actions" [ref=e81]
              - rowgroup [ref=e82]:
                - row [ref=e83]:
                  - cell "IFFCO" [ref=e84]
                  - cell "Indian Farmers Fertiliser Cooperative" [ref=e85]
                  - cell "0" [ref=e86]
                  - cell "Active" [ref=e87]
                  - cell [ref=e89]:
                    - generic [ref=e90]:
                      - button "Edit" [ref=e91] [cursor=pointer]
                      - button "Deactivate" [ref=e92] [cursor=pointer]
                - row [ref=e93]:
                  - cell "Coromandel Gromor" [ref=e94]
                  - cell "Coromandel International" [ref=e95]
                  - cell "0" [ref=e96]
                  - cell "Active" [ref=e97]
                  - cell [ref=e99]:
                    - generic [ref=e100]:
                      - button "Edit" [ref=e101] [cursor=pointer]
                      - button "Deactivate" [ref=e102] [cursor=pointer]
                - row [ref=e103]:
                  - cell "RCF" [ref=e104]
                  - cell "Rashtriya Chemicals" [ref=e105]
                  - cell "0" [ref=e106]
                  - cell "Inactive" [ref=e107]
                  - cell [ref=e109]:
                    - button "Edit" [ref=e111] [cursor=pointer]
    - generic [ref=e112]:
      - generic [ref=e113]:
        - generic [ref=e114]: 
        - text: Online
      - generic [ref=e115]:
        - generic [ref=e116]: 
        - text: "Today: 17 Dec 2026"
      - generic [ref=e117]:
        - generic [ref=e118]: 
        - text: "Cash drawer: ₹0"
      - link " Help & settings" [ref=e119] [cursor=pointer]:
        - /url: app/settings
        - generic [ref=e120]: 
        - text: Help & settings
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
> 82  |     await expect(page.locator('.brand-row')).toHaveCount(3, { timeout: 10_000 });
      |                                              ^ Error: expect(locator).toHaveCount(expected) failed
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
  96  |     await expect(page.locator('.brand-row').first()).toBeVisible({ timeout: 10_000 });
  97  |     await page.getByPlaceholder(/search brands/i).fill('__nope__');
  98  |     await expect(page.locator('.empty')).toContainText(/no brands found/i);
  99  |   });
  100 | });
```