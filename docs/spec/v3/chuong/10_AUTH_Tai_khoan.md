# 10. Tài khoản, đăng nhập và tuổi (AUTH)

## 10.1. Mục tiêu, phạm vi MVP, quyết định liên quan

Người dùng tạo tài khoản và đăng nhập bằng số di động Việt Nam kèm OTP. Hệ thống nhận mọi lứa tuổi (APR-002): người dưới 16 tuổi do cha mẹ đăng ký và đăng nhập bằng số của cha mẹ (chương 22). Chương này quản lý phiên trên nhiều thiết bị, và thu hồi quyền truy cập nhanh khi cần. Dữ liệu thu thập ở mức tối thiểu theo NĐ 147 Đ27 k3a: họ tên, ngày sinh, số điện thoại.

- **Quyết định áp dụng:** DEC-001, DEC-018 (APR-002, chi tiết ở 22), DEC-045, DEC-046, DEC-048, DEC-012 (phần kích hoạt xóa), DEC-022 (giới hạn beta).
- **Ngoài MVP:** đăng nhập Apple/Google [V1], OTP qua Zalo ZNS [V1].
- **Không bao giờ có:** mật khẩu, email đăng nhập, xác minh bằng ảnh giấy tờ.

## 10.2. Yêu cầu

| ID | Yêu cầu | Nguồn |
| --- | --- | --- |
| HM-AUTH-001 | Đăng ký và đăng nhập dùng chung một luồng: nhập số di động +84 → OTP. Số chưa có tài khoản thì tạo tài khoản `pending_verification` sau khi OTP đúng | §5.1, DEC-001 |
| HM-AUTH-002 | Chỉ nhận số di động Việt Nam theo chuẩn E.164 (+84, đầu số di động hợp lệ). Lưu `phone_e164` đã chuẩn hóa, duy nhất trong các tài khoản chưa bị xóa | DEC-001 |
| HM-AUTH-003 | Phản hồi khi bắt đầu OTP luôn đồng nhất, không tiết lộ số đã có tài khoản hay chưa (chống dò tài khoản) | §5.2 AUTH-02 |
| HM-AUTH-004 | OTP gồm `auth.otp.length = 6` chữ số, hết hạn sau `auth.otp.ttl_seconds = 300`, dùng một lần. Chỉ lưu hash (HMAC-SHA256 có pepper), không lưu bản rõ | §5.3, AC-AUTH-02 |
| HM-AUTH-005 | Giới hạn OTP: gửi lại sau `auth.otp.resend_cooldown_seconds = 60`; tối đa `auth.otp.max_sends_per_hour = 3` và `auth.otp.max_sends_per_day = 5` lần mỗi số; nhập sai `auth.otp.max_attempts = 5` lần thì challenge bị hủy. Thêm giới hạn theo IP và theo `installation_id` (03) | §5.3, DEC-001 |
| HM-AUTH-006 | Chống SMS pumping: chỉ gửi tới số +84; App Attest/Play Integrity là tín hiệu rủi ro (DEC-044); lưu lượng SMS vượt `auth.otp.sms_volume_alert_multiplier = 3` lần trung bình 7 ngày cùng giờ thì cảnh báo on-call và tự bật challenge bổ sung (chậm lại tăng dần) | DEC-001, R4 |
| HM-AUTH-007 | Gửi OTP qua SMS brandname loại CSKH/OTP, qua adapter `SmsSender` có 2 aggregator trong nước. Aggregator chính lỗi hoặc báo DLR thất bại thì lần gửi lại dùng aggregator dự phòng. Mẫu tin không dấu, nằm trong 1 đoạn: "Ma xac thuc {APP} cua ban la {code}. Het han sau 5 phut. Khong chia se ma nay." | DEC-001, R4 |
| HM-AUTH-008 | Không chặn IP nước ngoài ở luồng đăng nhập | DEC-001 |
| HM-AUTH-009 | Sau OTP đúng, tài khoản mới phải xong theo thứ tự: AUTH-08 (họ tên, ngày sinh) → AUTH-09 (đồng ý điều khoản; với người dưới 16 tuổi thay bằng AUTH-15 và AUTH-16 của phụ huynh, chương 22) → AUTH-03 (nickname), rồi mới chuyển `active`. Trước khi xong, token có scope `pending` chỉ gọi được các endpoint onboarding | §5.2, 01 §1.6.3 |
| HM-AUTH-010 | Họ tên và ngày sinh bắt buộc. Lưu mã hóa cấp trường. Không bao giờ trả cho người dùng khác. Admin chỉ thấy theo quyền ở 19_ADM | NĐ 147 Đ27 k3a, HM-AUTH-504 |
| HM-AUTH-011 | Access token ngắn hạn; refresh token xoay vòng; phát hiện dùng lại refresh token; thu hồi phiên | §5.3 |
| HM-AUTH-012 | Đăng xuất một thiết bị, các thiết bị khác, hoặc tất cả | §5.4, AC-AUTH-03 |
| HM-AUTH-013 | API riêng tư từ chối token hết hạn, bị thu hồi, hoặc của người dùng đang bị suspend. Ngoại lệ: token giới hạn ở HM-AUTH-204 | §5.4, AC-AUTH-04 |
| HM-AUTH-014 | Trạng thái tài khoản theo 10.4. Không API nào sửa trực tiếp `status` | §5.3, HM-AUTH-201 |
| HM-AUTH-015 | Đổi số điện thoại khi đang đăng nhập: OTP tới số mới, xác thực lại bằng OTP số cũ nếu còn dùng được; nếu không thì phải qua hỗ trợ (19_ADM). Thông báo Security tới mọi thiết bị | DEC-001 |
| HM-AUTH-016 | Số bị nhà mạng tái cấp: OTP đúng trên thiết bị chưa từng đăng nhập tài khoản đó, và tài khoản không hoạt động quá `auth.recycled_number.inactive_days = 90` (mới) ngày → hiện AUTH-13 "Đây có phải tài khoản của bạn?" kèm nickname và avatar | DEC-001 |
| HM-AUTH-201 | `restricted` và `suspended` là giá trị suy ra từ moderation action đang hiệu lực (suspend > restrict). Cột `status` chỉ lưu kết quả suy ra, được cập nhật trong cùng transaction với action | P-D1 |
| HM-AUTH-202 | Yêu cầu xóa đặt `deletion_scheduled_for`. Trong ân hạn: thu hồi các phiên khác, ẩn hồ sơ. Chỉ hủy được bằng thao tác hủy rõ ràng, quy trình ở 20_PRIV | P-D1, DEC-012 |
| HM-AUTH-203 | Access token mang claim `sid`. Middleware kiểm tra phiên còn hiệu lực qua cache `sess:{sid}` có invalidation chủ động, nên thu hồi có hiệu lực ≤ `auth.revocation.max_propagation_seconds = 60` | P-D1, DEC-045 |
| HM-AUTH-204 | Người bị suspend đăng nhập vẫn nhận token scope `limited.suspended`. Token này chỉ dùng được cho thông báo xử lý vi phạm, kháng nghị, xuất dữ liệu, yêu cầu xóa và đăng xuất | DEC-048 |
| HM-AUTH-501 | Ngày sinh nhập ở AUTH-08, trước mọi bước thu dữ liệu hồ sơ. Màn trung tính: không có giá trị mặc định, không nêu ngưỡng tuổi | P-C |
| HM-AUTH-502 | Server tính `age_band` theo 22.2 (`under_13`, `13_15`, `16_17`, `18_plus`), múi giờ Asia/Ho_Chi_Minh. Người sinh 29/02 tính sinh nhật là 01/03 ở năm không nhuận. Job chuyển nhóm hằng ngày thuộc 22 (HM-MINR-002) | 22, DEC-018 |
| HM-AUTH-503 | Không từ chối theo tuổi. Ngày sinh cho kết quả dưới 16 tuổi: tài khoản ở `pending_verification` tới khi phụ huynh hoàn tất luồng 22.3 (AUTH-15, AUTH-16); số điện thoại đã nhập ở AUTH-02 chính là số của phụ huynh hoặc được thay bằng số phụ huynh, tài khoản trẻ không giữ số riêng (HM-MINR-101) | 22 |
| HM-AUTH-505 | Người dùng không tự sửa ngày sinh. Sửa qua 19_ADM theo 22 (HM-MINR-003). Khi nhóm tuổi đổi do sửa ngày sinh, mọi phiên của người dùng bị thu hồi (`revoke_reason = age_band_changed`) để token và WebSocket mang nhóm tuổi mới. Nếu kết quả dưới 16 tuổi mà chưa có phụ huynh, tài khoản đặt `guardian_pending_lock = true` (chỉ đọc Cài đặt, Văn bản pháp lý, luồng 22.3) tới khi phụ huynh hoàn tất | 22 |
| HM-AUTH-506 | Nghi khai sai tuổi (báo cáo `suspected_age_misrepresentation`, 18_MODR) xử lý theo 22.9: `age_review_lock`, `auth.age_review.deadline_days = 14` ngày, không dùng ảnh giấy tờ | 22, DEC-047 |
| HM-AUTH-507 | Tài khoản review của Apple/Google: số +84 của doanh nghiệp, OTP tĩnh lưu dạng HMAC, không gửi SMS thật, mỗi lần đăng nhập ghi audit và cảnh báo, đổi mã mỗi lần nộp bản, luôn hoạt động | DEC-046 |
| HM-AUTH-508 | Trong closed beta, tài khoản mới chỉ được tạo với mã mời hợp lệ (`beta.invite_only = true`) và khi số người dùng hoạt động trong tháng còn dưới `beta.max_active_users = 500`. Hết chỗ thì hiện danh sách chờ | DEC-022 |

