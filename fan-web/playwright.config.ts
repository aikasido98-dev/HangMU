import { defineConfig, devices } from '@playwright/test';

/** The fan web end to end (`just e2e`, tools/devtools e2e.py): the harness starts PostgreSQL, the
 * SMS sink, the API and this app, then runs these journeys on the installed Chrome at a laptop
 * and a phone size, and on WebKit at an iPhone size (CR-295 CR295-W4, ADR-013 item 6). WebKit
 * keeps no Secure cookie on http://localhost: it opens the HTTPS front of the harness. */
export default defineConfig({
  testDir: './e2e',
  fullyParallel: false,
  forbidOnly: !!process.env.CI,
  retries: 0,
  workers: 1,
  timeout: 90_000,
  expect: { timeout: 15_000 },
  reporter: [['list'], ['html', { open: 'never' }]],
  use: {
    baseURL: process.env.E2E_BASE_URL ?? 'http://localhost:3100',
    locale: 'vi-VN',
    timezoneId: 'Asia/Ho_Chi_Minh',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  projects: [
    {
      name: 'laptop',
      use: { ...devices['Desktop Chrome'], channel: 'chrome', viewport: { width: 1366, height: 768 } },
    },
    { name: 'phone', use: { ...devices['Pixel 7'], channel: 'chrome' } },
    {
      name: 'iphone',
      use: {
        ...devices['iPhone 15'],
        baseURL: process.env.E2E_SECURE_URL ?? 'https://localhost:3443',
        ignoreHTTPSErrors: true, // the harness made the certificate for this run
      },
    },
  ],
});
