# DEC-067 — Slice 03: admin nền (nhân sự, WebAuthn, phân quyền, duyệt hai người, cấu hình, audit)

| Trường | Nội dung |
| --- | --- |
| ID | DEC-067 |
| Trạng thái | Decided (27/11/2026, theo APR-003). Bản 1, chờ lượt phản biện độc lập trước khi viết code |
| Câu hỏi | Slice 03 (31 §31.6) dựng admin nền: nhân sự, MFA, phân quyền, xem audit, cấu hình và flag có duyệt hai người. Điều kiện ra: từng vai trò pass ma trận quyền. Chương 19 để ngỏ cách dựng BFF, thư viện WebAuthn, nơi lưu khoảng cho phép của tham số, kênh gửi lời mời, nơi giữ gốc băm audit. Repo chưa có web. |
| Bối cảnh | (1) Repo chưa có `web/`, `packages/api-client-ts/` dù ADR-007 và 31 §31.1 đã định. (2) `registry.yaml` không có khoảng cho phép, lớp duyệt và nhóm key; 40 nói khoảng nằm ở bảng cấu hình của chương sở hữu (19.12 yêu cầu 40 thêm `change_approval`, `group`). (3) Chưa có dịch vụ email và object storage cục bộ. (4) `audit_logs`, `audit_seals`, `config_entries` có từ slice 00; chưa có job niêm phong. |
| Phương án | Theo từng mục ở phần Quyết định |
| Khuyến nghị mặc định | Như phần Quyết định |
| BLOCKER / NON-BLOCKER | NON-BLOCKER |
| Chặn gì | HM-ADM-201, 501–506, 511, 513, 514 và phần nền của 507; AC-ADM-01…04, 11…22, 26…29, 33…36 với các phần dời đi ở mục 1 |
| Owner | Tech Lead; Safety Lead xem mục 3, 5, 6 |
| Hạn | Slice 03 |
| Quyết định · Ngày · Người quyết định · APR | Như dưới, 27/11/2026, agent theo APR-003 |

## Quyết định

1. **Phạm vi và ba phần.** Slice 03 làm ba phần, mỗi phần có điểm kiểm riêng:
   - **03a Danh tính.** Migration các bảng 19.7 trừ `legal_metric_snapshots`; seed `role_permissions`; lệnh `hangmu-admin bootstrap` (S13); lời mời và kích hoạt (S9); đăng nhập WebAuthn (S2); phiên idle, tối đa, step-up (S4–S6); khóa sau nhiều lần sai (S7); quyền tra mỗi request có cache và thu hồi (S8); allowlist (S3); `GET /admin/me`; khung web, BFF, ADM-01. AC-ADM-03, 04, 11, 12, 13, 14.
   - **03b Nhân sự.** Bảng `approvals` và luật A1–A7; mời, cấp và thu hồi vai trò, vô hiệu hóa, bật lại, reset khóa; ít nhất 2 SA (S12); rà soát quyền (S11); break-glass (S14); job nhân sự không hoạt động (S10); khóa của chính mình; ADM-10. AC-ADM-16, 17, 21, 22, 33, 35.
   - **03c Cấu hình và audit.** ADM-08: khoảng, lớp và nhóm (C1–C3), version (C4), validator (C5, C6), áp và hoàn tác (C8, C9), kill switch (C10), danh sách (C11); ADM-09: tra audit theo phạm vi vai trò, `audit.viewed`, xuất CSV, niêm phong theo giờ và job xác minh; khung ADM-02 với các khối đã có dữ liệu; mã lỗi `ADM_*`; ma trận TC-ADM-001 trên mọi endpoint admin đã có. AC-ADM-01, 02, 15, 18, 19, 20, 26, 27, 28, 34, 36.
   - Dời đi: ngưỡng pháp lý và trần beta (AC-ADM-23…25, HM-ADM-508) theo dữ liệu analytics ở slice 16; hỗ trợ tài khoản, bật xem PII, phụ huynh, xem xét tuổi (AC-ADM-30, 31, 41…46, 51; HM-ADM-507 phần bật xem, 512, 518…521) theo slice 05, 07, 17; kết quả trận (AC-ADM-37…40) ở slice 08; phòng (AC-ADM-32) ở slice 12; COI (AC-ADM-29) có khung kiểm ở 03a, test đủ khi slice 05 có lệnh nhắm người dùng.
