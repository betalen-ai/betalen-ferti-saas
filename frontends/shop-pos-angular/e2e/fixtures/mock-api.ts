import { test as base, expect, Page } from '@playwright/test';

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

async function mockBackend(page: Page): Promise<void> {
  await page.route('**/api/v1/auth/login', route =>
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        access_token: 'fake.jwt.token',
        refresh_token: 'fake-refresh',
        expires_in: 3600,
      }),
    }),
  );

  await page.route('**/api/v1/tenants/me', route =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(FAKE_TENANT) }),
  );

  await page.route('**/api/v1/brands**', route =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(FAKE_BRANDS) }),
  );

  await page.route('**/api/v1/products**', route =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify([]) }),
  );
}

export const test = base.extend({
  page: async ({ page }, use) => {
    await mockBackend(page);
    await use(page);
  },
});

export { expect };