## 10.3. Quy tắc nghiệp vụ

1. **Luồng OTP:**
   1. `POST /auth/otp/start {phone, invite_code?}` → server chuẩn hóa số, kiểm tra giới hạn, tạo `otp_challenges`, gửi SMS, trả `{challenge_id, resend_after}`. Nếu số không hợp lệ, không phải +84, hoặc vượt giới hạn: vẫn trả cùng dạng phản hồi khi có thể; lỗi định dạng số trả `422 AUTH_PHONE_INVALID`.
   2. `POST /auth/otp/verify {challenge_id, code, installation_id, device_info}`. Đúng thì tạo hoặc tìm user, tạo phiên, trả cặp token và `next_step`. `next_step` nhận một trong các giá trị `dob`, `consents`, `nickname`, `confirm_owner`, `none`.
   3. Sai mã thì tăng `attempts`. Đủ 5 lần thì hủy challenge, trả `AUTH_OTP_INVALID` (sai, hết hạn hoặc đã dùng đều dùng chung mã này) hoặc `AUTH_OTP_LOCKED`.
2. **Token:**
   - Access token là JWT ký ES256, sống `auth.access_token.ttl_minutes = 15` phút, gồm claim `sub`, `sid`, `scope`, `age_band`.
   - Refresh token là chuỗi ngẫu nhiên 256 bit (server chỉ lưu hash), sống `auth.refresh_token.ttl_days = 30` ngày, trượt mỗi lần dùng, không quá `auth.session.absolute_ttl_days = 90` ngày kể từ lúc tạo phiên.
   - Hai request refresh đồng thời trong `auth.refresh.grace_seconds = 10` giây trả cùng cặp token mới (single-flight). Dùng lại refresh token cũ ngoài cửa sổ này thì thu hồi toàn bộ phiên của người dùng.
