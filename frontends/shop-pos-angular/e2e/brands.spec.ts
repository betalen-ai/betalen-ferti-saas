import { test, expect, Route } from '@playwright/test';

const FAKE_TOKEN = 'eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ0ZXN0Iiwicm9sZSI6Ik9XTkVSIn0.fake';
const FAKE_TENANT = {
  id: '00000000-0000-0000-0000-000000000001',
  name: 'Demo Agro Center',
  gstin: '29ABCDE1234F1Z5',
  status: 'ACTIVE',
};
const FAKE_BRANDS = [
  { id: 'b1', name: 'IFFCO', manufacturer: 'Indian Farmers Fertiliser Cooperative', active: true },
  { id: 'b2', name: 'Coromandel Gromor', manufacturer: 'Coromandel International', active: true },
  { id: 'b3', name: 'RCF', manufacturer: 'Rashtriya Chemicals', active: false },
];

// If brand.service.ts expects a wrapped response, change this one line, e.g.
// const BRANDS_BODY = { items: FAKE_BRANDS };   or   { data: FAKE_BRANDS }
const BRANDS_BODY: unknown = FAKE_BRANDS;

const ORIGIN = 'http://localhost:4200';

function corsHeaders(route: Route): Record<string, string> {
  const requested = route.request().headers()['access-control-request-headers'];
  return {
    'Access-Control-Allow-Origin': ORIGIN,
    'Access-Control-Allow-Credentials': 'true',
    // Reflect whatever headers the app sends (X-Tenant-ID, etc.) so preflight never fails
    'Access-Control-Allow-Headers': requested || 'Authorization, Content-Type',
    'Access-Control-Allow-Methods': 'GET, POST, PATCH, PUT, DELETE, OPTIONS',
  };
}

function json(route: Route, body: unknown, status = 200) {
  return route.fulfill({
    status,
    headers: corsHeaders(route),
    contentType: 'application/json',
    body: JSON.stringify(body),
  });
}

test.describe('Brands page — mocked catalog', () => {
  test.beforeEach(async ({ page }) => {
    // Diagnostics: shows what the app really requests and what fails
    page.on('request', r => r.url().includes('/api/') && console.log('>>', r.method(), r.url()));
    page.on('response', r => r.url().includes('/api/') && console.log('<<', r.status(), r.url()));
    page.on('requestfailed', r => console.log('FAILED', r.url(), r.failure()?.errorText));
    page.on('console', m => m.type() === 'error' && console.log('BROWSER:', m.text()));
    page.on('pageerror', e => console.log('PAGE ERROR:', e.message));

    // One handler for all API calls (avoids route-order surprises)
    await page.route('**/api/v1/**', route => {
      const req = route.request();

      if (req.method() === 'OPTIONS') {
        return route.fulfill({ status: 204, headers: corsHeaders(route) });
      }

      const path = new URL(req.url()).pathname.replace(/\/+$/, '');

      if (path.endsWith('/auth/refresh')) {
        return json(route, { access_token: FAKE_TOKEN, refresh_token: 'fake-refresh', expires_in: 3600 });
      }
      if (path.endsWith('/tenants/me')) {
        return json(route, FAKE_TENANT);
      }
      if (path.endsWith('/brands')) {
        return json(route, BRANDS_BODY);
      }
      if (path.endsWith('/products')) {
        return json(route, []);
      }

      console.log('UNMOCKED API CALL:', req.method(), req.url());
      return json(route, { message: 'not mocked' }, 404);
    });
  });

  test('brands page renders mocked brands', async ({ page }) => {
    await page.goto('/app/brands');
    await expect(page).toHaveURL(/\/app\/brands/, { timeout: 15_000 });
    await expect(page.locator('.brand-row')).toHaveCount(3, { timeout: 10_000 });
    await expect(page.locator('.brand-row').first()).toContainText('IFFCO');
  });

  test('search filters mocked brands', async ({ page }) => {
    await page.goto('/app/brands');
    await expect(page.locator('.brand-row').first()).toBeVisible({ timeout: 10_000 });
    await page.getByPlaceholder(/search brands/i).fill('IFFCO');
    await expect(page.locator('.brand-row')).toHaveCount(1);
    await expect(page.locator('.brand-row')).toContainText('IFFCO');
  });

  test('empty search state is handled gracefully', async ({ page }) => {
    await page.goto('/app/brands');
    await expect(page.locator('.brand-row').first()).toBeVisible({ timeout: 10_000 });
    await page.getByPlaceholder(/search brands/i).fill('__nope__');
    await expect(page.locator('.empty')).toContainText(/no brands found/i);
  });
});