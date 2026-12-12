import { defineConfig, devices } from '@playwright/test';

/** The product end to end (`just e2e`, tools/devtools e2e.py): the harness starts PostgreSQL, the
 * SMS sink, the API, this app and the admin web, then runs the fan journeys on the installed
 * Chrome at a laptop and a phone size and on WebKit at an iPhone size (CR-295 CR295-W4, ADR-013
 * item 6), and the admin journey on Chrome at a desktop size (19.1: 1,280 px and wider). WebKit
 * keeps no Secure cookie on http://localhost: it opens the HTTPS front of the harness. */
const FAN = /journey\.spec\.ts$/;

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
      testMatch: FAN,
      use: { ...devices['Desktop Chrome'], channel: 'chrome', viewport: { width: 1366, height: 768 } },
    },
    { name: 'phone', testMatch: FAN, use: { ...devices['Pixel 7'], channel: 'chrome' } },
    {
      name: 'iphone',
      testMatch: FAN,
      use: {
        ...devices['iPhone 15'],
        baseURL: process.env.E2E_SECURE_URL ?? 'https://localhost:3443',
        ignoreHTTPSErrors: true, // the harness made the certificate for this run
      },
    },
    {
      name: 'admin',
      testMatch: /admin\.spec\.ts$/,
      use: {
        ...devices['Desktop Chrome'],
        channel: 'chrome', // the virtual authenticator of the DevTools protocol
        viewport: { width: 1366, height: 768 },
        baseURL: process.env.E2E_ADMIN_URL ?? 'http://localhost:3000',
      },
    },
  ],
});