3. **Đăng nhập bằng số của phụ huynh** (22 HM-MINR-101): sau OTP đúng, nếu số điện thoại gắn với nhiều hồ sơ (tài khoản riêng của phụ huynh và các tài khoản con) thì hiện AUTH-17 để chọn hồ sơ; token mang `sub` và `age_band` của hồ sơ được chọn. Phiên của tài khoản con chỉ mở được bằng OTP tới số phụ huynh.
4. **Số phiên tối đa:** `auth.session.max_active = 10` phiên. Vượt thì phiên dùng ít gần đây nhất bị thu hồi.
5. **Đăng nhập trên thiết bị mới:** gửi thông báo `security.new_device_login` (17_NOTI).
6. **Scope token:**

   | Scope | Khi nào | Được gọi |
   | --- | --- | --- |
   | `pending` | Sau OTP, chưa xong onboarding | Các endpoint onboarding, `GET /legal/documents/current`, logout |
   | `user` | Tài khoản `active` hoặc `restricted` | Theo quyền từng endpoint. `restricted` bị chặn các lệnh ghi UGC theo 18_MODR |
   | `limited.suspended` | Tài khoản `suspended` | HM-AUTH-204 |
   | `limited.deletion` | Đang trong ân hạn xóa | Hủy yêu cầu xóa, xuất dữ liệu, logout |
   | `guardian` | Phiên phụ huynh mở bằng OTP tới số phụ huynh (22.4) | Chỉ nhóm `/guardian/*`, hết hạn sau `minr.guardian.session_minutes = 15` phút |

7. **Thu hồi phiên:**
   - Lý do thu hồi (`revoke_reason`): `logout`, `logout_others`, `logout_all`, `admin`, `suspend`, `deletion_request`, `refresh_reuse`, `phone_changed`, `owner_rejected`, `session_limit`, `age_band_changed`.
   - Khi thu hồi: phát event `session.revoked`, đóng WebSocket mã 4401 (4403 nếu do suspend), gỡ push token của phiên (17_NOTI).
8. **AUTH-13 (số tái cấp):**
   - "Đây là tài khoản của tôi": đăng nhập bình thường.
   - "Không phải tôi":
     - tách số khỏi tài khoản cũ: tài khoản cũ chuyển `suspended` với lý do `owner_unverified`, mọi phiên bị thu hồi, khôi phục qua 19_ADM;
     - tạo tài khoản mới cho người dùng hiện tại, đi luồng onboarding.
9. **Lưu thông tin:**
   - Họ tên lưu nguyên văn người dùng nhập (1–100 ký tự Unicode), không hiển thị cho ai khác.
   - Ngày sinh không hiển thị trong app; người dùng thấy ở AUTH-10 dưới dạng che (`**/**/1990`).
