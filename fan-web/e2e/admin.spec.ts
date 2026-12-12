import { type CDPSession, expect, type Page, test } from '@playwright/test';

/** ADM-01 end to end (HM-ADM-201, HM-ADM-502, AC-ADM-03): a super_admin invited by
 * `hangmu-admin bootstrap` (19 S13) activates the account with the code read out and a security
 * key, signs in with the same key, sees who they are, and signs out. The key is Chrome's virtual
 * authenticator: a roaming FIDO2 key that verifies its user and keeps its credential on the key,
 * as the company's keys do (19 S2). Names are fictional. */

const TOKEN = process.env.E2E_ADMIN_TOKEN ?? '';
const CODE = process.env.E2E_ADMIN_CODE ?? '';

async function securityKey(page: Page): Promise<{ cdp: CDPSession; id: string }> {
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('WebAuthn.enable');
  const { authenticatorId } = await cdp.send('WebAuthn.addVirtualAuthenticator', {
    options: {
      protocol: 'ctap2',
      transport: 'usb',
      hasResidentKey: true,
      hasUserVerification: true,
      isUserVerified: true,
      automaticPresenceSimulation: true,
    },
  });
  return { cdp, id: authenticatorId };
}

test('a new super_admin activates the account with a key, signs in and signs out', async ({ page }) => {
  const key = await securityKey(page);

  await page.goto('/');
  await expect(page).toHaveURL(/\/sign-in$/);

  await page.goto(`/activate/${TOKEN}`);
  const code = page.getByRole('textbox', { name: 'Mã kích hoạt' });
  const register = page.getByRole('button', { name: 'Đăng ký khóa bảo mật' });
  await code.fill('ZZZZ9999'); // a wrong code is counted and refused (S9)
  await register.click();
  await expect(page.getByText(/Hãy liên hệ người mời/)).toBeVisible();
  // The key made a credential for the refused attempt; a real person would use the same key
  // again, and the API never registered that credential: drop it so sign-in picks the right one.
  await key.cdp.send('WebAuthn.clearCredentials', { authenticatorId: key.id });
  await code.fill(CODE);
  await register.click();
  await expect(page.getByText(/Đã kích hoạt/)).toBeVisible();

  await page.getByRole('link', { name: 'Đến trang đăng nhập' }).click();
  await expect(page).toHaveURL(/\/sign-in$/);
  await page.getByRole('button', { name: 'Đăng nhập bằng khóa bảo mật' }).click();
  await expect(page.getByText('Quản Trị Thử')).toBeVisible();
  await expect(page.getByText(/Quản trị hệ thống/)).toBeVisible();

  await page.getByRole('button', { name: 'Đăng xuất' }).click();
  await expect(page).toHaveURL(/\/sign-in$/);
  await page.goto('/');
  await expect(page).toHaveURL(/\/sign-in$/);
});