2. **Web.**
   - `web/` là một dự án Next.js 16 App Router (ADR-007): TypeScript strict, `noUncheckedIndexedAccess`, TanStack Query, react-hook-form, next-intl (chuỗi tiếng Việt), Vitest, Playwright.
   - `packages/api-client-ts/` do Orval sinh từ `contracts/openapi/hangmu.v1.yaml`: client, hook, schema Zod; cấm gọi `/api` bằng tay. `hangmu-dev gen` sinh cả client Dart và TS; `just check` thêm bước web: lint, typecheck, test.
   - pnpm workspace ở gốc repo (`web`, `packages/api-client-ts`), lockfile bắt buộc.
   - Trang công khai (landing, văn bản pháp lý) làm ở slice 07 trong cùng dự án, nhóm route riêng, chạy deployment riêng; deployment admin trả 404 cho mọi route công khai và ngược lại.
3. **BFF và phiên.**
   - Backend giữ `staff_sessions`. Token phiên là 32 byte ngẫu nhiên; DB chỉ lưu SHA-256 của token.
   - Trình duyệt chỉ nói chuyện với BFF (route handler của Next.js). BFF giữ token trong cookie `__Host-hm_adm` (HttpOnly, Secure, SameSite=Strict, Path=/), mã hóa AES-256-GCM bằng khóa của BFF (Key Vault ở staging, production; tệp env cục bộ). Không token, không PII trong localStorage (S4).
   - BFF gọi `/api/v1/admin/*` với `Authorization: Staff <token>` và IP client lấy từ ingress. Backend chỉ tin IP client khi request mang khóa nội bộ của BFF (`X-Hm-Bff-Key`, Key Vault); thiếu khóa thì coi là ngoài allowlist.
   - CSRF: BFF đặt cookie `__Host-hm_csrf` và đòi header `X-CSRF-Token` trùng giá trị cho mọi lệnh ghi, cùng kiểm `Origin` (S4).
   - Allowlist (S3) kiểm ở ingress; backend kiểm lại `adm.network.allowlist` (phòng thủ nhiều lớp), ngoài danh sách trả 404 như ingress.
4. **WebAuthn.**
   - Backend dùng `webauthn` (py_webauthn, BSD-3); web dùng `@simplewebauthn/browser` (MIT).
   - Đăng ký: `authenticatorAttachment = cross-platform`, `residentKey = required`, `userVerification = required`, attestation `none`; lưu `aaguid` để rà soát. Đăng nhập dùng khóa có sẵn trên thiết bị (discoverable), không cần nhập email.
   - RP ID là tên miền admin của từng môi trường; origin kiểm chính xác. Challenge một lần, hạn ngắn, lưu phía server.
   - E2E dùng authenticator ảo qua CDP của Playwright (TC-ADM-003).
5. **Ma trận quyền.**
   - `role_permissions` seed bằng migration đúng ma trận 19.3.2, gồm cả quyền của slice sau, để TC-ADM-001 sinh từ một nguồn.
   - Ô có điều kiện lưu ở `condition` (jsonb), ví dụ: nhóm key được đề xuất hay duyệt (`config.*`); "chỉ vô hiệu hóa" (CO, `staff.manage`); luật người duyệt (a). Service của slice sở hữu kiểm điều kiện.
   - Quyền tra từ DB mỗi request, cache `cache.staff_permissions.ttl_seconds`, xóa cache khi đổi vai trò (S8).
   - Đổi bảng này chỉ qua CR và migration (HM-ADM-201).
6. **Bootstrap và break-glass.**
   - `hangmu-admin bootstrap` chạy khi `staff_users` rỗng. Lệnh tạo 2 lời mời `super_admin` và tài khoản break-glass. In link và mã kích hoạt một lần ra terminal; audit `staff.bootstrap`.
   - Tài khoản break-glass được đăng ký khóa ngay trong buổi bootstrap, có người giám sát, rồi chuyển `sealed`. Khóa cất niêm phong (S14).
   - Hai `super_admin` đầu tiên cấp vai trò cho nhau: chưa có nhân sự nào khác, và không ai tự cấp vai trò cho mình (CHECK `granted_by <> staff_id`). Vai trò của tài khoản break-glass do `super_admin` thứ nhất cấp.
7. **Gửi lời mời.**
   - Mọi email đi qua interface `StaffMailer`. Môi trường dev và CI dùng test sink (`tools/test_sinks`).
   - Staging và production gửi qua SMTP relay của hệ thống email công việc của Hang MU. Đó là hạ tầng nội bộ, không phải nhà cung cấp mới: ASM-405.
   - Mã kích hoạt không đi qua email: người mời đọc trực tiếp cho người được mời (S9).