10. **Tài khoản `pending_verification`** không hoàn tất onboarding trong `auth.unverified_purge_hours = 72` giờ thì bị dọn (xóa cứng). Không có dữ liệu nào khác gắn vào tài khoản này.

## 10.4. Trạng thái

**Tài khoản (`users.status`)**

| Trạng thái | Ý nghĩa | Chuyển tiếp hợp lệ | Trigger | Tác dụng phụ |
| --- | --- | --- | --- | --- |
| `pending_verification` | Đã qua OTP, chưa xong onboarding | `active`; bị dọn | Xong AUTH-03; job dọn | audit `auth.activated`; event `user.registered` |
| `active` | Dùng đầy đủ | `restricted`, `suspended` | Moderation action có hiệu lực | — |
| `restricted` | Bị hạn chế ghi | `active`, `suspended` | Action `restrict` bắt đầu, hết hạn, bị thu hồi | Chặn lệnh ghi UGC theo 18_MODR |
| `suspended` | Tạm khóa | `active`, `deleted` | Action `suspend` bắt đầu, hết hạn, bị thu hồi; `owner_unverified` | Thu hồi mọi phiên; WebSocket đóng mã 4403; chỉ còn push nhóm Safety và Security; ẩn khỏi tìm kiếm |
| `deleted` | Đã xóa và pseudonymize | (kết thúc) | Job xóa (20_PRIV) | Giải phóng số điện thoại; giữ bộ dữ liệu pháp lý |

- Cột phủ `deletion_scheduled_for` khác NULL nghĩa là đang trong ân hạn xóa.
- Cột phủ `age_review_lock` (boolean) đánh dấu khóa xem xét tuổi.

Chuyển tiếp không hợp lệ (ví dụ `deleted` → `active`) trả `409 STATE_TRANSITION_INVALID` và ghi audit `denied`.

**Phiên và refresh token**

| Thực thể | Trạng thái | Chuyển tiếp | Trigger | Tác dụng phụ |
| --- | --- | --- | --- | --- |
| Phiên | `active` | `revoked`, `expired` | Lý do ở 10.3 mục 6; hết `absolute_ttl` | audit `auth.session_revoked`; event `session.revoked` |
| Refresh token | `issued` | `rotated` | Dùng một lần để lấy cặp mới | Bản ghi mới có `replaced_by` |
| Refresh token | `rotated` | (kết thúc) | Dùng lại ngoài cửa sổ ân hạn | Thu hồi toàn bộ phiên; audit `auth.refresh_reuse_detected`; thông báo Security |

**OTP challenge:** `pending` → `verified` | `expired` | `locked` (sai đủ số lần) | `superseded` (đã gửi mã mới). Chỉ challenge `pending` và còn hạn mới verify được.

## 10.5. Màn hình

| ID | Mục đích | Thành phần chính | Trạng thái đặc biệt | API |
| --- | --- | --- | --- | --- |
| AUTH-01 | Welcome | Wordmark, một câu giới thiệu, nút "Bắt đầu", link Điều khoản, Quyền riêng tư, Tiêu chuẩn cộng đồng; dòng "Ứng dụng cộng đồng người hâm mộ, không liên kết với Manchester United" | — | — |
| AUTH-02 | Nhập số điện thoại | Ô số với tiền tố +84 cố định, ô mã mời (chỉ khi beta), nút "Nhận mã" | Lỗi định dạng ngay dưới ô; danh sách chờ khi beta hết chỗ | `POST /auth/otp/start` |
| AUTH-05 | Nhập OTP | 6 ô số, tự điền từ SMS (Android SMS Retriever, iOS one-time-code), đếm ngược gửi lại 60 giây, "Đổi số" | Sai: "Mã không đúng, bạn còn {n} lần"; hết hạn; bị khóa | `POST /auth/otp/verify`, `/auth/otp/resend` |
| AUTH-08 | Họ tên và ngày sinh | Ô họ tên; chọn ngày sinh không có mặc định; dòng giải thích "Thông tin bắt buộc theo quy định, không hiển thị với người khác" | Dưới 16 tuổi: chuyển sang AUTH-15 (22.3) | `POST /me/onboarding/identity` |
| AUTH-09 | Đồng ý điều khoản | Checkbox chưa tick sẵn cho Điều khoản dịch vụ và Tiêu chuẩn cộng đồng (bắt buộc); xác nhận đã đọc Chính sách quyền riêng tư; công tắc riêng "Cho phép phân tích để cải thiện sản phẩm", mặc định tắt | Văn bản có version (20_PRIV) | `PUT /me/consents/{type}` |
| AUTH-03 | Chọn nickname | Ô nickname, kiểm tra trùng trực tiếp; avatar chọn từ bộ có sẵn (hoặc tải ảnh khi `feature.comm.media_image.enabled`) | Trùng hoặc bị cấm: gợi ý 3 tên khác | `GET /nicknames/availability`, `PATCH /me` (11_PROF) |
| AUTH-10 | Tài khoản | Số điện thoại (che giữa), ngày sinh (che), Đổi số điện thoại, Phiên và thiết bị, Xuất dữ liệu, Xóa tài khoản, Đăng xuất | — | `GET /me/account` |
| AUTH-11 | Phiên và thiết bị | Danh sách phiên (tên thiết bị, nền tảng, lần cuối hoạt động, "Thiết bị này"), Đăng xuất từng phiên, "Đăng xuất các thiết bị khác" | Xác nhận trước khi đăng xuất | `GET /me/sessions`, `DELETE /me/sessions/{id}`, `DELETE /me/sessions?scope=others\|all` |
| AUTH-12 | Xóa tài khoản | Hậu quả, thời hạn ân hạn 14 ngày, dữ liệu bị giữ theo luật, xác nhận lại bằng OTP | Đang trong ân hạn: nút "Hủy yêu cầu xóa" | `POST /me/deletion-request` (20_PRIV) |
| AUTH-13 | Xác nhận chủ tài khoản | Nickname và avatar của tài khoản gắn với số; "Đây là tài khoản của tôi" / "Không phải tôi" | — | `POST /auth/owner-confirmation` |
| AUTH-14 | Đổi số điện thoại | Số mới → OTP số mới → OTP số cũ (nếu có) | Số mới đã thuộc tài khoản khác: thông điệp chung, không tiết lộ | `POST /me/phone-change`, `/me/phone-change/verify` |

