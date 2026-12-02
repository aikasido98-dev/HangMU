import { type APIRequestContext, expect, type Page, test } from '@playwright/test';

/** Journeys of a member on every size (CR-295 CR295-W4). The first (10 §10.5, 12.5): a page
 * behind sign-in sends a stranger to the welcome page; the number, the code from the SMS sink,
 * name and date of birth, the three consents and a nickname bring them back to it; they post,
 * find the post in "Mới nhất", sign out, and nothing of the account is left. Names, numbers and
 * texts are fictional. */

const SMS = process.env.E2E_SMS_URL ?? 'http://127.0.0.1:8025';
const INVITE = process.env.E2E_INVITE ?? '';
const SIZES = ['laptop', 'phone', 'iphone'];

/** A fictional number per journey and size, so each signs up a new member: 912 000 1xy. */
function numberOf(project: string, journey: number): string {
  return `9120001${journey}${Math.max(0, SIZES.indexOf(project)) + 1}`;
}

type Sent = { code: string; message_id: string };

/** The newest code the sink holds for a number, once it is not the message ``before``. */
async function codeSentTo(request: APIRequestContext, e164: string, before = ''): Promise<string> {
  let sent: Sent = { code: '', message_id: before };
  await expect
    .poll(async () => {
      const answer = await request.get(`${SMS}/test/sms/otp`, { params: { to: e164 } });
      if (answer.ok()) sent = (await answer.json()) as Sent;
      return sent.message_id;
    })
    .not.toBe(before);
  return sent.code;
}

async function signUp(page: Page, request: APIRequestContext, digits: string, nickname: string) {
  await page.goto('/home');
  await expect(page).toHaveURL(/\/welcome\?next=%2Fhome$/);
  await page.getByRole('link', { name: 'Điều khoản' }).click();
  await expect(page).toHaveURL(/\/legal\/terms$/);
  await expect(page.getByText('Văn bản giả lập cho kiểm thử.')).toBeVisible();
  await page.goBack();
  await page.getByRole('button', { name: 'Bắt đầu' }).click();

  await expect(page).toHaveURL(/\/auth\/phone$/);
  await page.getByLabel('Số di động').fill(`0${digits}`);
  await page.getByLabel('Mã mời (nếu có)').fill(INVITE);
  await page.getByRole('button', { name: 'Nhận mã' }).click();

  await expect(page).toHaveURL(/\/auth\/otp$/);
  await page.getByLabel('Mã xác minh').fill(await codeSentTo(request, `+84${digits}`));

  await expect(page).toHaveURL(/\/onboarding\/dob$/);
  await page.getByLabel('Họ và tên').fill('Trần Thị Thử Nghiệm');
  await page.getByLabel('Ngày sinh').fill('1994-05-17');
  await page.getByRole('button', { name: 'Tiếp tục' }).click();

  await expect(page).toHaveURL(/\/onboarding\/consents$/);
  await page.getByLabel('Tôi đồng ý với Điều khoản dịch vụ').check();
  await page.getByLabel('Tôi đồng ý với Tiêu chuẩn cộng đồng').check();
  await page.getByLabel('Tôi đã đọc Chính sách quyền riêng tư').check();
  await page.getByRole('button', { name: 'Tiếp tục' }).click();

  await expect(page).toHaveURL(/\/onboarding\/nickname$/);
  await page.getByLabel('Nickname').fill(nickname);
  await expect(page.getByText('Dùng được')).toBeVisible();
  await page.getByRole('button', { name: 'Tiếp tục' }).click();
}

test('a new member signs up, posts, finds the post and signs out', async ({ page, request }, info) => {
  const project = info.project.name;
  const stamp = String(Date.now() % 100_000);
  const text = `Hàng tiền vệ cần pressing sớm hơn ở hiệp hai (${project} ${stamp})`;

  await signUp(page, request, numberOf(project, 0), `e2e_${project}_${stamp}`);
  await expect(page).toHaveURL(/\/home$/);
  await expect(page.getByText('Bài mới trong cộng đồng')).toBeVisible();

  const tabs = page.getByRole('navigation', { name: 'Điều hướng chính' });
  await tabs.getByRole('link', { name: 'Cộng đồng' }).click();
  await expect(page).toHaveURL(/\/community$/);
  await page.getByRole('link', { name: 'Bạn đang nghĩ gì về United?' }).click();

  await expect(page).toHaveURL(/\/compose$/);
  await page.getByLabel('Bạn đang nghĩ gì về United?').fill(text);
  await page.getByRole('button', { name: 'Đăng', exact: true }).click();
  await expect(page).toHaveURL(/\/post\/[0-9a-f-]{36}$/);
  await expect(page.getByText(text)).toBeVisible();

  await tabs.getByRole('link', { name: 'Cộng đồng' }).click();
  await expect(page.getByRole('tab', { name: 'Mới nhất' })).toHaveAttribute('aria-selected', 'true');
  await expect(page.getByText(text)).toBeVisible();

  await tabs.getByRole('link', { name: 'Hồ sơ' }).click();
  await expect(page.getByText(text)).toBeVisible();
  await page.getByRole('link', { name: 'Cài đặt' }).click();
  await page.getByRole('button', { name: 'Đăng xuất' }).click();
  await expect(page.getByRole('link', { name: 'Tham gia hoặc đăng nhập' })).toBeVisible();

  await page.goto('/home');
  await expect(page).toHaveURL(/\/welcome\?next=%2Fhome$/);
  const cookies = (await page.context().cookies()).map((cookie) => cookie.name);
  expect(cookies).not.toContain('__Host-hm_s');
});