8. **Khoảng cho phép, lớp duyệt, nhóm key.**
   - Lớp duyệt và nhóm key suy ra bằng code từ tiền tố theo C2, C3, có test cho từng quy tắc.
   - Khoảng cho phép lấy từ bảng cấu hình của chương sở hữu bằng công cụ trong `tools/trace`, ghi vào `docs/config/registry.ranges.yaml`. CI kiểm tệp sinh khớp spec. Khoảng chỉ nêu trong văn bản (ví dụ cận trên `minr.playtime.*` của TC-ADM-034) ghi tay trong mục `manual` của tệp, kèm nguồn.
   - Khoảng mặc định theo kiểu:
     - key `bool`: hai giá trị;
     - key có một giá trị cố định ở MVP (C5): đúng giá trị đó.
   - Key không có khoảng ở đâu cả thì ADM-08 không đổi được: 422 `ADM_CONFIG_OUT_OF_RANGE`, chi tiết "chưa có khoảng". Muốn đổi thì qua CR (DEC-031). Cách này giữ nguyên tắc "ngoài khoảng cần CR".
9. **Kill switch.**
   - Năm key `ops.*` của 03 §3.7 là kill switch, lớp `kill_switch`. Tên quyền rút gọn trong 19.3.2 ánh xạ về key: `ops.kill.chat_send` là `ops.chat.send.enabled`, `ops.kill.upload` là `ops.media.upload.enabled`.
   - Dừng: một người có `ops.kill.stop`. Chạy lại: chỉ SA, lý do bắt buộc. Có audit và `config_changes`; hiệu lực trong `config.refresh_interval_seconds`.
10. **Niêm phong audit.**
    - Job mỗi giờ tính gốc băm của các `row_hash` trong giờ trước, nối với gốc giờ trước (`prev_root_hash`), ghi `audit_seals` và đối tượng vào kho `audit-seals`.
    - Kho đi qua interface `ObjectStore`: dev và CI dùng thư mục cục bộ; staging và production dùng S3 tương thích có Object Lock tại Việt Nam (03 §3.9). Phần hạ tầng làm ở slice 18.
    - Job xác minh mỗi ngày đặt `mismatch` và ghi audit `audit.seal_verification_failed` khi lệch (AC-ADM-27).
11. **Dashboard ADM-02 ở slice 03** chỉ có các khối đã có dữ liệu: approval chờ, nhân sự chỉ có 1 khóa, rà soát quyền quá hạn, break-glass đang mở, kill switch đang dừng. Khối của module khác đến cùng slice của module đó; không có ô giữ chỗ (P-E §E.1).
12. **Mã lỗi, rate limit, NFR.**
    - Thêm các mã `ADM_*` của 19.6 vào registry lỗi.
    - Lớp rate limit `adm` dùng `ratelimit.admin.per_minute` cho mỗi nhân sự.
    - Mọi operation admin khai `x-nfr-class: c4` (lớp c4 admin của 03 §3.12).
    - Mọi lệnh ghi bắt buộc `Idempotency-Key` và `reason_code` (thiếu thì 422 `ADM_REASON_REQUIRED`), ghi audit trong cùng transaction (HM-ADM-503).
13. **Bổ sung DDL so với 19.7** (migration 0015):
    - `staff_sessions.token_hash`: DB không bao giờ giữ token dùng được (mục 3).
    - `staff_webauthn_challenges`: challenge một lần, kèm mục đích (`sign_in`, `step_up`, `register`) và hạn (mục 4).
    - `staff_login_failures`: lần đăng nhập sai theo credential và IP, phục vụ S7.
    - `staff_invites.cancelled_at`: lời mời bị hủy sau 5 lần nhập sai mã (S9).
    - `staff_invites.approval_id` cho phép trống, chỉ với lời mời do `hangmu-admin bootstrap` tạo khi chưa có nhân sự nào để đề xuất hay duyệt (S13).
    - `legal_metric_snapshots` làm ở slice 16, cùng dữ liệu của nó.
14. **Kích hoạt.**
    - Thêm `POST /admin/staff/activations/options`: trả lời nhắc đăng ký khóa cho lời mời còn hạn. 19.6 chỉ ghi lệnh kích hoạt, nhưng challenge đăng ký phải có trước đó.
    - Lệnh kích hoạt dùng idempotency tự nhiên thay cho `Idempotency-Key`. Lời mời chỉ dùng được một lần, nên gửi lại sau khi thành công nhận 422 `ADM_INVITE_INVALID` như lời mời đã dùng; BFF đưa người dùng sang đăng nhập.
    - Lý do không dùng kho idempotency: kho này rollback lần sai mã cùng câu trả lời 422 được lưu, nên đếm 5 lần sai (S9) sẽ không bao giờ tới.