Bản đầy đủ của từng màn ở P-E (AUTH-xx). Các màn AUTH-04, AUTH-06, AUTH-07 bị bỏ.

## 10.6. API

Prefix `/api/v1`. Quy ước envelope, lỗi, idempotency và rate limit theo 03.

| Method, path | Quyền | Request chính | Response chính | Lỗi riêng | Idem | RL |
| --- | --- | --- | --- | --- | --- | --- |
| POST /auth/otp/start | anon | `phone`, `invite_code?`, `installation_id`, `attestation?` | `challenge_id`, `resend_after_seconds` | `AUTH_PHONE_INVALID`, `AUTH_BETA_FULL`, `AUTH_INVITE_INVALID`, `RATE_LIMITED` | IK | otp |
| POST /auth/otp/resend | anon | `challenge_id` | như trên | `AUTH_OTP_RESEND_TOO_SOON`, `RATE_LIMITED` | IK | otp |
| POST /auth/otp/verify | anon | `challenge_id`, `code`, `installation_id`, `device {platform, model, os_version, app_version}` | `access_token`, `refresh_token`, `expires_in`, `next_step`, `user {id, status}` | `AUTH_OTP_INVALID`, `AUTH_OTP_LOCKED`, `AUTH_AGE_LOCKED` | nat | auth |
| POST /auth/refresh | anon (refresh token) | `refresh_token` | cặp token mới | `AUTH_REFRESH_INVALID`, `AUTH_SESSION_REVOKED` | nat | auth |
| POST /auth/logout | user, pend, lim | — | 204 | — | nat | — |
| POST /auth/owner-confirmation | pend | `decision: mine\|not_mine` | `next_step` | `STATE_TRANSITION_INVALID` | IK | auth |
| POST /me/onboarding/identity | pend | `full_name`, `birth_date` | `next_step` (`guardian` khi dưới 16 tuổi, xem 22.12) | `VALIDATION_FAILED` | IK | auth |
| GET /me/account | user, lim | — | số điện thoại che, ngày sinh che, trạng thái, `deletion_scheduled_for` | — | — | read |
| GET /me/sessions; DELETE /me/sessions/{id}; DELETE /me/sessions?scope=others\|all | user | — | danh sách phiên; 204 | `NOT_FOUND` | nat | soc |
| POST /me/phone-change; POST /me/phone-change/verify | user | `new_phone`; `challenge_ids`, `codes` | 204 | `AUTH_PHONE_INVALID`, `AUTH_OTP_INVALID` | IK | otp |
| GET /app/version-policy | anon | `platform`, `app_version` | `min_supported`, `latest`, `force_update` | — | — | read |

Endpoint xóa tài khoản, xuất dữ liệu và đồng ý thuộc 20_PRIV. Hồ sơ và nickname thuộc 11_PROF.

## 10.7. Dữ liệu

DDL đầy đủ ở P-G. Quy ước chung (UUIDv7, `timestamptz`, cột audit) theo 03.

