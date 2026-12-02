import { type APIRequestContext, expect, type Page, test } from '@playwright/test';

/** Journeys of a member on every size (CR-295 CR295-W4). The first (10 §10.5, 12.5): a page
 * behind sign-in sends a stranger to the welcome page; the number, the code from the SMS sink,
 * name and date of birth, the three consents and a nickname bring them back to it; they post,
 * like it and see who liked it, comment and edit the comment, find the post in "Mới nhất", sign
 * out, and nothing of the account is left. The second (AUTH-10,
 * AUTH-11, AUTH-14): the sessions name this device, and the number changes with a code sent to the
 * new number and one sent to the current number. The third (PROF-03, PROF-04, PRIV-01): the profile
 * changes and shows, the follow lists open, and who sees a field changes. Names, numbers and texts
 * are fictional. */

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

async function lastMessageTo(request: APIRequestContext, e164: string): Promise<string> {
  const answer = await request.get(`${SMS}/test/sms/otp`, { params: { to: e164 } });
  return ((await answer.json()) as Sent).message_id;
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
  const nickname = `e2e_${project}_${stamp}`;

  await signUp(page, request, numberOf(project, 0), nickname);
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

  await page.getByRole('button', { name: 'Thích' }).first().click();
  await page.getByRole('link', { name: 'Người đã thích' }).click();
  await expect(page).toHaveURL(/\/likes\/post\/[0-9a-f-]{36}$/);
  await expect(page.getByText(`@${nickname}`)).toBeVisible();
  await page.goBack();

  await page.getByRole('textbox', { name: 'Viết bình luận…' }).fill('Cần thêm một tiền vệ đánh chặn');
  await page.getByRole('button', { name: 'Gửi' }).click();
  await expect(page.getByText('Cần thêm một tiền vệ đánh chặn')).toBeVisible();
  await page.getByRole('button', { name: 'Sửa' }).click();
  await page.getByRole('textbox', { name: 'Sửa bình luận' }).fill('Cần thêm hai tiền vệ đánh chặn');
  await page.getByRole('button', { name: 'Lưu' }).click();
  await expect(page.getByText('Cần thêm hai tiền vệ đánh chặn')).toBeVisible();
  await expect(page.getByText(/Đã chỉnh sửa/)).toBeVisible();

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

test('a member sees this device among the sessions and changes the number', async ({
  page,
  request,
}, info) => {
  const project = info.project.name;
  const [current, next] = [numberOf(project, 1), numberOf(project, 2)];
  await signUp(page, request, current, `e2e_so_${project}_${String(Date.now() % 100_000)}`);
  await expect(page).toHaveURL(/\/home$/);

  await page.goto('/settings');
  await page.getByRole('link', { name: 'Tài khoản' }).click();
  await expect(page.getByText(/\*\*\/\*\*\/1994/)).toBeVisible(); // the date of birth, masked
  await page.getByRole('link', { name: 'Phiên và thiết bị' }).click();
  await expect(page.getByText('Thiết bị này')).toBeVisible();
  await page.goBack();

  const before = await lastMessageTo(request, `+84${current}`);
  await page.getByRole('link', { name: 'Đổi số điện thoại' }).click();
  await page.getByLabel('Số di động mới').fill(`0${next}`);
  await page.getByRole('button', { name: 'Gửi mã xác minh' }).click();
  await page.getByLabel('Mã gửi tới số mới').fill(await codeSentTo(request, `+84${next}`));
  const old = await codeSentTo(request, `+84${current}`, before);
  await page.getByLabel('Mã gửi tới số hiện tại').fill(old);
  await page.getByRole('button', { name: 'Đổi số' }).click();
  await expect(page.getByText(/Đã đổi số điện thoại/)).toBeVisible();
  await page.getByRole('link', { name: 'Về Tài khoản' }).click();
  await expect(page.getByText(new RegExp(`${next.slice(-3)}$`))).toBeVisible();
});

test('a member edits the profile, opens the follow lists and chooses who sees what', async ({
  page,
  request,
}, info) => {
  const project = info.project.name;
  await signUp(page, request, numberOf(project, 3), `e2e_ho_so_${project}_${String(Date.now() % 100_000)}`);
  await expect(page).toHaveURL(/\/home$/);

  const tabs = page.getByRole('navigation', { name: 'Điều hướng chính' });
  await tabs.getByRole('link', { name: 'Hồ sơ' }).click();
  await page.getByRole('link', { name: 'Sửa hồ sơ' }).click();
  await expect(page).toHaveURL(/\/profile\/edit$/);
  await page.getByLabel('Giới thiệu').fill('Xem bóng từ mùa giải đầu tiên trên tivi');
  await page.getByLabel('Năm bắt đầu làm fan (tự khai)').fill('2003');
  await page.getByRole('button', { name: 'Lưu' }).click();
  await expect(page).toHaveURL(/\/profile$/);
  await expect(page.getByText('Xem bóng từ mùa giải đầu tiên trên tivi')).toBeVisible();
  await expect(page.getByText('Fan từ năm 2003 (tự khai)')).toBeVisible();

  await page.getByRole('link', { name: '0 người theo dõi' }).click();
  await expect(page.getByText('Chưa có ai.')).toBeVisible();
  await page.getByRole('link', { name: 'Đang theo dõi' }).click();
  await expect(page).toHaveURL(/\/following$/);

  await page.goto('/settings');
  await page.getByRole('link', { name: 'Quyền riêng tư', exact: true }).click();
  await page.getByLabel('Giới thiệu').selectOption('private');
  await page.getByRole('button', { name: 'Lưu' }).click();
  await expect(page.getByText('Đã lưu')).toBeVisible();
});
