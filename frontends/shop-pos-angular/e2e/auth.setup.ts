import { test as setup, expect } from '@playwright/test';

const FAKE_TOKEN = 'eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ0ZXN0Iiwicm9sZSI6Ik9XTkVSIn0.fake';
const FAKE_TENANT = {
  id: '00000000-0000-0000-0000-000000000001',
  name: 'Demo Agro Center',
  gstin: '29ABCDE1234F1Z5',
  status: 'ACTIVE',
};
const cors = {
  'Access-Control-Allow-Origin': 'http://localhost:4200',
  'Access-Control-Allow-Credentials': 'true',
  'Access-Control-Allow-Headers': 'Authorization, Content-Type',
  'Access-Control-Allow-Methods': 'GET, POST, PATCH, PUT, DELETE, OPTIONS',
};

setup('authenticate as shop owner', async ({ page }) => {
  await page.route('**/api/v1/**', route => {
    if (route.request().method() === 'OPTIONS') {
      return route.fulfill({ status: 204, headers: cors });
    }
    return route.fallback();
  });

  await page.route('**/api/v1/auth/login', route =>
    route.fulfill({
      status: 200,
      headers: cors,
      contentType: 'application/json',
      body: JSON.stringify({
        access_token: FAKE_TOKEN,
        refresh_token: 'fake-refresh',
        expires_in: 3600,
      }),
    }),
  );
  await page.route('**/api/v1/auth/refresh', route =>
    route.fulfill({
      status: 200,
      headers: cors,
      contentType: 'application/json',
      body: JSON.stringify({ access_token: FAKE_TOKEN, expires_in: 3600 }),
    }),
  );
  await page.route('**/api/v1/tenants/me', route =>
    route.fulfill({
      status: 200,
      headers: cors,
      contentType: 'application/json',
      body: JSON.stringify(FAKE_TENANT),
    }),
  );

  await page.goto('/signin');
  await page.locator('#email').fill('owner@demo.com');
  await page.locator('#password').fill('Password1!');
  await page.getByRole('button', { name: /sign in/i }).click();

  await expect(page).toHaveURL(/\/app\//, { timeout: 20_000 });
  await page.context().storageState({ path: 'e2e/.auth/owner.json' });
});