| Bảng | Cột chính | Ràng buộc, index | Lưu giữ |
| --- | --- | --- | --- |
| `users` | `id`, `phone_e164`, `full_name_enc`, `birth_date_enc`, `age_band` CHECK IN ('unknown','under_13','13_15','16_17','18_plus'), `login_guardian_id` (22), `age_band_source`, `status`, `age_review_lock`, `deletion_requested_at`, `deletion_scheduled_for`, `pseudonymized_at`, `last_active_at`, `created_at` | `uq_users_phone` trên `phone_e164` WHERE `status <> 'deleted'`; mã hóa cột bằng khóa trong KMS | Theo 20_PRIV |
| `otp_challenges` | `id`, `phone_hash`, `purpose` (`login`, `phone_change_new`, `phone_change_old`, `reauth`), `code_hmac`, `attempts`, `status`, `sent_via`, `provider_message_id`, `expires_at`, `installation_id`, `ip_hash` | Index (`phone_hash`, `created_at`) cho giới hạn gửi | Xóa sau 24 giờ; số đếm giới hạn ở Redis |
| `sessions` | `id` (= `sid`), `user_id`, `installation_id`, `platform`, `device_model`, `app_version`, `created_at`, `last_seen_at`, `absolute_expires_at`, `revoked_at`, `revoke_reason`, `scope` | Index (`user_id`, `revoked_at`) | Giữ 24 tháng trong bộ dữ liệu pháp lý (thời gian đăng nhập, IP), xem 20_PRIV |
| `refresh_tokens` | `id`, `session_id`, `token_hash`, `family_id`, `replaced_by`, `used_at`, `expires_at` | Unique `token_hash` | Xóa 30 ngày sau khi phiên kết thúc |
| `login_events` | `user_id`, `session_id`, `event` (`login`, `logout`, `refresh_reuse`), `ip`, `occurred_at` | Bảng thuộc bộ dữ liệu pháp lý | 24 tháng |
| `beta_invites` | `code_hash`, `max_uses`, `used_count`, `expires_at`, `created_by` | Unique `code_hash` | Xóa sau beta |

`user_devices` (push token) thuộc 17_NOTI. `user_profiles` thuộc 11_PROF.

## 10.8. Sự kiện miền, thông báo, analytics

- **Sự kiện miền (outbox):** `user.registered`, `user.activated`, `session.created` (kèm `new_installation`), `session.revoked`, `user.phone_changed`, `user.status_changed`.
- **Thông báo (17_NOTI):** `security.new_device_login`, `security.sessions_revoked` (phiên bị thu hồi không do chính người dùng: staff, refresh reuse, số tái cấp), `security.phone_changed`, `security.deletion_requested`.
- **Analytics (21_ANL, chỉ khi có đồng ý):** `signup_started`, `otp_requested`, `otp_verified`, `age_gate_completed`, `consents_completed`, `signup_completed`, `login_completed`, `logout`.

## 10.9. Cấu hình

| Key | Giá trị | Khoảng cho phép |
| --- | --- | --- |
| `auth.otp.length` | 6 | 6 |
| `auth.otp.ttl_seconds` | 300 | 120–600 |
| `auth.otp.resend_cooldown_seconds` | 60 | 30–120 |
| `auth.otp.max_sends_per_hour` | 3 | 1–5 |
| `auth.otp.max_sends_per_day` | 5 | 3–10 |
| `auth.otp.max_attempts` | 5 | 3–10 |
| `auth.otp.sms_volume_alert_multiplier` | 3 | 2–10 |
| `auth.access_token.ttl_minutes` | 15 | 5–30 |
| `auth.refresh_token.ttl_days` | 30 | 7–60 |
| `auth.session.absolute_ttl_days` | 90 | 30–180 |
| `auth.session.max_active` | 10 | 3–20 |
| `auth.refresh.grace_seconds` | 10 | 0–30 |
| `auth.revocation.max_propagation_seconds` | 60 | 10–60 |
| `auth.age_review.deadline_days` | 14 | 7–30 |
| `auth.dob.age_up_corrections_max` | 1 | 0–1 |
| `auth.unverified_purge_hours` | 72 | 24–168 |
| `auth.recycled_number.inactive_days` (mới) | 90 | 30–365 |
| `beta.invite_only` (mới) | true | true/false |
| `beta.max_active_users` (mới) | 500 | 0–900 |

## 10.10. Bảo mật, quyền riêng tư, chống lạm dụng

- **Chống dò tài khoản:** OTP start trả cùng dạng phản hồi, thời gian phản hồi tương đương.
- **Brute force:** khóa challenge sau 5 lần sai; đặt giới hạn theo số, IP và `installation_id`; tăng thời gian chờ dần khi có tín hiệu rủi ro.
- **Token:**
  - mobile lưu bằng `flutter_secure_storage` (Keychain, Keystore);
  - không ghi token vào log;
  - access token không chứa dữ liệu cá nhân ngoài `sub` và `age_band`.
- **Dữ liệu định danh:**
  - họ tên và ngày sinh mã hóa cấp trường;
  - log và analytics không chứa số điện thoại thô (chỉ HMAC);
  - SMS không chứa dữ liệu cá nhân.
- **Tài khoản review store:** không gửi SMS thật, có cảnh báo mỗi lần đăng nhập. Mã tĩnh chỉ có tác dụng với đúng số của tài khoản review.
- **Truyền thông tin:** số điện thoại gửi tới aggregator SMS (trong nước) được ghi trong sổ xử lý dữ liệu (20_PRIV).

## 10.11. Acceptance criteria và test case

| AC | Given / When / Then |
| --- | --- |
| AC-AUTH-01 | Given một số +84 hợp lệ chưa có tài khoản, When nhập OTP đúng rồi hoàn tất họ tên, ngày sinh (từ 16 tuổi), đồng ý điều khoản và nickname hợp lệ, Then tài khoản chuyển `active`, có một phiên, và dữ liệu sai ở bất kỳ bước nào hiện lỗi ngay cạnh trường |
| AC-AUTH-02 | Given một OTP đã quá 300 giây, hoặc đã dùng, hoặc đã bị thay bằng mã mới, When verify, Then bị từ chối với `AUTH_OTP_INVALID`. Given gửi lại trước 60 giây hoặc quá 3 lần/giờ, Then `AUTH_OTP_RESEND_TOO_SOON`/`RATE_LIMITED` |
| AC-AUTH-03 | Given người dùng có 3 phiên, When đăng xuất "các thiết bị khác", Then 2 phiên kia bị thu hồi và mọi request của chúng bị từ chối trong ≤ 60 giây; When đăng xuất "tất cả", Then cả phiên hiện tại cũng bị thu hồi |
| AC-AUTH-04 | Given token hết hạn, token của phiên bị thu hồi, hoặc người dùng bị suspend, When gọi API riêng tư, Then trả 401/403. Ngoại lệ: token `limited.suspended` gọi được đúng các endpoint ở HM-AUTH-204 |
| AC-AUTH-05 | Given người dùng A, When gọi API đọc hoặc sửa dữ liệu tài khoản của người dùng B (`/me/*` bằng token A không truy cập được B; endpoint admin không mở cho user), Then bị từ chối và không lộ dữ liệu |
| AC-AUTH-11 | Given ngày sinh cho kết quả 15 tuổi 364 ngày (giờ Việt Nam), When gửi AUTH-08, Then `next_step = guardian` và tài khoản chỉ hoạt động sau luồng 22.3. Given đúng ngày tròn 16 tuổi, Then người dùng tự hoàn tất đăng ký |
| AC-AUTH-12 | Given hai request refresh gửi đồng thời trong 10 giây, Then cả hai nhận cùng cặp token mới. Given dùng lại refresh token cũ sau đó, Then toàn bộ phiên bị thu hồi và có thông báo Security |
| AC-AUTH-13 | Given số A thuộc tài khoản không hoạt động 120 ngày, When một thiết bị mới đăng nhập bằng số A, Then hiện AUTH-13. When chọn "Không phải tôi", Then tài khoản cũ bị suspend với lý do `owner_unverified`, không còn phiên, và tài khoản mới được tạo |
| AC-AUTH-14 | Given closed beta có 500 người dùng hoạt động trong tháng, When số mới bắt đầu đăng ký với mã mời hợp lệ, Then nhận `AUTH_BETA_FULL` và vào danh sách chờ |
| AC-AUTH-15 | Given tài khoản review store, When đăng nhập bằng mã tĩnh, Then không có SMS nào được gửi, có audit `auth.review_account_login` và cảnh báo tới on-call |
| AC-AUTH-16 | Given request OTP start từ IP nước ngoài với số +84 hợp lệ, Then được xử lý như request trong nước |

| TC | Kiểm tra | AC/HM |
| --- | --- | --- |
| TC-AUTH-001 | Số không hợp lệ (+1…, 0912 thiếu số, đầu số cố định) → `AUTH_PHONE_INVALID`; số có khoảng trắng hoặc dấu chấm được chuẩn hóa đúng | HM-AUTH-002 |
| TC-AUTH-002 | Phản hồi OTP start cho số có tài khoản và chưa có tài khoản giống hệt nhau (body, status, độ lệch thời gian < 50 ms ở p50) | HM-AUTH-003 |
| TC-AUTH-003 | Nhập sai 5 lần → `AUTH_OTP_LOCKED`; challenge mới vẫn chịu giới hạn theo ngày | AC-AUTH-02 |
| TC-AUTH-004 | Đồng hồ được điều khiển (Clock inject): OTP tại giây 299 hợp lệ, tại giây 301 hết hạn | AC-AUTH-02 |
| TC-AUTH-005 | Aggregator chính trả lỗi → lần gửi lại đi qua aggregator dự phòng; DLR thất bại được ghi `sent_via` | HM-AUTH-007 |
| TC-AUTH-006 | Token scope `pending` gọi `POST /posts` → 403 | HM-AUTH-009 |
| TC-AUTH-007 | Ngày sinh 29/02/2010, kiểm tra tại 28/02/2026 (`13_15`, cần phụ huynh) và 01/03/2026 (`16_17`, tự đăng ký) | HM-AUTH-502 |
| TC-AUTH-008 | Suspend người dùng đang mở WebSocket → socket đóng mã 4403 trong ≤ 60 giây; request REST tiếp theo bị 403 | AC-AUTH-04 |
| TC-AUTH-009 | Tạo phiên thứ 11 → phiên ít dùng gần đây nhất bị thu hồi với `revoke_reason = session_limit` | 10.3 mục 3 |
| TC-AUTH-010 | Tấn công bơm SMS: 1.000 số khác nhau từ 1 `installation_id` → bị chặn sau giới hạn thiết bị; cảnh báo lưu lượng được bật | HM-AUTH-006 |
| TC-AUTH-011 | Đổi số: số mới đã thuộc tài khoản khác → thông điệp chung, không tạo thay đổi; thành công → mọi phiên khác bị thu hồi, có thông báo Security | HM-AUTH-015 |
| TC-AUTH-012 | Tài khoản pending quá 72 giờ bị dọn, không còn dữ liệu nào tham chiếu | 10.3 mục 9 |
| TC-AUTH-013 | Log ứng dụng và trace không chứa số điện thoại thô, OTP, token | 10.10 |

## 10.12. Giả định, ngoài MVP, yêu cầu tới chương khác

- **Giả định:**
  - ASM-200: aggregator SMS trả DLR trong ≤ 60 giây cho đa số tin. Nếu sai, cần đổi cách tính "lỗi gửi" sang hết thời gian chờ.
  - ASM-201: đầu số di động Việt Nam lấy từ danh sách cấu hình `auth.phone.vn_mobile_prefixes` (mới). Admin cập nhật khi nhà mạng thêm đầu số.
- **Ngoài MVP:** đăng nhập Apple/Google [V1]; ZNS OTP [V1]; đăng nhập trên web [ngoài phạm vi].
- **Yêu cầu tới chương khác:**
  - 03: mã lỗi trong 10.6; mã đóng WebSocket 4401/4403; scope token.
  - 11_PROF: endpoint `GET /nicknames/availability`.
  - 17_NOTI: các loại `security.*` (tên theo catalog 17.3.1).
  - 19_ADM: màn hỗ trợ khôi phục tài khoản (`owner_unverified`), sửa ngày sinh, quản lý mã mời beta.
  - 20_PRIV: AUTH-09, xóa tài khoản, bộ dữ liệu pháp lý `sessions`/`login_events`.

## 10.13. Ghi đè phụ lục

| Phụ lục | Mục | Bị thay thế | Quy định v3.0 |
| --- | --- | --- | --- |
| P-C | C.1–C.3 | Phương án 13+/16+/18+, gói bảo vệ 16–17 | Mọi lứa tuổi (APR-002); quy tắc ở chương 22 |
| P-C | HM-AUTH-502 | `age_band` chỉ gồm 16_17 và 18_plus | Bốn nhóm tuổi và job chuyển nhóm ở 22.2 |
| P-D1 | D.1 | "xác minh OTP hoặc social login"; giải phóng email/phone | Chỉ OTP số di động; không có email |
| P-D1 | D.2 | Trigger "reset mật khẩu" | Không có mật khẩu; thêm lý do `phone_changed`, `owner_rejected`, `session_limit` |
| P-E | AUTH-02, AUTH-04, AUTH-06, AUTH-07 | Đăng ký bằng email hoặc số, mật khẩu, quên mật khẩu | AUTH-02 là bước nhập số chung cho đăng ký và đăng nhập; bỏ AUTH-04/06/07 |
| P-E | AUTH-01 | Nút Apple/Google | Bỏ ở MVP |
| P-F | F.7 | `POST /auth/social/{provider}`, `/auth/password/*`, `PUT /me/password` | Bỏ ở MVP; thêm các endpoint ở 10.6 |
| P-G | `users` | `email_normalized`, `password_hash`, `uq_users_email`, `age_band` có `16_17` | Bỏ các cột email và mật khẩu; `age_band` theo 22.13 |
| P-B | `auth.min_age_years` | 16 | Bỏ; thay bằng `minr.age.*` (22.14) |
| P-B | `auth.age_gate.retry_lock_hours` | 24 | Bỏ (không từ chối theo tuổi) |
| P-J | J.4, J.7 | Xác minh tuổi "Mức 2" cho 16–17 | Không dùng; nghi khai sai tuổi theo 22.9 |
| §5.2 (v2.0) | AUTH-02 | "email hoặc số điện thoại", "mật khẩu nếu dùng password" | Chỉ số di động + OTP |
| §5.3 (v2.0) | | "Password hash Argon2id/bcrypt", "reset password" | Không áp dụng |
