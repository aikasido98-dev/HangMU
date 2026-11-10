# 19. Admin portal (ADM)

## 19.1. Mục tiêu, phạm vi MVP, quyết định liên quan

Admin portal là web Next.js nội bộ (desktop, 2 bản mới nhất của Chrome và Edge, rộng tối thiểu 1.280 px; DEC-014, DEC-042) để nhân sự Hang MU kiểm duyệt, hỗ trợ người dùng và phụ huynh, xử lý yêu cầu pháp lý, xác nhận kết quả và vận hành dữ liệu trận, dự đoán, AI và cấu hình. Chương này sở hữu: tài khoản nhân sự và xác thực, vai trò và ma trận quyền, cơ chế duyệt hai người (4-eyes), sửa cấu hình và flag, audit log và màn xem audit, dashboard (gồm ngưỡng pháp lý DEC-022 và khối gộp về trẻ em và thời gian chơi), công cụ hỗ trợ phụ huynh và tài khoản người dưới 18 tuổi ở phía admin, layout và quyền của mọi màn ADM. Luật nghiệp vụ của từng miền nằm ở chương sở hữu: kiểm duyệt ở 18_MODR, Match Room ở 13_CHAT, dữ liệu trận và chốt kết quả ở 14_MATCH, chấm điểm ở 15_PRED, KB và phản hồi AI ở 16_AI, DSR và kho pháp lý ở 20_PRIV, mọi quy tắc cho người dưới 18 tuổi ở 22_MINR.

Ứng dụng mở cho mọi lứa tuổi (APR-002, DEC-018). Chương này không có quy tắc "chỉ 18+"; nhóm tuổi `under_13`, `13_15`, `16_17`, `18_plus` theo 22 §22.2.

| Hạng mục | MVP |
| --- | --- |
| Danh tính nhân sự | Tài khoản nội bộ tách khỏi tài khoản app; đăng nhập bằng khóa bảo mật FIDO2 (WebAuthn, có xác minh người dùng); không mật khẩu, không SMS, không TOTP, không SSO |
| Truy cập | Chỉ qua VPN doanh nghiệp (IP allowlist ở ingress); phiên cookie qua BFF; idle 15 phút, tối đa 8 giờ; step-up trước thao tác nhạy cảm |
| Vai trò | 8 vai trò: `super_admin`, `safety_lead`, `moderator`, `compliance_officer`, `content_editor`, `match_operator` (tên hiển thị "Match Data Operator"), `analyst`, `tech_ops`. Không có vai trò thanh toán (DEC-006) |
| Duyệt hai người | Bảng `approvals` dùng chung; người duyệt khác người đề xuất; hết hạn sau 24 giờ |
| Cấu hình | Sửa tham số và flag qua ADM-08 trong khoảng cho phép của registry, có audit; nhóm an toàn, pháp lý, chi phí, AI, điểm cần hai người (DEC-031, 03 §3.7) |
| Audit | Append-only, niêm phong theo giờ, giữ vĩnh viễn; xem ở ADM-09; việc đọc audit cũng bị audit |
| Kết quả trận | Hàng chờ xác nhận kết quả ở ADM-11 là đường duy nhất để một kết quả thành chính thức: mỗi kết quả cuối cần một Match Data Operator xác nhận; sửa sau khi đã xác nhận cần hai người; `match.settle.auto_enabled = false` cố định ở MVP. Nhập tay lịch và kết quả cho trận không nguồn miễn phí nào có (DEC-003, DEC-025) |
| Người dưới 18 tuổi | Hỗ trợ phụ huynh (đổi phụ huynh chính, hủy liên kết, xem lịch sử đồng ý; vai trò hạn chế), sửa ngày sinh theo HM-MINR-003, xử lý xem xét tuổi theo 22 §22.9; dữ liệu của trẻ và phụ huynh che chặt hơn người lớn; dashboard thời gian chơi chỉ có số gộp (22) |
| Màn | ADM-01…13, ADM-15, ADM-16, ADM-17 (ADM-14 Thanh toán bị bỏ) |

Quyết định áp dụng: DEC-003 (nguồn dữ liệu miễn phí, nhập tay ở ADM-11), DEC-013, DEC-015 (bật phòng theo trận), DEC-018 (mọi lứa tuổi, chương 22), DEC-021 (lịch trực), DEC-022 (dashboard ngưỡng 80%; Dự đoán là trò chơi G2), DEC-024 (phạm vi dữ liệu trận), DEC-025 (admin xác nhận kết quả trước khi chấm), DEC-028 (quản lý KB), DEC-030, DEC-031 (đổi tham số qua admin có audit), DEC-032, DEC-037 (model AI cố định), DEC-040, DEC-043, DEC-045, DEC-046, DEC-047.

Ngoài MVP: màn Thanh toán và vai trò Finance Operator [V1, chỉ sau Giấy phép]; quản lý Fan Squad, quiz, huy hiệu [V1]; SSO OIDC cho nhân sự (CR-290); lịch trực trong portal (CR-291); xuất hàng loạt dữ liệu người dùng (không có ở MVP); nhập đội hình và diễn biến trận (không có ở MVP, DEC-024).

## 19.2. Yêu cầu

| ID | Yêu cầu | Nguồn |
| --- | --- | --- |
| HM-ADM-201 | Nhân sự là danh tính tách khỏi tài khoản người dùng: đăng nhập portal riêng, MFA bắt buộc; `role_permissions` seed bằng migration và chỉ đổi qua CR; không API nào cho người dùng hay nhân sự tự đổi quyền của mình | P-G G.3, v2.0 §16.1, HM-GOV-007 |
| HM-ADM-501 | Phân quyền theo vai trò ở 19.3.2; vai trò không có trong ô = không được. Kiểm ở server mỗi request | P-J J.7, v2.0 §16.1 |
| HM-ADM-502 | Xác thực nhân sự: WebAuthn cho mọi vai trò, network allowlist, idle timeout, thời lượng tối đa, step-up, break-glass, thu hồi khi nghỉ việc, rà soát quyền định kỳ (19.3.1) | P-J J.7, v2.0 §20 |
| HM-ADM-503 | Mọi lệnh ghi ở `/api/v1/admin/*` bắt buộc `Idempotency-Key`, `reason_code` và ghi `audit_logs` trong cùng transaction; thiếu `reason_code` → 422 `ADM_REASON_REQUIRED` | v2.0 §16, P-F F.7, HM-GOV-010 |
| HM-ADM-504 | Duyệt hai người theo 19.3.3: người duyệt khác người đề xuất (DB CHECK và service), có hạn, payload bất biến, duyệt và áp dụng trong cùng transaction | DEC-003, DEC-031, P-J J.7 |
| HM-ADM-505 | Đổi tham số và flag chỉ qua ADM-08, trong khoảng cho phép của registry; ngoài khoảng cần CR. Lớp duyệt theo 19.3.4 | DEC-031, 03 §3.7 |
| HM-ADM-506 | Audit append-only, có `row_hash`, niêm phong theo giờ; không vai trò nào sửa hay xóa audit; mọi lần đọc audit ghi `audit.viewed` | v2.0 §20, P-G G.7 |
| HM-ADM-507 | Dữ liệu cá nhân che mặc định; bật xem phải có quyền, lý do và được audit; không có API đọc hội thoại DM hay nhóm; không xuất hàng loạt dữ liệu người dùng | DEC-047, P-J J.7, AC-ADM-51 |
| HM-ADM-508 | Dashboard ngưỡng pháp lý: MAU pháp lý và lượt truy cập trong tháng so với `legal.thresholds.regular_users_per_month = 1000` và `legal.thresholds.visits_per_month = 10000`, cảnh báo ở `legal.thresholds.alert_pct = 80` %; theo dõi trần beta `beta.max_active_users = 500` | DEC-022, HM-LEGAL-016 |
| HM-ADM-509 | Bật Match Room theo từng trận và phân công moderator trực ở ADM-17; phòng chỉ mở khi đủ HM-ROOM-203 | DEC-015, DEC-021 |
| HM-ADM-510 | Sửa kết quả trận sau khi đã xác nhận, quyết định chấm điểm thủ công, phiên bản luật chấm và tài liệu KB đi qua 4-eyes của chương sở hữu, theo luật chung 19.3.3 | DEC-025, DEC-032, DEC-028 |
| HM-ADM-511 | Kill switch: một người có quyền được dừng ngay; chỉ `super_admin` được chạy lại; hiệu lực ≤ `config.refresh_interval_seconds = 30` giây | DEC-040, 03 §3.7 |
| HM-ADM-512 | Hỗ trợ tài khoản: khôi phục tài khoản `owner_unverified`, hỗ trợ đổi số khi mất số cũ, sửa ngày sinh (19.3.5 R3), quản lý mã mời beta, xoay mã tài khoản review store | HM-AUTH-015, HM-AUTH-505, HM-MINR-003, HM-AUTH-507, HM-AUTH-508 |
| HM-ADM-513 | Nhân sự khai tài khoản app của chính mình (nếu có); mọi thao tác nhắm vào tài khoản đó hoặc nội dung của nó bị từ chối `ADM_CONFLICT_OF_INTEREST` | P-J J.7 (mở rộng), HM-GOV-007 |
| HM-ADM-514 | Mọi màn admin có kiểm quyền server-side; nút thiếu quyền bị ẩn nhưng server vẫn kiểm; UGC hiển thị dạng text, ảnh làm mờ mặc định | P-E E.3.9, HM-SEC-507 |
| HM-ADM-515 | Hàng chờ xác nhận kết quả ở ADM-11 là đường duy nhất để kết quả trận thành `final`: mỗi kết quả cuối cần đúng một lần xác nhận của một Match Data Operator (`match_operator`) trước khi chấm điểm; `match.settle.auto_enabled = false` cố định ở MVP, không đổi được qua ADM-08 (19.3.7) | DEC-025, DEC-003 |
| HM-ADM-516 | Sửa kết quả sau khi đã xác nhận cần hai người (người đề xuất và người duyệt khác nhau, 19.3.3); kết quả nhập tay cần người xác nhận khác người nhập | DEC-025, DEC-032 |
| HM-ADM-517 | Nhập tay ở ADM-11 lịch, giờ, trạng thái và tỷ số (tách 90 phút, hiệp phụ, luân lưu) cho trận chính thức của MU mà không nguồn miễn phí nào có, hoặc nguồn không được phép dùng (X-07). Không nhập đội hình, diễn biến trận hay thống kê; không sao chép nội dung của website khác | DEC-003, DEC-024 |
| HM-ADM-518 | Hỗ trợ phụ huynh: đổi phụ huynh chính, hủy liên kết phụ huynh, xem lịch sử liên kết và lịch sử đồng ý của phụ huynh; chỉ vai trò được cấp quyền `minr.guardian.*`; đổi và hủy liên kết qua 4-eyes (19.3.5 R6–R8) | HM-MINR-102, HM-MINR-105, 22.16 |
| HM-ADM-519 | Dữ liệu của người dưới 18 tuổi che chặt hơn người lớn: vai trò hỗ trợ và kiểm duyệt chỉ thấy `age_band`, không bao giờ thấy ngày sinh, số điện thoại của trẻ hay thông tin của phụ huynh; chỉ `compliance_officer` bật xem được, gắn case, yêu cầu pháp lý hoặc DSR, có audit (19.3.6 D9) | 22.16, Luật 91/2025 Đ24, NĐ 147 Đ27 k3a |
| HM-ADM-520 | Xử lý case xem xét tuổi (22 §22.9): đặt `age_review_lock` qua hành động của 18_MODR, gỡ khóa hoặc kết luận ở ADM-06; không đòi ảnh giấy tờ (19.3.5 R9) | HM-MINR-601, HM-MINR-602 |
| HM-ADM-521 | ADM-02 có khối "Trẻ em và thời gian chơi" chỉ gồm số gộp (theo nhóm tuổi, thời gian chơi, số lượt chạm giới hạn); không có số liệu cấp người dùng; ô nhỏ hơn `adm.dashboard.min_cell_count = 5` hiện "< 5" (19.3.6 P1–P3) | 22.6, NĐ 147 Đ48 k1 |

## 19.3. Quy tắc nghiệp vụ

### 19.3.1. Tài khoản nhân sự và xác thực

| # | Quy tắc |
| --- | --- |
| S1 | Tài khoản nhân sự (`staff_users`) không liên kết với `users`. Token app (audience `user`) gọi `/api/v1/admin/*` → 401 `AUTH_REQUIRED`; phiên admin không gọi được API người dùng. Nhân sự là người dùng app thì dùng tài khoản app riêng và khai `declared_user_id` khi kích hoạt (HM-ADM-513) |
| S2 | Đăng nhập bằng WebAuthn: khóa bảo mật FIDO2 do doanh nghiệp cấp (`authenticatorAttachment = cross-platform`), `residentKey = required`, `userVerification = required` (PIN hoặc sinh trắc trên khóa). Một lần xác thực như vậy là MFA (sở hữu khóa + PIN). Mỗi người đăng ký tối thiểu 1, tối đa `adm.mfa.max_credentials = 5` (mới) khóa; ADM-02 nhắc khi người đó chỉ có 1 khóa |
| S3 | Admin web và `/api/v1/admin/*` chỉ nhận request từ dải trong `adm.network.allowlist` (mới; IP ra của VPN doanh nghiệp). Ngoài danh sách: ingress trả 404, không lộ portal |
| S4 | Phiên do BFF Next.js giữ; trình duyệt chỉ nhận cookie `__Host-hm_adm` (HttpOnly, Secure, SameSite=Strict). Lệnh ghi cần CSRF token và kiểm `Origin`. Không lưu token hay PII trong localStorage. CSP theo 03 §3.10 |
| S5 | Idle `adm.session.idle_timeout_minutes = 15`; tối đa `adm.session.max_hours = 8`. Trên ADM-17, khi tab đang hiển thị và nhân sự là moderator được phân công của phòng `active`, idle dùng `adm.session.live_console_idle_timeout_minutes = 60` (mới). Hết phiên → 401 `ADM_SESSION_EXPIRED` |
| S6 | Step-up: thao tác nhạy cảm cần lần xác thực WebAuthn gần nhất trong `adm.stepup.max_age_minutes = 10` phút, nếu không → 401 `ADM_STEP_UP_REQUIRED`; client chạm khóa rồi gửi lại cùng `Idempotency-Key`. Thao tác nhạy cảm: bật xem PII, danh tính người báo cáo, bằng chứng; ban; mọi lệnh ở ADM-10; tạo hoặc quyết định approval; sửa cấu hình; kill switch; đọc kho pháp lý; cung cấp dữ liệu cho cơ quan có thẩm quyền; xuất audit; khôi phục tài khoản; sửa ngày sinh; đổi hoặc hủy liên kết phụ huynh; xem lịch sử đồng ý của phụ huynh; gỡ `age_review_lock`; xác nhận kết quả trận; nhập tay kết quả; đóng Match Room |
| S7 | Sai xác thực `adm.login.max_failures = 5` (mới) lần trong 15 phút theo credential + IP → khóa đăng nhập tổ hợp đó `adm.login.lock_minutes = 15` (mới); audit `staff.login_failed`; vượt 3 lần khóa trong ngày thì cảnh báo on-call |
| S8 | Quyền tra từ DB mỗi request, cache `cache.staff_permissions.ttl_seconds = 60` có invalidation khi đổi vai trò. Thu hồi vai trò, vô hiệu hóa, reset khóa → thu hồi mọi phiên admin của người đó, hiệu lực ≤ 60 giây (DEC-045) |
| S9 | Kích hoạt: `super_admin` tạo lời mời (qua approval `staff_invite`). Hệ thống gửi link một lần tới email công việc, hạn `adm.invite.ttl_hours = 24` (mới); người mời đọc trực tiếp cho người được mời mã kích hoạt 8 ký tự (hiện một lần). Kích hoạt = link + mã + đăng ký khóa. Sai mã 5 lần → lời mời bị hủy |
| S10 | Nghỉ việc: vô hiệu hóa trong `adm.offboarding.revoke_hours = 4` giờ kể từ khi có thông báo. Không đăng nhập `adm.staff.inactive_disable_days = 60` (mới) ngày → job tự vô hiệu hóa. Vô hiệu hóa: thu hồi phiên, khóa, vai trò, phân công trực phòng; phòng `active` mất moderator thì ADM-17 cảnh báo, Safety Lead phân công thay hoặc đóng phòng (13_CHAT) |
| S11 | Rà soát quyền mỗi `adm.access_review.interval_days = 90` ngày: `super_admin` và `compliance_officer` xác nhận từng nhân sự ở ADM-10; quá hạn → cảnh báo ADM-02. Kết quả ghi `staff.access_review_completed` |
| S12 | Luôn có ≥ `adm.super_admin.min_active = 2` (mới) `super_admin` đang hoạt động. Thao tác làm số này giảm dưới ngưỡng → 409 `ADM_LAST_SUPER_ADMIN` |
| S13 | Khởi tạo: khi `staff_users` rỗng, Tech Lead chạy lệnh CLI `hangmu-admin bootstrap` trong cluster (ngoài API) tạo 2 lời mời `super_admin` và 1 tài khoản break-glass ở trạng thái `sealed`; audit `staff.bootstrap`. Lệnh từ chối chạy khi đã có nhân sự |
| S14 | Break-glass: tài khoản `is_break_glass = true` có vai trò `super_admin`, khóa FIDO2 cất niêm phong. Mở cần approval `break_glass` (người duyệt khác người yêu cầu), báo ngay mọi `super_admin` và `compliance_officer`, mở trong `adm.break_glass.ttl_minutes = 60` phút rồi tự `sealed` lại và thu hồi phiên; rà soát trong `adm.break_glass.review_business_days = 2` ngày làm việc. Truy cập trực tiếp DB khẩn cấp theo runbook 03 |
| S15 | Thao tác của nhân sự hiển thị cho người dùng dưới tên "Đội ngũ Hang MU", không bao giờ lộ tên hay email nhân sự |

### 19.3.2. Vai trò và ma trận quyền

| Vai trò | Mô tả | Thay cho (v2.1) |
| --- | --- | --- |
| `super_admin` | Quản trị hệ thống: nhân sự, vai trò, duyệt cấu hình, kill switch, duyệt sửa kết quả và chấm điểm. Không kiểm duyệt, không xem PII. Không dùng cho việc thường ngày | Super Admin |
| `safety_lead` | Trưởng an toàn: mọi quyền của moderator, ban/bỏ ban, duyệt ban, kháng nghị S0/S1, bật phòng và phân công trực, hỗ trợ tài khoản, đề xuất đổi hoặc hủy liên kết phụ huynh, kết luận case xem xét tuổi | Content Moderator `senior` |
| `moderator` | Hàng đợi báo cáo, kiểm duyệt trước, hành động trong khung 18_MODR (gồm `age_review_lock`), kháng nghị, trực Match Room, triage phản hồi AI loại `inappropriate` | Content Moderator; một phần Support |
| `compliance_officer` | Yêu cầu của cơ quan có thẩm quyền, DSR (kể cả DSR do phụ huynh gửi thay con), kho pháp lý, ngưỡng pháp lý, đọc toàn bộ audit, duyệt thao tác pháp lý, duyệt đổi và hủy liên kết phụ huynh; vai trò duy nhất bật xem được dữ liệu cá nhân của trẻ và của phụ huynh | Compliance Officer |
| `content_editor` | Soạn và duyệt KB, triage mọi phản hồi AI, câu gợi ý AI | Community Manager |
| `match_operator` | Match Data Operator: xác nhận kết quả ở hàng chờ ADM-11, nhập tay trận và kết quả, đề xuất sửa kết quả (override) và quyết định chấm, đồng bộ, liên kết, mùa, luật chấm (bản nháp) | Mới |
| `analyst` | Chỉ đọc số liệu gộp (ADM-02 khối gộp, Metabase); không PII, không nội dung | Analyst |
| `tech_ops` | Tech Lead và vận hành: job, DLQ, đồng bộ lại, dừng kill switch, đề xuất tham số kỹ thuật | Mới |

Một nhân sự có thể giữ nhiều vai trò; quyền là hợp của các vai trò. Ràng buộc tách nhiệm vụ áp ở cấp từng yêu cầu (19.3.3), không ở cấp vai trò.

**Ma trận quyền** (SA `super_admin`, SL `safety_lead`, MOD `moderator`, CO `compliance_officer`, CE `content_editor`, MO `match_operator`, AN `analyst`, TO `tech_ops`; ✓ = được; chữ = có điều kiện; trống = không):

| Permission | SA | SL | MOD | CO | CE | MO | AN | TO |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `staff.read` | ✓ | | | ✓ | | | | |
| `staff.manage` (mời, vô hiệu hóa, đề xuất vai trò, reset khóa) | ✓ | | | Chỉ vô hiệu hóa | | | | |
| `staff.approve` (duyệt mời, vai trò, bật lại, reset khóa) | ✓ (a) | | | ✓ (a) | | | | |
| `break_glass.request` | ✓ | ✓ | | ✓ | | | | ✓ |
| `break_glass.approve` | ✓ | ✓ | | ✓ | | | | |
| `config.read` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `config.request` | Mọi nhóm | Nhóm `safety` | | Nhóm `legal` | Nhóm `ai_content` | Nhóm `match` | | Nhóm `tech`, `cost` |
| `config.approve` | Mọi nhóm | Nhóm `safety` | | Nhóm `legal` | Nhóm `ai_content` | | | |
| `ops.kill.stop` | ✓ | `ops.kill.chat_send`, `ops.kill.upload` | | | | | | ✓ |
| `ops.kill.resume` | ✓ | | | | | | | |
| `ops.jobs` (job lỗi, DLQ, chạy lại) | | | | | | Job dữ liệu trận | | ✓ |
| `audit.read` | Tất cả | `modr.*`, `room.*`, `account.*`, `staff.user_*` | Case mình xử lý | Tất cả | `ai.*` | `match.*`, `pred.*` | | `config.*`, `ops.*`, `staff.login*`, `match.*` |
| `audit.export` | ✓ | | | ✓ | | | | |
| `dashboard.view` (khối theo quyền, 19.5 ADM-02) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `legal.thresholds.view` | ✓ | | | ✓ | | | ✓ | |
| `minr.dashboard.view` (khối Trẻ em và thời gian chơi, chỉ số gộp) | ✓ | ✓ | | ✓ | | | ✓ | |
| `user.read` (đã che) | | ✓ | ✓ | ✓ | | | | |
| `user.search.phone` | | Chỉ số của người từ 18 tuổi (d) | | ✓ | | | | |
| `user.pii.reveal` | | Số điện thoại của người từ 18 tuổi (d) | | Mọi trường (b) | | | | |
| `user.session.revoke` | ✓ (c) | ✓ | ✓ | | | | | |
| `user.support.request` (khôi phục, đổi số hỗ trợ, sửa ngày sinh) | | ✓ | | | | | | |
| `user.support.approve` | | ✓ (a) | | ✓ (a) | | | | |
| `user.age_review.resolve` (gỡ hoặc kết luận `age_review_lock`, R9) | | ✓ | | | | | | |
| `minr.guardian.read` (liên kết phụ huynh và lịch sử đồng ý, đã che) | | ✓ | | ✓ | | | | |
| `minr.guardian.change.request` (đổi phụ huynh chính, hủy liên kết) | | ✓ | | | | | | |
| `minr.guardian.change.approve` | | | | ✓ (a) | | | | |
| `beta.invite.manage` | ✓ | | | | | | | |
| `review_account.manage` | ✓ | | | | | | | |
| `modr.case.read` | | ✓ | ✓ | Case có `legal_request_id` | | | | |
| `modr.case.update` (nhận, chuyển, đóng) | | ✓ | ✓ | | | | | |
| `modr.action.create` (theo 18_MODR) | | ✓ | Trừ `ban` | Chỉ `hide_content`, `remove_content` trong yêu cầu pháp lý | | | | |
| `modr.action.ban`, `modr.action.unban` | | ✓ | Đề xuất | | | | | |
| `modr.ban.approve` | | ✓ (a) | | | | | | |
| `modr.action.revoke` | | ✓ | Theo 18_MODR | | | | | |
| `modr.appeal.decide` | | ✓ | Trừ S0/S1, trừ quyết định của mình | | | | | |
| `modr.content.read` (ADM-07, bằng chứng đính kèm) | | ✓ | ✓ | ✓ | | | | |
| `modr.reporter.reveal` | | ✓ | Lý do bắt buộc | ✓ | | | | |
| `modr.premod.decide` (ADM-16) | | ✓ | ✓ | | | | | |
| `modr.evidence.open` (CSAM, hai người) | | ✓ | | ✓ | | | | |
| `legal.request.read`, `legal.request.manage` (ADM-15) | | Đọc, thực thi gỡ | | ✓ | | | | |
| `legal.disclosure.request` | | | | ✓ | | | | |
| `legal.disclosure.approve` | ✓ | ✓ | | | | | | |
| `dsr.manage` | | | | ✓ | | | | |
| `legal.vault.read` | | | | ✓ | | | | |
| `room.manage` (bật phòng, phân công trực) | ✓ | ✓ | | | | | | |
| `room.moderate` | | ✓ | Phòng được phân công | | | | | |
| `match.read` | ✓ | | | | | ✓ | | ✓ |
| `match.ops` | | | | | | ✓ | | ✓ |
| `match.result.confirm` (hàng chờ xác nhận kết quả, 19.3.7) | | | | | | ✓ (e) | | |
| `match.manual.manage` (tạo trận nhập tay, nhập giờ, trạng thái, tỷ số) | | | | | | ✓ | | |
| `match.override.request` | | | | | | ✓ | | |
| `match.override.approve` (người duyệt phải khác người đề xuất) | ✓ | | | | | ✓ | | |
| `pred.ops.read` | ✓ | | | | | ✓ | | ✓ |
| `pred.ops.propose` | | | | | | ✓ | | |
| `pred.ops.approve` | ✓ | | | | | | | |
| `pred.rule.manage`, `pred.season.manage` | | | | | | ✓ | | |
| `pred.rule.approve` | ✓ | | | | | | | |
| `pred.integrity.review` | | ✓ | ✓ | | | | | |
| `ai.kb.author`, `ai.kb.review` | ✓ | | | | ✓ | | | |
| `ai.feedback.triage` | | `inappropriate` | `inappropriate` | | ✓ | | | |
| `ai.ops.view` | ✓ | | | | ✓ | | ✓ | ✓ |

(a) Khác người đề xuất; với vai trò `super_admin`, `safety_lead`, `compliance_officer` người duyệt phải là `super_admin` khác. (b) CO chỉ bật xem khi gắn `legal_request_id` hoặc `dsr_request_id`; với người dưới 18 tuổi và phụ huynh, thêm được `case_id` của case S0/S1 (D9). (c) SA thu hồi phiên người dùng chỉ khi có sự cố bảo mật, `reason_code = security`. (d) Người dùng có `age_band` khác `18_plus` và hồ sơ phụ huynh (`guardians`): SL không tìm theo số, không bật xem trường nào; server trả 403 `ADM_MINOR_DATA_RESTRICTED` (D9). (e) Người xác nhận kết quả nhập tay phải khác người nhập (19.3.7 M6).

Quyền ABAC bổ sung (kiểm ở service): người quyết định gốc không xử lý kháng nghị của quyết định đó; moderator chỉ `room.moderate` phòng mình được phân công; thao tác nhắm vào `declared_user_id` của chính mình bị từ chối (HM-ADM-513), kể cả tài khoản trẻ mà nhân sự đó là phụ huynh (`guardians.user_id = declared_user_id`, liên kết qua `user_guardians`); `analyst` không bao giờ nhận dữ liệu cấp người dùng; không vai trò nào đổi cài đặt bảo vệ của trẻ (`minor_settings`) thay phụ huynh.

### 19.3.3. Duyệt hai người (4-eyes)

| # | Quy tắc |
| --- | --- |
| A1 | Người duyệt khác người đề xuất: DB CHECK `decided_by <> requested_by` và kiểm ở service → 403 `ADM_SELF_APPROVAL`. Đề xuất nhắm vào chính người đề xuất (tự cấp vai trò, tự bật lại) bị chặn ngay khi tạo → 403 `ADM_SELF_ROLE_CHANGE` |
| A2 | Người duyệt phải có permission duyệt tại thời điểm quyết định và step-up còn hạn (S6) |
| A3 | Đề xuất `pending` hết hạn sau `adm.approval.pending_ttl_hours = 24` (mới) giờ; riêng `break_glass` sau `adm.break_glass.request_ttl_minutes = 30` (mới) phút. Quyết định sau `expires_at` → 409 `ADM_APPROVAL_EXPIRED` (tính theo thời điểm request, D.0), job đánh dấu `expired` |
| A4 | Payload bất biến, lưu `payload_hash`; muốn đổi thì hủy và tạo đề xuất mới. Người đề xuất được hủy khi còn `pending` |
| A5 | Duyệt = thực thi: trong một transaction khóa dòng approval (`FOR UPDATE`), chạy validator, áp thay đổi, ghi audit và outbox. Validator lỗi → approval `failed` kèm `failure_code`, không đổi gì. Hai người duyệt đồng thời → một thành công, người sau 409 `ADM_APPROVAL_NOT_PENDING` |
| A6 | Từ chối bắt buộc ghi chú ≥ 10 ký tự. Đề xuất bắt buộc `reason_code` (19.3.6) và bằng chứng khi loại yêu cầu |
| A7 | Mỗi đối tượng có tối đa một đề xuất `pending` cùng loại (partial unique) → 409 `ADM_APPROVAL_PENDING_EXISTS` |
| A8 | 4-eyes thuộc miền khác dùng bảng riêng của chương sở hữu nhưng tuân A1–A6: `match_overrides` (14_MATCH, hạn `match.override.pending_ttl_hours = 24`; gồm sửa kết quả sau khi đã xác nhận, 19.3.7 M5), `prediction_resolutions` và `prediction_rule_versions` (15_PRED), tài liệu KB (16_AI K4), ban và mở bằng chứng (18_MODR, dùng bảng `approvals` của chương này) |

**Loại approval trong bảng `approvals`:**

| `type` | Người đề xuất | Người duyệt | Khi duyệt |
| --- | --- | --- | --- |
| `config_change` | `config.request` của nhóm key | `config.approve` của nhóm key | Áp giá trị mới (19.3.4) |
| `staff_invite` | SA | `staff.approve` (a) | Gửi lời mời kèm vai trò |
| `role_grant` | SA | `staff.approve` (a) | Thêm `staff_role_assignments` |
| `staff_enable` | SA | `staff.approve` | Bật lại; phải đăng ký khóa mới |
| `staff_mfa_reset` | SA | `staff.approve` | Thu hồi mọi khóa và phiên, tạo link đăng ký khóa (như S9) |
| `break_glass` | `break_glass.request` | `break_glass.approve` | Mở tài khoản break-glass (S14) |
| `account_recovery` | `user.support.request` | `user.support.approve` | 19.3.5 R1 |
| `phone_change_assist` | `user.support.request` | `user.support.approve` | 19.3.5 R2 |
| `birth_date_age_up` | `user.support.request` | CO | 19.3.5 R3 |
| `guardian_change` | `minr.guardian.change.request` | `minr.guardian.change.approve` | 19.3.5 R6 |
| `guardian_unlink` | `minr.guardian.change.request` | `minr.guardian.change.approve` | 19.3.5 R7 |
| `legal_disclosure` | CO | `legal.disclosure.approve` | Tạo gói dữ liệu cho cơ quan có thẩm quyền theo 18_MODR |
| `modr_ban`, `modr_evidence_open` | Theo 18_MODR | Theo 18_MODR (`modr.ban.approve`; SL + CO) | Theo 18_MODR |

Thu hồi vai trò, vô hiệu hóa nhân sự, dừng kill switch là thao tác bảo vệ: một người, có audit, hiệu lực ngay.

### 19.3.4. Cấu hình và flag

| # | Quy tắc |
| --- | --- |
| C1 | Key phải có trong registry (40_Phu_luc_Cau_hinh). Server kiểm kiểu và khoảng cho phép; ngoài khoảng → 422 `ADM_CONFIG_OUT_OF_RANGE`, không đổi gì (muốn đổi khoảng phải qua CR, DEC-031). Secret không bao giờ nằm trong cấu hình |
| C2 | Lớp duyệt (`change_approval` trong registry) là `dual` cho mọi key thuộc nhóm `safety`, `legal`, `cost`, `ai_content` (C3) và mọi key có tiền tố `feature.*`, `auth.*`, `adm.*` (trừ `adm.dashboard.*`, `adm.live_console.*`, `adm.legal_metrics.*`), `ratelimit.*`, `ai.*`, `pred.*`, `minr.*`, `match.settle.*`, `match.provider.*`. Kill switch `ops.kill.*` có lớp riêng `kill_switch` (C10). Còn lại `single` (ví dụ `noti.*`, `ui.*`, `home.*`, `cache.*`, `rt.*`, `anl.client.*`, `match.alert.*`, ba nhóm `adm.*` vừa loại trừ) |
| C3 | Nhóm key cho quyền: `safety` = `modr.*`, `media.*`, `room.*`, `prof.nickname.reserved`, `legal.name_denylist.*`; `legal` = `legal.*`, `privacy.*`, `data.retention.*`, `minr.*` (giới hạn thời gian chơi, quy tắc trẻ em là nghĩa vụ pháp lý, 22); `ai_content` = `ai.suggested_prompts.items`, `ai.kb.*`; `match` = `match.*`, `pred.*`; `cost` = `cost.*`; `tech` = mọi key còn lại. Nhóm `ai.*` khác (quota, effort) thuộc `tech` nhưng lớp `dual`; người duyệt là SA. Model AI không đổi được qua ADM-08 (C5) |
| C4 | Đề xuất kèm `base_version` của key. Khi áp, version hiện tại khác → approval `failed`, lỗi 409 `ADM_CONFIG_VERSION_CONFLICT`; không tự gộp |
| C5 | Validator của chương sở hữu chạy khi đề xuất và khi áp: `feature.pred.auto_scoring.enabled` (15_PRED mục 25), `feature.comm.media_image.enabled` cần `CsamGate` mở (12_COMM R20), `legal.revenue_features.enabled` cần `legal.license.number` (HM-LEGAL-001). Lỗi validator trả nguyên mã của chương sở hữu. Key cố định ở MVP, registry chỉ cho đúng một giá trị, đề xuất giá trị khác → 422 `ADM_CONFIG_OUT_OF_RANGE`: `match.settle.auto_enabled = false` (DEC-025), `ai.llm.answer_model = claude-opus-5-5` (DEC-037). Key có cận trên là mức luật (22 §22.14), chỉ được đổi thấp hơn hoặc bằng: `minr.playtime.per_game_minutes ≤ 60`, `minr.playtime.daily_total_minutes ≤ 180`, `minr.playtime.reminder_interval_minutes ≤ 30`; vượt → 422 `ADM_CONFIG_OUT_OF_RANGE` |
| C6 | Bật flag gate ở production (bảng flag 03 §3.7) bắt buộc trường `evidence_ref` (APR, mã [XNBN] đã xác nhận, báo cáo eval hoặc shadow); thiếu → 422 `ADM_EVIDENCE_REQUIRED`. Người duyệt kiểm điều kiện bật. Gồm cả: `feature.pred.enabled = true` ở production (X-03, Giấy chứng nhận G2 và thông báo phát hành), `minr.ai.enabled_for_minors = true` (X-17), `minr.playtime.scope = game_screens` (X-13) |
| C7 | Một đề xuất `pending` mỗi key mỗi môi trường. Mỗi môi trường (staging, production) có portal và DB riêng; không đẩy cấu hình chéo môi trường |
| C8 | Áp thay đổi trong một transaction: cập nhật `config_entries` (`version + 1`), thêm `config_changes`, audit `config.change_applied`, outbox `config.changed`. Các node nạp lại trong `config.refresh_interval_seconds = 30` giây |
| C9 | Hoàn tác = đề xuất mới với giá trị cũ, cùng lớp duyệt. ADM-08 có nút "Hoàn tác" điền sẵn |
| C10 | Kill switch (03 §3.7): `ops.kill.stop` dừng ngay, một người; `ops.kill.resume` (SA) chạy lại, một người, lý do bắt buộc. Trần chi phí tự bật kill switch theo 03 §3.13; chạy lại trước 00:00 cần SA và trần còn dư |
| C11 | Danh sách quản lý ở ADM-08 là key kiểu danh sách, theo cùng luật: từ khóa kiểm duyệt (18_MODR), gồm danh sách từ khóa "người lớn" gắn nhãn `adults_only` (18_MODR, 22 §22.7), `prof.nickname.reserved` (11_PROF), `legal.name_denylist.press_terms` (20_PRIV), `media.avatar.preset_ids` (12_COMM), `ai.suggested_prompts.items` (16_AI), `auth.phone.vn_mobile_prefixes` (10_AUTH). Diff hiển thị từng mục thêm và bớt |

### 19.3.5. Hỗ trợ tài khoản

| # | Quy tắc |
| --- | --- |
| R1 | Khôi phục tài khoản `owner_unverified` (10_AUTH mục 7): chủ cũ đăng nhập bằng số mới (tạo tài khoản người yêu cầu) và gửi yêu cầu qua LEGAL-02. SL đối chiếu tín hiệu: `installation_id` trùng phiên cũ, nickname, thời điểm tạo, nội dung gần nhất; ghi bằng chứng. Điều kiện: tài khoản người yêu cầu tạo chưa quá `adm.recovery.claimant_max_age_days = 30` (mới) ngày và không có bài, bình luận, tin nhắn, dự đoán (sai → 409 `ADM_RECOVERY_CLAIMANT_NOT_EMPTY`). Khi duyệt: số mới chuyển sang tài khoản cũ qua service của 10_AUTH, tài khoản người yêu cầu bị xóa không ân hạn, tài khoản cũ `active`, mọi phiên hai bên bị thu hồi, phát `user.phone_changed` (thông báo `security.phone_changed`), audit `account.recovered` |
| R2 | Đổi số hỗ trợ khi số cũ không còn dùng được (HM-AUTH-015): cùng cách đối chiếu và điều kiện như R1, loại `phone_change_assist`. R1 và R2 không áp cho tài khoản trẻ đăng nhập bằng số của phụ huynh (`login_guardian_id` khác NULL, HM-MINR-101): phụ huynh mất số hoặc đổi số thì xử lý theo R6 |
| R3 | Sửa ngày sinh (HM-AUTH-505, HM-MINR-003). Yêu cầu đến từ chính người dùng hoặc, với tài khoản có phụ huynh liên kết, từ Khu vực phụ huynh (22 §22.4). Sửa thành ít tuổi hơn có hiệu lực ngay, một người SL; `age_band` tính lại ngay và ma trận 22 §22.5 áp ngay. Nếu kết quả dưới 16 tuổi mà tài khoản chưa có phụ huynh liên kết thì tài khoản bị khóa tới khi cha mẹ hoàn tất luồng 22 §22.3 (HM-MINR-003). Sửa thành nhiều tuổi hơn cần approval `birth_date_age_up` (CO duyệt), tối đa `auth.dob.age_up_corrections_max = 1` lần, lần hai → 409 `ADM_DOB_CORRECTION_LIMIT`; tài khoản đang có phụ huynh liên kết thì `evidence_note` phải ghi việc đã liên hệ phụ huynh chính. Sửa nhiều tuổi hơn không tự nới cài đặt bảo vệ (HM-MINR-002). Không nhận ảnh giấy tờ (DEC-018, HM-MINR-004). Audit `account.birth_date_corrected` không chứa ngày sinh, chỉ ghi `age_band` cũ và mới |
| R4 | Mã mời beta (HM-AUTH-508, bảng `beta_invites` của 10_AUTH): SA tạo lô mã, mỗi mã có `max_uses` và `expires_at`; mã hiện một lần, lưu hash; thu hồi được. ADM-02 hiện số người dùng hoạt động so với `beta.max_active_users = 500` |
| R5 | Tài khoản review store (DEC-046, HM-AUTH-507): SA xoay mã tĩnh trước mỗi lần nộp bản; mã hiện một lần, lưu HMAC theo 10_AUTH; ADM-08 hiện lịch sử đăng nhập của tài khoản review (từ audit `auth.review_account_login`) |
| R6 | Đổi phụ huynh chính (HM-MINR-102), gồm cả trường hợp phụ huynh chính đổi số điện thoại. Điều kiện: phụ huynh mới đã hoàn tất xác thực OTP và các đồng ý bắt buộc theo 22 §22.3 bước 2–4 ở chế độ "đổi phụ huynh" (yêu cầu tới 22_MINR), có bản ghi đăng ký `verified`, ngày sinh từ 18 tuổi; phụ huynh mới chưa đủ `minr.guardian.max_children = 5` con. Thiếu điều kiện → 409 `ADM_GUARDIAN_NOT_VERIFIED` hoặc `ADM_GUARDIAN_CHILD_LIMIT`. SL đối chiếu và đề xuất approval `guardian_change` kèm bằng chứng: xác nhận OTP của phụ huynh cũ khi còn liên lạc được; không liên lạc được thì ghi chú đối chiếu (tín hiệu tài khoản, lịch sử hỗ trợ). Không nhận ảnh giấy tờ (HM-MINR-104). CO duyệt. Khi duyệt, trong một transaction: dòng `user_guardians` cũ có `unlinked_at`, thêm dòng mới; đồng ý mà phụ huynh mới đã cấp ghi vào `guardian_consents`; `minor_settings` giữ nguyên; thu hồi mọi phiên phụ huynh của phụ huynh cũ với trẻ này; outbox `guardian.link_changed`; audit `account.guardian_changed`. Hai phụ huynh nhận SMS giao dịch theo HM-MINR-106 (22) |
| R7 | Hủy liên kết phụ huynh: SL đề xuất approval `guardian_unlink` (lý do: liên kết sai người, phụ huynh yêu cầu, trẻ từ 16 tuổi nhờ hỗ trợ), CO duyệt. Trẻ từ 16 tuổi: hủy liên kết có hiệu lực ngay, trẻ tự quản lý đồng ý (HM-MINR-002). Trẻ dưới 16 tuổi: tài khoản bị khóa tới khi một phụ huynh hoàn tất luồng 22 §22.3; app hiện hướng dẫn. Trẻ đăng nhập bằng số phụ huynh (HM-MINR-101) mà bị hủy liên kết thì không đăng nhập được cho tới khi có phụ huynh mới. Audit `account.guardian_unlinked`; outbox `guardian.link_changed`; SMS tới phụ huynh bị hủy liên kết |
| R8 | Xem liên kết và lịch sử đồng ý (`minr.guardian.read`, step-up): ADM-06 hiện liên kết hiện hành và đã hủy (quan hệ `parent`/`guardian`, `linked_at`, `unlinked_at`) và lịch sử `guardian_consents` (`consent_type`, `action`, `document_version`, `occurred_at`). Không hiện họ tên, ngày sinh, số điện thoại của phụ huynh (D9). Mỗi lần mở ghi audit `staff.guardian_viewed` |
| R9 | Xem xét tuổi (22 §22.9). Moderator hoặc SL đặt `age_review_lock` bằng hành động của 18_MODR ở ADM-04 khi case `suspected_age_misrepresentation` (S1) kết luận người dùng có vẻ nhỏ hơn tuổi khai. ADM-06 hiện trạng thái khóa và hạn `auth.age_review.deadline_days = 14` ngày. Người dùng xác nhận lại qua hỗ trợ; SL kết luận bằng `POST /admin/users/{id}/age-review/resolve`: `confirmed` (tuổi khai đúng, gỡ khóa) hoặc `dob_corrected` (đã sửa ngày sinh theo R3 trước đó, gỡ khóa; nếu nhóm mới dưới 16 tuổi mà chưa có phụ huynh thì tài khoản chuyển sang khóa chờ phụ huynh theo R3). Không đòi ảnh giấy tờ. Quá hạn mà chưa kết luận: job của 10_AUTH chuyển tài khoản `suspended` lý do `age_unverified` (HM-MINR-602). Audit `account.age_review_resolved` |

### 19.3.6. Truy cập dữ liệu nhạy cảm, lý do, ngưỡng pháp lý và số liệu trẻ em

| # | Quy tắc |
| --- | --- |
| D1 | Mặc định che: số điện thoại chỉ hiện 2 số cuối; họ tên, ngày sinh, IP ẩn; hiện `age_band` và tuổi tài khoản. Không bao giờ hiện token, OTP, push token, mã HMAC. Người dưới 18 tuổi che chặt hơn theo D9 |
| D2 | Bật xem PII: `POST /admin/users/{id}/pii-reveal` với `fields[]`, `reason_code`, ghi chú, `case_id`/`legal_request_id`/`dsr_request_id`. Giá trị trả một lần, không cache, UI tự ẩn sau `adm.pii_reveal.display_seconds = 60` (mới). Audit `staff.user_pii_viewed` ghi trường và lý do, không ghi giá trị |
| D3 | Tìm người dùng: theo nickname (≥ 3 ký tự, tiền tố), `user_id`, hoặc số điện thoại E.164 đầy đủ (chỉ `user.search.phone`, có lý do). Tìm theo số chỉ so với `users.phone_e164`; số của phụ huynh (`guardians.phone_e164`) chỉ CO tìm được (D9). Yêu cầu hỗ trợ gửi từ Khu vực phụ huynh mang sẵn `child_user_id` nên SL không cần tìm theo số phụ huynh. Không có endpoint liệt kê toàn bộ người dùng |
| D4 | Tin nhắn DM, nhóm: chỉ xem snapshot tin người báo cáo đính kèm có đồng ý (13_CHAT QT-09, DEC-047). Không có API hay màn đọc hội thoại |
| D5 | Ảnh trong màn kiểm duyệt làm mờ mặc định, bật từng ảnh. Ảnh khớp hash CSAM không bao giờ hiện ở ADM-04, ADM-07, ADM-16; chỉ mở qua kho bằng chứng hai người (18_MODR) |
| D6 | MVP không có xuất hàng loạt dữ liệu người dùng. Dữ liệu ra khỏi hệ thống chỉ qua DSR của chính người dùng (20_PRIV) hoặc `legal_disclosure` |
| D7 | `reason_code` cho thao tác admin không phải kiểm duyệt: `incident`, `planned_change`, `policy_update`, `user_request`, `guardian_request`, `legal_request`, `data_correction`, `result_confirmation`, `manual_match_data`, `age_review`, `security`, `offboarding`, `access_review`, `other` (`other` cần ghi chú ≥ 10 ký tự). Thao tác kiểm duyệt dùng reason code của 18_MODR |
| D8 | Trong ADM-03, ADM-04, ADM-07 đối tượng hoặc người báo cáo dưới 18 tuổi có nhãn "Dưới 18 tuổi" (không hiện tuổi hay ngày sinh) để áp mức tối thiểu S1 (DEC-021, 18_MODR). Ngoại lệ: case `suspected_age_misrepresentation` hiện nhóm tuổi đã khai (`age_band`) ở ADM-04 cho moderator xử lý (18_MODR, 22.9). Nhãn `adults_only` của nội dung hiện ở ADM-07 |
| D9 | Dữ liệu người dưới 18 tuổi và phụ huynh (HM-ADM-519). Với người dùng có `age_band` khác `18_plus` (kể cả `unknown`), mọi vai trò trừ CO chỉ thấy: nickname, avatar, trạng thái, `age_band`, tuổi tài khoản, có hay không phụ huynh liên kết, trạng thái khóa (`age_review_lock`, khóa chờ phụ huynh), cài đặt bảo vệ (`minor_settings`, chỉ đọc) và thời gian chơi hôm nay (để hỗ trợ). Không hiện ngày sinh, không hiện số điện thoại (kể cả 2 số cuối), không hiện họ tên, ngày sinh, số điện thoại của phụ huynh. CO bật xem theo D2 chỉ khi gắn `legal_request_id`, `dsr_request_id` hoặc `case_id` của case S0/S1; gọi khác → 403 `ADM_MINOR_DATA_RESTRICTED`. Audit `staff.user_pii_viewed` ghi `subject_is_minor = true` hoặc `subject_type = guardian`; mỗi lần như vậy báo vào kênh cảnh báo của SA và CO. Thao tác của SL, MOD với dữ liệu này (mở ADM-06 của trẻ) ghi `staff.user_viewed` |
| P1 | Khối "Trẻ em và thời gian chơi" ở ADM-02 (`minr.dashboard.view`) chỉ có số gộp, tính theo giờ Việt Nam: số tài khoản theo `age_band`; số tài khoản dưới 18 tuổi hoạt động hôm nay; phân bố thời gian chơi hôm nay của người dưới 18 tuổi (p50, p90, số tài khoản theo khoảng 0–30, 30–60, ≥ 60 phút); số tài khoản chạm giới hạn hôm nay (`MINR_PLAYTIME_EXCEEDED`) và 7 ngày; số liên kết phụ huynh đang hoạt động; số đồng ý bị rút trong 7 ngày; số case `suspected_age_misrepresentation` mở và số tài khoản `age_review_lock`; số tài khoản khóa chờ phụ huynh; `minr.playtime.scope`, `minr.ai.enabled_for_minors` hiện hành |
| P2 | Nguồn số liệu: `playtime_daily`, `user_guardians`, `guardian_consents`, `users.age_band` (22 §22.13) và case của 18_MODR, đọc qua view gộp của 21_ANL; không đọc sự kiện T1 (người dưới 16 tuổi không có T1, DEC-043). Ô có giá trị từ 1 tới dưới `adm.dashboard.min_cell_count = 5` hiện "< 5". Không có drill-down, không có endpoint trả danh sách người dùng theo thời gian chơi |
| P3 | Khối làm mới theo `adm.dashboard.refresh_seconds`; số trên khối phải bằng truy vấn đối soát trực tiếp trên `playtime_daily` (AC-ADM-45) |
| L1 | Job mỗi `adm.legal_metrics.compute_interval_minutes = 60` (mới) phút tính lũy kế từ đầu tháng (giờ Việt Nam): MAU pháp lý và lượt truy cập theo định nghĩa 21_ANL §21.4 (nguồn T0 `sessions`, loại tài khoản tổng hợp), lưu `legal_metric_snapshots` |
| L2 | Khi `legal.license.type = notification`: giá trị ≥ `legal.thresholds.alert_pct = 80` % ngưỡng → cảnh báo một lần mỗi chỉ số mỗi mức (80, 100) mỗi tháng tới CO và SA (kênh cảnh báo 03 và banner ADM-02), audit `legal.threshold_alerted`, outbox `legal.threshold_reached`. Mức 100 hiện banner đỏ "Vượt ngưỡng phải có Giấy phép mạng xã hội" |
| L3 | Trần beta: cảnh báo khi người dùng hoạt động trong tháng đạt 80% và 100% `beta.max_active_users`; ở 100% 10_AUTH từ chối đăng ký mới (`AUTH_BETA_FULL`) |
| L4 | 00:00 ngày 1 hằng tháng chốt snapshot tháng trước (`is_final = true`, bất biến). CO xuất CSV báo cáo tháng ở ADM-15 phục vụ báo cáo định kỳ trước 25/11 (DEC-022) |
| L5 | Số trên dashboard phải bằng truy vấn đối soát trực tiếp trên `sessions` (AC-ANL-55) |

### 19.3.7. Kết quả trận: xác nhận và nhập tay (ADM-11)

Luật dữ liệu và trạng thái kết quả thuộc 14_MATCH; chương này quy định màn, quyền và cách duyệt. Nguồn dữ liệu theo DEC-003: football-data.org gói Free (chính), API-Football gói Free (phụ), nhập tay ở ADM-11. Không có hợp đồng dữ liệu, không cào website.

| # | Quy tắc |
| --- | --- |
| M1 | Hàng chờ xác nhận là đường duy nhất để kết quả thành `final` (HM-ADM-515). Mỗi trận chính thức của MU vào trạng thái cuối (`finished`, `finished_aet`, `finished_pen`) theo bất kỳ nguồn nào, hoặc có tỷ số nhập tay, tạo một mục ở hàng chờ (case `result_confirmation` của 14_MATCH). Không có job, flag hay cấu hình nào chốt kết quả thay người: `match.settle.auto_enabled = false` cố định (C5). Trước khi có xác nhận, không có điểm nào được chấm; người dùng thấy "Đang chấm điểm" (15_PRED) |
| M2 | Mỗi mục hiện tỷ số của từng nguồn tách 90 phút cộng bù giờ, hiệp phụ, luân lưu, kèm trạng thái, thời điểm lấy dữ liệu và trường gốc: football-data.org `score.regularTime` khi `score.duration` khác `REGULAR`, ngược lại `score.fullTime`; API-Football `score.fulltime`, `score.extratime`, `score.penalty` (DEC-025). Trạng thái so sánh: `match` (hai nguồn cùng trạng thái cuối, cùng tỷ số 90 phút, cùng việc có hay không hiệp phụ), `mismatch`, `single_source`, `manual` |
| M3 | `match`: màn điền sẵn tỷ số; Match Data Operator kiểm và bấm "Xác nhận kết quả". `mismatch` hoặc `single_source`: không điền sẵn; người xác nhận đối chiếu thêm với một nguồn công khai khác, tự nhập tỷ số và bắt buộc ghi `cross_check_ref` (tên nguồn và mô tả ngắn, không chép nội dung của nguồn); thiếu → 422 (mã của 14_MATCH). Tỷ số nhập khác cả hai nguồn → hộp xác nhận thứ hai "Tỷ số khác mọi nguồn" |
| M4 | Xác nhận do một người có `match.result.confirm`, step-up, `Idempotency-Key`, `reason_code = result_confirmation`. Trong một transaction 14_MATCH chốt kết quả `final` revision 1 kèm trạng thái so sánh (M2), người và thời điểm xác nhận, ghi audit và phát `fixture.result_final` đúng một lần (cột và giá trị enum do 14_MATCH định nghĩa); 15_PRED chấm khi nhận sự kiện. Mục đã xác nhận → 409 khi xác nhận lại |
| M5 | Sửa kết quả sau khi đã xác nhận (kể cả sau `pred.result.final_after_hours = 72` giờ, DEC-032) chỉ qua override `result` của 14_MATCH: `match_operator` đề xuất kèm lý do và `cross_check_ref`, SA duyệt, người duyệt khác người đề xuất (A1–A6). Khi duyệt, 14_MATCH tăng `result_revision`, phát `fixture.result_corrected`. Nguồn đổi tỷ số sau khi đã xác nhận chỉ tạo case `post_final_change` ở ADM-11, không tự đổi kết quả |
| M6 | Nhập tay (HM-ADM-517, `match.manual.manage`): Match Data Operator tạo trận `source = manual` cho trận chính thức của MU mà không nguồn miễn phí nào có (giải, vòng, hai đội, giờ bóng lăn, `is_official`), sửa giờ và trạng thái (dời giờ, hoãn, hủy, bỏ dở, kết thúc), nhập tỷ số 90 phút, `went_to_extra_time`, tỷ số hiệp phụ và luân lưu nếu có. Đổi `kickoff_at` theo luật dời giờ của 14_MATCH và 15_PRED. Tỷ số nhập tay vào hàng chờ M1 với trạng thái `manual`; người xác nhận phải khác người nhập → 403 (mã của 14_MATCH); nhập tay cần `cross_check_ref`. Trận nhập tay không có tỷ số trực tiếp. Không nhập đội hình, diễn biến, thống kê; không tải logo hay ảnh |
| M7 | Nguồn không được phép dùng theo X-07, hoặc giải không có trong nguồn: Match Data Operator đánh dấu trận hoặc giải `manual_only`; adapter không ghi dữ liệu nguồn vào trận đó (14_MATCH) |
| M8 | Mục chờ xác nhận quá `pred.held.alert_after_minutes = 60` phút sau trạng thái cuối: lượt dự đoán chuyển `held` (15_PRED) và ADM-02 hiện cảnh báo đỏ. ADM-02 khối Vận hành hiện số mục chờ, mục cũ nhất, số trận nhập tay sắp diễn ra trong 7 ngày và hạn mức gọi API còn lại của từng nguồn (football-data.org 10 lệnh/phút, API-Football 100 lệnh/ngày) |

## 19.4. Trạng thái

Áp D.0 (P-D1): client gửi lệnh, không gửi trạng thái đích; chuyển tiếp không hợp lệ → 409 `STATE_TRANSITION_INVALID`, ghi audit `denied`; mốc thời gian, audit, outbox cùng transaction.

**Nhân sự (`staff_users.status`)**

| Từ | Tới | Trigger, actor | Tác dụng phụ |
| --- | --- | --- | --- |
| (mới) | `invited` | Approval `staff_invite` được duyệt | Email link; audit `staff.invited` |
| `invited` | `active` | Người được mời kích hoạt (S9) | Lưu khóa; audit `staff.activated` |
| `invited` | `expired` | Quá `adm.invite.ttl_hours` hoặc sai mã 5 lần (job/hệ thống) | Hủy link |
| `active` | `disabled` | SA hoặc CO (offboarding); job không hoạt động; rà soát quyền | Thu hồi phiên, khóa, vai trò, phân công trực; outbox `staff.access_changed`; audit `staff.disabled` |
| `disabled` | `active` | Approval `staff_enable` | Phải đăng ký khóa mới trước khi dùng |
| `sealed` | `active` | Approval `break_glass` (chỉ tài khoản break-glass) | Báo SA, CO; audit `staff.break_glass_used` |
| `active` | `sealed` | Hết `adm.break_glass.ttl_minutes` hoặc lệnh kết thúc (chỉ break-glass) | Thu hồi phiên; tạo việc rà soát; audit `staff.break_glass_ended` |

**Approval (`approvals.status`)**: `pending` → `applied` (duyệt và thực thi thành công) | `failed` (validator hoặc xung đột version khi duyệt) | `rejected` (người duyệt) | `cancelled` (người đề xuất) | `expired` (job hoặc kiểm tại request). Mọi trạng thái khác `pending` là kết thúc.

**Phiên admin (`staff_sessions`)**: `active` → `expired` (idle, tối đa) | `revoked` (`logout`, `role_changed`, `disabled`, `mfa_reset`, `break_glass_sealed`, `security`).

**Vai trò (`staff_role_assignments`)**: `active` (có `granted_at`) → `revoked` (`revoked_at`, `revoked_by`, `revoke_reason`). Không sửa dòng đã thu hồi; cấp lại là dòng mới.

**Liên kết phụ huynh (`user_guardians`, bảng của 22)**: đang liên kết (`unlinked_at IS NULL`) → đã hủy (`unlinked_at`), do approval `guardian_change` hoặc `guardian_unlink` được duyệt, hoặc do người dùng từ 16 tuổi tự hủy (22). Không sửa dòng đã hủy; liên kết mới là dòng mới.

**Khóa liên quan tới tuổi** (ADM-06 hiển thị; trạng thái thuộc 10_AUTH, 18_MODR, 22):

| Khóa | Đặt khi | Gỡ khi |
| --- | --- | --- |
| `age_review_lock` | Hành động `age_review_lock` của 18_MODR (R9) | SL kết luận `confirmed` hoặc `dob_corrected` (R9); quá `auth.age_review.deadline_days` → `suspended` lý do `age_unverified` |
| Khóa chờ phụ huynh | R3 hạ tuổi xuống dưới 16 hoặc R7 hủy liên kết của trẻ dưới 16 tuổi, khi không còn phụ huynh liên kết | Phụ huynh hoàn tất luồng 22 §22.3 |

## 19.5. Màn hình

Quy tắc chung cho mọi màn ADM:
- Kiểm quyền server-side; nút thiếu quyền ẩn (HM-ADM-514). Gọi trực tiếp vẫn 403.
- Banner môi trường cố định (STAGING hoặc PRODUCTION), tên và vai trò của người đăng nhập, đồng hồ phiên còn lại; banner đỏ khi có break-glass đang mở.
- Bảng phân trang cursor, tối đa 100 dòng (03 §3.2); thời gian hiển thị theo Asia/Ho_Chi_Minh.
- Lệnh ghi mở sheet xác nhận: hậu quả, `reason_code`, ghi chú; sinh `Idempotency-Key` một lần cho mỗi ý định.
- UGC hiển thị text trơ; ảnh làm mờ; PII che theo D1.
- Trạng thái chung: loading skeleton; lỗi có "Thử lại" (chỉ với đọc hoặc lệnh có Idempotency-Key); 401 `ADM_SESSION_EXPIRED` về ADM-01; 401 `ADM_STEP_UP_REQUIRED` mở hộp chạm khóa; 403 hiện "Bạn không có quyền thực hiện thao tác này"; 409 hiện trạng thái mới nhất và tải lại.
- Chuỗi giao diện lấy từ bảng chuỗi (tiếng Việt).

| ID | Mục đích | Dữ liệu chính | Hành động → API | Quyền |
| --- | --- | --- | --- | --- |
| ADM-01 Đăng nhập + MFA | Vào portal; kích hoạt tài khoản | Nút "Đăng nhập bằng khóa bảo mật"; trang kích hoạt `/activate/{token}`: mã kích hoạt, đăng ký khóa, khai tài khoản app của mình (tùy chọn); step-up dạng hộp thoại | `POST /admin/auth/webauthn/options`, `/verify`; `POST /admin/staff/activations`; `POST /admin/auth/step-up/*`; `POST /admin/auth/logout`. Trạng thái: khóa sai; bị khóa 15 phút; link hết hạn; phiên hết hạn | Mọi nhân sự |
| ADM-02 Dashboard | Tình hình theo vai trò, tự làm mới mỗi `adm.dashboard.refresh_seconds = 60` (mới) giây | Khối An toàn (SL, MOD, CO): backlog theo S0–S3, case cũ nhất, số case sắp/quá SLA, bài chờ duyệt và bài quá 24 giờ, kháng nghị chờ, yêu cầu pháp lý mở và hạn gần nhất, phản hồi AI quá SLA, case liên quan người dưới 18 tuổi đang mở, case xem xét tuổi và tài khoản `age_review_lock` sắp hết hạn. Khối Vận hành (SA, TO, MO): health (tỷ lệ lỗi, p95 lớp admin, kết nối WS, queue lag), job lỗi, DLQ, độ tươi và hạn mức gọi API còn lại của từng nguồn dữ liệu trận, hàng chờ xác nhận kết quả (số mục, mục cũ nhất, cảnh báo đỏ khi quá 60 phút, M8), trận nhập tay trong 7 ngày tới, lượt dự đoán `held` quá `pred.held.alert_after_minutes = 60`, phòng trận hôm nay và cảnh báo thiếu moderator, trạng thái kill switch, chi phí LLM/SMS/cloud so với trần (DEC-040). Khối Ngưỡng pháp lý (SA, CO, AN): MAU pháp lý/1.000, lượt truy cập/10.000, người dùng beta/500, %, mức màu (< 80 xanh, 80–99 vàng, ≥ 100 đỏ), `legal.license.type`, lần tính cuối. Khối Trẻ em và thời gian chơi (SA, SL, CO, AN; `minr.dashboard.view`): số gộp theo P1–P3. Khối Gộp (mọi vai trò): DAU, MAU, đăng ký mới hôm nay (tách tự đăng ký và phụ huynh đăng ký). Khối của tôi: approval chờ tôi duyệt, rà soát quyền quá hạn, chỉ có 1 khóa. Không có khối thanh toán | Chỉ đọc; lối tắt tới màn tương ứng → `GET /admin/dashboard`, `GET /admin/legal-metrics` | `dashboard.view`; khối theo quyền |
| ADM-03 Hàng đợi báo cáo | Nhận và phân loại case (luật 18_MODR) | Lọc mức độ, loại đối tượng, reason, trạng thái, tuổi case, có trận đang live, có người dưới 18 tuổi (D8); sắp theo ưu tiên 18_MODR; cột SLA còn lại; người đang giữ khóa case | Nhận case, chuyển, mở ADM-04 → endpoint case của 18_MODR | `modr.case.read`, `modr.case.update` |
| ADM-04 Chi tiết case | Quyết định xử lý | Đối tượng (text, ảnh mờ), nhãn "Dưới 18 tuổi" của các bên (D8), snapshot tin đính kèm (DM), trích dòng thời gian phòng; danh sách báo cáo (người báo cáo che); lịch sử vi phạm và strike còn hiệu lực; gợi ý theo bậc strike; ghi chú nội bộ; trạng thái kháng nghị; audit của case | Hành động theo catalog 18_MODR (reason code, thời hạn bắt buộc), gồm `age_review_lock` (R9) và gắn nhãn `adults_only` (22 §22.7); bật xem người báo cáo (lý do); đề xuất ban (approval `modr_ban`); chuyển SL | `modr.*` theo ma trận |
| ADM-05 Kháng nghị | Xử lý kháng nghị một cấp | Quyết định gốc, nội dung kháng nghị, bằng chứng, hạn SLA | Giữ nguyên, đảo, giảm nhẹ (18_MODR); nút ẩn với người quyết định gốc, server trả 403 | `modr.appeal.decide` |
| ADM-06 Chi tiết người dùng | Tra cứu và hỗ trợ | Nickname, avatar, trạng thái, `age_band`, tuổi tài khoản, `age_review_lock` và hạn, khóa chờ phụ huynh, đang chờ xóa, số điện thoại che (người dưới 18 tuổi: ẩn hẳn, D9); số bài, bình luận; báo cáo nhận và đã gửi; strike, action; phiên và thiết bị (nền tảng, phiên bản app, lần cuối, số thiết bị có push active và quyền OS, không token). Người dưới 18 tuổi có thêm khung "Phụ huynh và bảo vệ trẻ em": liên kết phụ huynh hiện hành và đã hủy (R8, không có thông tin cá nhân của phụ huynh), lịch sử đồng ý của phụ huynh (mở bằng step-up), `minor_settings` (chỉ đọc), thời gian chơi hôm nay và giới hạn còn lại, yêu cầu hỗ trợ từ Khu vực phụ huynh | Bật xem PII (D2, D9); thu hồi phiên; mở case; khôi phục tài khoản; đổi số hỗ trợ; sửa ngày sinh; đề xuất đổi phụ huynh chính; đề xuất hủy liên kết; kết luận xem xét tuổi → `/admin/users/*` | `user.*`, `minr.guardian.*` theo ma trận |
| ADM-07 Chi tiết nội dung | Xem đủ ngữ cảnh một nội dung | Bài, bình luận, tin phòng, nhóm chat (metadata), trường hồ sơ; trạng thái, lịch sử `content_revisions`, ảnh mờ kèm trạng thái pipeline và điểm NSFW (không hiện ảnh khớp hash), nhãn `audience_restriction` và người gắn, nhãn "Dưới 18 tuổi" của tác giả (D8), lịch sử kiểm duyệt, case liên quan | Mở case, hành động theo 18_MODR → `GET /admin/content/{type}/{id}` | `modr.content.read` |
| ADM-08 Cấu hình và flag | Đổi tham số, flag, danh sách | Tab Tham số (theo nhóm, tìm key; giá trị, khoảng, lớp duyệt, chương sở hữu, version); tab Flag và kill switch (trạng thái, điều kiện bật, `CsamGate` và trạng thái nguồn hash cho `feature.comm.media_image.enabled`, bằng chứng shadow cho `feature.pred.auto_scoring.enabled`, mã [XNBN] cho `feature.pred.enabled` (X-03), `minr.ai.enabled_for_minors` (X-17), `minr.playtime.scope` (X-13); key cố định hiện khóa "Cố định ở MVP": `match.settle.auto_enabled = false`, `ai.llm.answer_model = claude-opus-5-5`); tab Danh sách (C11); tab Mã mời beta; tab Tài khoản review; tab Lịch sử; tab Chờ duyệt (diff, người đề xuất, hạn) | Đề xuất thay đổi, hoàn tác, duyệt, từ chối, dừng/chạy kill switch, tạo và thu hồi mã mời, xoay mã review → `/admin/config/*`, `/admin/approvals/*`, `/admin/ops/kill-switches/*`, `/admin/beta-invites`, `/admin/review-account/*` | `config.*`, `ops.kill.*`, `beta.invite.manage`, `review_account.manage` |
| ADM-09 Audit log | Tra cứu bất biến | Lọc actor, vai trò, action (tiền tố), target, kết quả, khoảng thời gian, `request_id`, `approval_id`; chi tiết dòng: diff `changes`, reason; trạng thái niêm phong theo giờ (đã niêm phong, đang chờ, lỗi xác minh) | Chỉ đọc; xuất CSV ≤ `adm.audit.export_max_rows = 10000` (mới) dòng → `GET /admin/audit-logs`, `POST /admin/audit-logs/exports`, `GET /admin/audit-seals` | `audit.read` (phạm vi theo vai trò), `audit.export` |
| ADM-10 Nhân sự, vai trò | Quản lý nhân sự | Danh sách: trạng thái, vai trò, số khóa, lần đăng nhập cuối, hạn rà soát; chi tiết: lịch sử vai trò, phiên đang mở; tài khoản break-glass (`sealed`/`active`) | Mời, đề xuất vai trò, thu hồi vai trò, vô hiệu hóa, đề xuất bật lại, reset khóa, hoàn tất rà soát, yêu cầu break-glass, thêm hoặc thu hồi khóa của mình → `/admin/staff/*`, `/admin/break-glass/*`, `/admin/me/credentials` | `staff.*`, `break_glass.*` |
| ADM-11 Dữ liệu trận, job | Xác nhận kết quả, nhập tay và vận hành dữ liệu trận (luật 14_MATCH, 19.3.7) và job chung | Tab mặc định "Chờ xác nhận kết quả": mục theo M1–M3, sắp theo thời điểm kết thúc, đồng hồ đếm từ trạng thái cuối (đỏ khi quá 60 phút), tỷ số từng nguồn tách 90 phút/hiệp phụ/luân lưu, trạng thái so sánh, người nhập (trận nhập tay). Tab "Trận": trận theo nguồn (football-data.org, API-Football, nhập tay), trạng thái, độ tươi, nhãn "có thể trễ" của tỷ số trực tiếp, case mở, truy vết. Tab "Nhập tay": tạo và sửa trận `source = manual`, nhập tỷ số (M6). Tab "Sửa kết quả": override chờ duyệt và lịch sử revision. Tab "Nguồn": hạn mức gọi API còn lại, lỗi gần nhất, giải mỗi nguồn phủ, giải và trận `manual_only` (M7). Tab "Job": job lỗi và sự kiện outbox `dead` toàn hệ thống. Không có tab đội hình hay diễn biến | Xác nhận kết quả (M4); nhập tay (M6); đề xuất, duyệt, từ chối sửa kết quả (M5); đánh dấu `manual_only`; đồng bộ lại; liên kết đội/giải → endpoint admin của 14_MATCH; chạy lại job, phát lại sự kiện dead → `/admin/ops/jobs/*`, `/admin/ops/dead-events/*` | `match.*`, `ops.jobs`; nút "Xác nhận" ẩn với người đã nhập tay trận đó |
| ADM-12 Vận hành dự đoán | Theo 15_PRED 15.5 | Lượt theo trạng thái, nguồn, revision, resolution, luật, mùa, cờ nghi vấn, bằng chứng gate shadow | Theo 15_PRED 15.6; nút duyệt ẩn với người đề xuất | `pred.*` |
| ADM-13 Phản hồi AI và KB | Theo 16_AI 16.5 | Ba khu: hàng đợi phản hồi (SLA), KB (soạn, duyệt, phiên bản, quá hạn rà), vận hành AI (model cố định `claude-opus-5-5`, số câu, chi phí so với trần, kill switch, cache hit, tỷ lệ `no_source`, eval gần nhất, trạng thái `minr.ai.enabled_for_minors` và số câu ở chế độ trẻ em khi đã bật) | Theo 16_AI 16.6; kill switch AI theo C10; không có thao tác đổi model | `ai.*`; moderator chỉ thấy báo cáo `inappropriate` |
| ADM-15 Yêu cầu pháp lý | Nghĩa vụ pháp lý | Tab Cơ quan có thẩm quyền (quy trình và hạn ở 18_MODR): loại, cơ quan, kênh, `received_at`, `deadline_at`, trạng thái, người xử lý, bằng chứng; tab DSR (20_PRIV): loại, người gửi (chính người dùng hoặc phụ huynh thay con), `due_at` đếm ngược, cảnh báo còn 2 ngày; tab Kho pháp lý: tra theo `subject_user_id`; tab Ngưỡng pháp lý: snapshot theo tháng, xuất CSV | Thực thi gỡ, đề xuất `legal_disclosure`; tiếp nhận, gia hạn một lần, hoàn tất, từ chối DSR; đọc kho pháp lý (audit mỗi lần) → `/admin/legal-requests/*` (18_MODR), `/admin/dsr-requests/*`, `/admin/legal-vault/*`, `/admin/legal-metrics` | `legal.*`, `dsr.manage` |
| ADM-16 Kiểm duyệt trước | Duyệt nội dung bị giữ (luật 18_MODR, 12_COMM R11) | Bài `pending_moderation` (kể cả bài có ảnh `pending_review`), avatar và ảnh nhóm `pending_review`; bài quá `modr.premod.max_pending_hours = 24` lên đầu; lý do giữ; ảnh mờ | Duyệt hoặc từ chối kèm reason; quyết định áp cho bài và mọi ảnh của bài | `modr.premod.decide` |
| ADM-17 Match Room trực tiếp | Lên lịch và điều hành phòng (luật 13_CHAT) | Danh sách trận 14 ngày tới: phòng bật/tắt, moderator phân công, cảnh báo thiếu điều kiện HM-ROOM-203; console phòng: header trận và tỷ số, số người xem, tin/giây so với `room.rate.max_messages_per_second = 20`, slow mode hiện tại, dòng thời gian gồm tin đã gỡ, báo cáo của phòng. Làm mới bằng REST mỗi `adm.live_console.poll_seconds = 2` (mới) giây với `after_seq` | Bật/tắt phòng, phân công trực, chỉnh slow mode 0–120, "Slow mode khẩn" (`room.slow_mode.emergency_seconds = 60`), gỡ tin, mute (`room.moderator_mute.durations`), đóng phòng (sheet "không mở lại được") → endpoint admin 13_CHAT 13.6 và `POST /admin/moderation-actions` (18_MODR) | `room.manage`, `room.moderate` |

## 19.6. API và realtime

Prefix `/api/v1/admin`, audience `admin`, chỉ từ `adm.network.allowlist`, phiên cookie qua BFF. Lệnh ghi: `Idempotency-Key` bắt buộc, `reason_code`, audit cùng transaction (HM-ADM-503). Rate limit lớp `adm`: `ratelimit.admin.per_minute = 300` mỗi nhân sự (P-F F.4). Danh sách tối đa 100. NFR lớp c4_admin theo 03 §3.12. Step-up (S) theo S6. Request/response đầy đủ sinh vào OpenAPI ở slice 03 (31_PROC).

| Method, path | Permission | Request chính | Response chính | Lỗi riêng | Idem |
| --- | --- | --- | --- | --- | --- |
| POST /admin/auth/webauthn/options; POST /admin/auth/webauthn/verify | anon (allowlist) | —; assertion | challenge; set cookie, `{staff, roles, permissions, session_expires_at}` | 401 `ADM_WEBAUTHN_FAILED`; 429 `RATE_LIMITED` (S7) | — |
| POST /admin/auth/step-up/options, /verify | phiên | assertion | `last_auth_at` | 401 `ADM_WEBAUTHN_FAILED` | — |
| POST /admin/auth/logout; GET /admin/me | phiên | — | 204; staff, roles, permissions, `declared_user_id` | — | nat |
| POST /admin/staff/activations | token mời | `{token, activation_code, attestation, declared_user_id?}` | staff `active` | 422 `ADM_INVITE_INVALID` | IK |
| POST, DELETE /admin/me/credentials[/{id}] | phiên (S) | attestation | khóa | 409 khi xóa khóa cuối | IK; nat |
| GET /admin/staff; GET /admin/staff/{id} | `staff.read` | lọc trạng thái, vai trò | staff, vai trò, khóa (không public key), phiên | — | — |
| POST /admin/staff/invites | `staff.manage` (S) | `{email, display_name, roles[]}` | 202 approval `staff_invite` | 409 email đã có | IK |
| POST /admin/staff/{id}/roles | `staff.manage` (S) | `{role_code, scope?}` | 202 approval `role_grant` | 403 `ADM_SELF_ROLE_CHANGE`; 409 đã có | IK |
| DELETE /admin/staff/{id}/roles/{role_code} | `staff.manage` (S) | reason | 204 | 409 `ADM_LAST_SUPER_ADMIN`; 403 `ADM_SELF_ROLE_CHANGE` | nat |
| POST /admin/staff/{id}/disable; /enable; /mfa-reset | `staff.manage` (CO chỉ disable) (S) | reason | 200; 202 approval | 409 `ADM_LAST_SUPER_ADMIN` | IK |
| GET /admin/access-reviews; POST /admin/access-reviews/{staff_id}/complete | SA, CO (S) | `{decision: keep\|revoke_roles[]}` | review | — | IK |
| POST /admin/break-glass/requests; POST /admin/break-glass/end | `break_glass.request` (S) | reason | 202 approval; 204 | 409 đang mở | IK |
| GET /admin/approvals; GET /admin/approvals/{id} | người đề xuất hoặc có quyền duyệt loại đó | lọc `type`, `status`, `mine` | approval, diff, bằng chứng, `payload_hash` | 404 | — |
| POST /admin/approvals/{id}/approve, /reject, /cancel | quyền duyệt; người đề xuất (cancel) (S) | `{note}` | approval sau quyết định, kết quả thực thi | 403 `ADM_SELF_APPROVAL`; 409 `ADM_APPROVAL_NOT_PENDING`, `ADM_APPROVAL_EXPIRED`, mã validator của module | IK |
| GET /admin/config?prefix=; GET /admin/config/changes | `config.read` | lọc | entries kèm metadata registry, `version`, `ETag`; lịch sử | — | — |
| POST /admin/config/changes | `config.request` (S) | `{key, new_value, base_version, reason_code, reason_note, evidence_ref?}` | 201 `applied` (single) hoặc 202 approval (dual) | 422 `ADM_CONFIG_OUT_OF_RANGE`, `ADM_EVIDENCE_REQUIRED`, `VALIDATION_FAILED`; 409 `ADM_CONFIG_VERSION_CONFLICT`, `ADM_APPROVAL_PENDING_EXISTS`, mã validator | IK |
| POST /admin/ops/kill-switches/{key} | `ops.kill.stop` / `ops.kill.resume` (S) | `{state: stopped\|running, reason_code, note}` | trạng thái mới | 403 khi chạy lại không phải SA | IK |
| GET /admin/ops/jobs?status=failed; POST /admin/ops/jobs/{id}/retry; GET /admin/ops/dead-events; POST /admin/ops/dead-events/{id}/replay | `ops.jobs` | — | job, sự kiện | 409 job không ở `failed` | IK |
| GET, POST /admin/beta-invites; POST /admin/beta-invites/{id}/revoke | `beta.invite.manage` (S) | `{count ≤ 100, max_uses, expires_at}` | mã hiện một lần | 422 | IK |
| POST /admin/review-account/rotate-code | `review_account.manage` (S) | reason | mã mới hiện một lần | — | IK |
| GET /admin/audit-logs; GET /admin/audit-seals | `audit.read` | lọc 19.5 ADM-09, cursor | dòng audit trong phạm vi vai trò | 400 khoảng > 92 ngày | — |
| POST /admin/audit-logs/exports | `audit.export` (S) | bộ lọc | file CSV qua bucket `exports`, hạn 24 giờ | 422 vượt `adm.audit.export_max_rows` | IK |
| GET /admin/dashboard; GET /admin/legal-metrics?month= | `dashboard.view` (khối Trẻ em và thời gian chơi cần thêm `minr.dashboard.view`); `legal.thresholds.view` | — | khối theo quyền, chỉ số gộp (ô nhỏ trả `"<5"`, P2); snapshot | — | — |
| GET /admin/users?q=; GET /admin/users/{id} | `user.read` | `q` ≥ 3 ký tự hoặc UUID hoặc E.164 (`user.search.phone`) | danh sách đã che; chi tiết ADM-06 | 422 `q` ngắn | — |
| POST /admin/users/{id}/pii-reveal | `user.pii.reveal` (S) | `{fields[], reason_code, note, case_id?, legal_request_id?, dsr_request_id?}`; `fields` gồm cả `guardian.full_name`, `guardian.birth_date`, `guardian.phone` (chỉ CO, D9) | giá trị trường | 422 `ADM_REASON_REQUIRED`; 403 trường ngoài quyền; 403 `ADM_MINOR_DATA_RESTRICTED`; 403 `ADM_CONFLICT_OF_INTEREST` | IK |
| POST /admin/users/{id}/sessions/revoke | `user.session.revoke` (S) | reason | số phiên bị thu hồi (10_AUTH, `revoke_reason = admin`) | — | IK |
| POST /admin/users/{id}/recovery; POST /admin/users/{id}/phone-assist | `user.support.request` (S) | `{claimant_user_id, evidence, reason_code}` | 202 approval | 409 `ADM_RECOVERY_CLAIMANT_NOT_EMPTY`, `STATE_TRANSITION_INVALID` | IK |
| POST /admin/users/{id}/birth-date-corrections | `user.support.request` (S) | `{birth_date, evidence_note}` | 200 (ít tuổi hơn; `age_band` mới, `guardian_required` nếu bị khóa chờ phụ huynh) hoặc 202 approval | 409 `ADM_DOB_CORRECTION_LIMIT` | IK |
| GET /admin/users/{id}/guardian | `minr.guardian.read` (S) | — | liên kết hiện hành và đã hủy `{relationship, linked_at, unlinked_at, guardian_ref}` (không PII), `guardian_consents[]` `{consent_type, action, document_version, occurred_at}`, yêu cầu hỗ trợ từ Khu vực phụ huynh | 404 khi không phải tài khoản có phụ huynh | — |
| POST /admin/users/{id}/guardian-change | `minr.guardian.change.request` (S) | `{new_guardian_registration_id, evidence, reason_code}` | 202 approval `guardian_change` | 409 `ADM_GUARDIAN_NOT_VERIFIED`, `ADM_GUARDIAN_CHILD_LIMIT`, `ADM_APPROVAL_PENDING_EXISTS` | IK |
| POST /admin/users/{id}/guardian-unlink | `minr.guardian.change.request` (S) | `{evidence, reason_code}` | 202 approval `guardian_unlink` | 409 không có liên kết; `ADM_APPROVAL_PENDING_EXISTS` | IK |
| POST /admin/users/{id}/age-review/resolve | `user.age_review.resolve` (S) | `{outcome: confirmed\|dob_corrected, note}` | trạng thái khóa sau kết luận | 409 `STATE_TRANSITION_INVALID` (không có `age_review_lock`) | IK |
| GET /admin/content/{type}/{id} | `modr.content.read` | `type` ∈ {post, comment, room_message, conversation, profile} | nội dung, revisions, media (mờ), lịch sử | 404; không hỗ trợ đọc tin DM ngoài snapshot báo cáo | — |
| GET /admin/dsr-requests; POST /admin/dsr-requests/{id}/acknowledge, /extend, /complete, /reject | `dsr.manage` (S) | `{note, extended_until?}` | `dsr_requests` (20_PRIV) | 409 `STATE_TRANSITION_INVALID`; gia hạn lần hai 409 | IK |
| GET /admin/legal-vault/records?subject_user_id= | `legal.vault.read` (S) | `legal_request_id` bắt buộc | `legal_hold_records` (20_PRIV), giải mã theo trường | 422 thiếu `legal_request_id` | — |

Endpoint admin của miền khác (định nghĩa ở chương sở hữu, permission theo ma trận 19.3.2): case, action, kháng nghị, kiểm duyệt trước, yêu cầu pháp lý, bằng chứng (18_MODR); `/admin/fixtures/{id}/room`, `/admin/rooms/*` (13_CHAT 13.6); `/admin/match/*` (14_MATCH 14.6, gồm hàng chờ và lệnh xác nhận kết quả, tạo và sửa trận nhập tay, nhập tỷ số, đánh dấu `manual_only`, override `result`; permission `match.result.confirm`, `match.manual.manage`, `match.override.*` theo 19.3.2); `/admin/prediction*` (15_PRED 15.6); `/admin/ai/*` (16_AI 16.6; `POST /admin/ai/kill-switch` kiểm `ops.kill.stop`/`ops.kill.resume`).

**Mã lỗi ADM** (tiền tố `ADM_`, thêm vào registry lỗi 03): 401 `ADM_SESSION_EXPIRED`, `ADM_STEP_UP_REQUIRED`, `ADM_WEBAUTHN_FAILED`; 403 `ADM_SELF_APPROVAL`, `ADM_SELF_ROLE_CHANGE`, `ADM_CONFLICT_OF_INTEREST`, `ADM_MINOR_DATA_RESTRICTED`; 409 `ADM_APPROVAL_NOT_PENDING`, `ADM_APPROVAL_EXPIRED`, `ADM_APPROVAL_PENDING_EXISTS`, `ADM_CONFIG_VERSION_CONFLICT`, `ADM_LAST_SUPER_ADMIN`, `ADM_RECOVERY_CLAIMANT_NOT_EMPTY`, `ADM_DOB_CORRECTION_LIMIT`, `ADM_GUARDIAN_NOT_VERIFIED`, `ADM_GUARDIAN_CHILD_LIMIT`; 422 `ADM_REASON_REQUIRED`, `ADM_CONFIG_OUT_OF_RANGE`, `ADM_EVIDENCE_REQUIRED`, `ADM_INVITE_INVALID`.

Realtime: admin không dùng WebSocket ở MVP. ADM-17 poll REST (`adm.live_console.poll_seconds`); ADM-02 làm mới theo `adm.dashboard.refresh_seconds`.

## 19.7. Dữ liệu

Quy ước DDL theo 03 §3.6 và P-G G.1. `config_entries`, `feature_flags` thuộc 03 §3.7; ADM chỉ ghi qua `ConfigService`. Bảng dưới đây do chương này sở hữu.

```sql
CREATE TABLE staff_users (
  id uuid PRIMARY KEY,
  email_normalized text NOT NULL UNIQUE, display_name text NOT NULL CHECK (char_length(display_name) BETWEEN 1 AND 80),
  status text NOT NULL CHECK (status IN ('invited','active','disabled','expired','sealed')),
  is_break_glass boolean NOT NULL DEFAULT false,
  declared_user_id uuid,                       -- tài khoản app của chính nhân sự (HM-ADM-513), không FK
  mfa_enrolled_at timestamptz, last_login_at timestamptz,
  disabled_at timestamptz, disabled_reason text,
  created_by uuid REFERENCES staff_users(id), created_at timestamptz NOT NULL, version integer NOT NULL DEFAULT 1,
  CHECK (NOT is_break_glass OR status IN ('sealed','active'))
);
CREATE TABLE staff_webauthn_credentials (
  id uuid PRIMARY KEY, staff_id uuid NOT NULL REFERENCES staff_users(id),
  credential_id bytea NOT NULL UNIQUE, public_key bytea NOT NULL, sign_count bigint NOT NULL,
  aaguid uuid, transports text[], label text,
  created_at timestamptz NOT NULL, last_used_at timestamptz, revoked_at timestamptz
);
CREATE TABLE staff_invites (
  id uuid PRIMARY KEY, staff_id uuid NOT NULL REFERENCES staff_users(id),
  token_hash bytea NOT NULL UNIQUE, activation_code_hash bytea NOT NULL,
  failed_attempts smallint NOT NULL DEFAULT 0, expires_at timestamptz NOT NULL,
  used_at timestamptz, approval_id uuid NOT NULL
);
CREATE TABLE staff_sessions (
  id uuid PRIMARY KEY, staff_id uuid NOT NULL REFERENCES staff_users(id),
  created_at timestamptz NOT NULL, last_activity_at timestamptz NOT NULL, last_auth_at timestamptz NOT NULL,
  expires_at timestamptz NOT NULL, revoked_at timestamptz, revoke_reason text,
  ip inet NOT NULL, user_agent_hash bytea
);
CREATE TABLE role_permissions (               -- seed bằng migration; đổi qua CR
  role_code text NOT NULL, permission text NOT NULL, condition jsonb,
  PRIMARY KEY (role_code, permission)
);
CREATE TABLE staff_role_assignments (
  id uuid PRIMARY KEY, staff_id uuid NOT NULL REFERENCES staff_users(id),
  role_code text NOT NULL CHECK (role_code IN ('super_admin','safety_lead','moderator','compliance_officer',
    'content_editor','match_operator','analyst','tech_ops')),
  scope jsonb, granted_by uuid NOT NULL REFERENCES staff_users(id), approved_by uuid REFERENCES staff_users(id),
  approval_id uuid, granted_at timestamptz NOT NULL,
  revoked_at timestamptz, revoked_by uuid REFERENCES staff_users(id), revoke_reason text,
  CHECK (granted_by <> staff_id),
  CHECK (approved_by IS NULL OR approved_by NOT IN (staff_id, granted_by))
);
CREATE UNIQUE INDEX uq_staff_role_active ON staff_role_assignments (staff_id, role_code) WHERE revoked_at IS NULL;
CREATE TABLE approvals (
  id uuid PRIMARY KEY,
  type text NOT NULL CHECK (type IN ('config_change','staff_invite','role_grant','staff_enable','staff_mfa_reset',
    'break_glass','account_recovery','phone_change_assist','birth_date_age_up','legal_disclosure',
    'modr_ban','modr_evidence_open','guardian_change','guardian_unlink')),
  target_type text NOT NULL, target_id text NOT NULL,          -- key cấu hình là text
  payload jsonb NOT NULL, payload_hash bytea NOT NULL, evidence_ref text,
  requested_by uuid NOT NULL REFERENCES staff_users(id), requested_at timestamptz NOT NULL,
  reason_code text NOT NULL, reason_note text,
  status text NOT NULL CHECK (status IN ('pending','applied','failed','rejected','cancelled','expired')),
  decided_by uuid REFERENCES staff_users(id), decided_at timestamptz, decision_note text,
  failure_code text, expires_at timestamptz NOT NULL,
  CHECK (decided_by IS NULL OR decided_by <> requested_by)
);
CREATE UNIQUE INDEX uq_approval_pending ON approvals (type, target_type, target_id) WHERE status = 'pending';
CREATE INDEX ix_approval_queue ON approvals (status, type, expires_at);
CREATE TABLE config_changes (                  -- lịch sử áp dụng, append-only
  id uuid PRIMARY KEY, key text NOT NULL, old_value jsonb, new_value jsonb NOT NULL,
  from_version integer NOT NULL, to_version integer NOT NULL,
  change_approval text NOT NULL CHECK (change_approval IN ('single','dual','kill_switch')),
  requested_by uuid NOT NULL, approved_by uuid, approval_id uuid,
  reason_code text NOT NULL, evidence_ref text, applied_at timestamptz NOT NULL
);
CREATE INDEX ix_config_changes_key ON config_changes (key, applied_at DESC);
CREATE TABLE audit_logs (                      -- P-G G.3 + approval_id
  id uuid PRIMARY KEY, occurred_at timestamptz NOT NULL,
  actor_type text NOT NULL CHECK (actor_type IN ('user','staff','system')), actor_id uuid, actor_roles text[],
  action text NOT NULL, target_type text, target_id text,
  result text NOT NULL CHECK (result IN ('success','denied','failed')),
  reason_code text, reason_note text, changes jsonb,           -- không PII thô, không secret
  request_id uuid, session_id uuid, approval_id uuid,
  row_hash bytea NOT NULL
);
CREATE INDEX ix_audit_target ON audit_logs (target_type, target_id, occurred_at);
CREATE INDEX ix_audit_actor ON audit_logs (actor_id, occurred_at);
CREATE INDEX ix_audit_action ON audit_logs (action, occurred_at);
CREATE TABLE audit_seals (
  hour_start timestamptz PRIMARY KEY, row_count integer NOT NULL, root_hash bytea NOT NULL,
  prev_root_hash bytea, object_key text NOT NULL, sealed_at timestamptz NOT NULL,
  last_verified_at timestamptz, verify_status text NOT NULL CHECK (verify_status IN ('ok','mismatch','pending'))
);
CREATE TABLE legal_metric_snapshots (
  month date NOT NULL, metric text NOT NULL CHECK (metric IN ('legal_mau','legal_visits','beta_active_users')),
  value integer NOT NULL, threshold integer NOT NULL, computed_at timestamptz NOT NULL,
  is_final boolean NOT NULL DEFAULT false, alerted_levels smallint[] NOT NULL DEFAULT '{}',
  PRIMARY KEY (month, metric)
);
```

| Bảng | Ràng buộc nghiệp vụ dựa vào | Lưu giữ |
| --- | --- | --- |
| `audit_logs`, `config_changes`, `audit_seals` | REVOKE UPDATE, DELETE, TRUNCATE khỏi role ứng dụng; trigger từ chối sửa. `audit_seals` ghi gốc băm vào bucket `audit-seals` (Object Lock, 03 §3.9); job xác minh hằng ngày, `mismatch` → cảnh báo S1 và audit `audit.seal_verification_failed` | Vĩnh viễn (`audit.retention_days = 0`, 20_PRIV) |
| `approvals` | A1 CHECK; partial unique A7 | Vĩnh viễn |
| `staff_*`, `role_permissions` | `role_permissions` chỉ đổi bằng migration (CR) | Giữ dòng; `staff_sessions` 400 ngày (`ops.logs.security_retention_days`) |
| `legal_metric_snapshots` | Snapshot `is_final` bất biến (L4) | 5 năm |

## 19.8. Sự kiện miền, thông báo, analytics

| Sự kiện (outbox) | Payload | Consumer |
| --- | --- | --- |
| `config.changed` | `keys[]`, `version` | Mọi node (xóa cache cấu hình, 03 §3.7), 17_NOTI, 16_AI |
| `staff.access_changed` | `staff_id`, `kind` ∈ {role_granted, role_revoked, disabled, mfa_reset, sealed} | Xóa `perm:{staff_id}`, thu hồi phiên admin |
| `legal.threshold_reached` | `metric`, `month`, `level` | Kênh cảnh báo vận hành (03 §3.11) |
| `guardian.link_changed` | `child_user_id`, `kind` ∈ {changed, unlinked}, `approval_id` | 22_MINR (SMS phụ huynh theo HM-MINR-106, thu hồi phiên phụ huynh cũ, khóa chờ phụ huynh khi trẻ dưới 16 tuổi), 10_AUTH (danh sách hồ sơ ở AUTH-17) |

Audit action do chương này sở hữu: `staff.bootstrap`, `staff.invited`, `staff.activated`, `staff.login`, `staff.login_failed`, `staff.logout`, `staff.step_up`, `staff.credential_added`, `staff.credential_revoked`, `staff.mfa_reset`, `staff.role_granted`, `staff.role_revoked`, `staff.disabled`, `staff.enabled`, `staff.break_glass_used`, `staff.break_glass_ended`, `staff.access_review_completed`, `staff.user_viewed`, `staff.user_pii_viewed`, `staff.session_revoked`, `approval.requested`, `approval.applied`, `approval.failed`, `approval.rejected`, `approval.cancelled`, `approval.expired`, `config.change_requested`, `config.change_applied`, `ops.kill_switch_changed`, `ops.job_retried`, `ops.dlq_replayed`, `audit.viewed`, `audit.exported`, `audit.seal_verification_failed`, `account.recovered`, `account.phone_assisted`, `account.birth_date_corrected`, `account.guardian_changed`, `account.guardian_unlinked`, `account.age_review_resolved`, `staff.guardian_viewed`, `beta.invites_created`, `beta.invite_revoked`, `review_account.code_rotated`, `legal.vault_read`, `legal.threshold_alerted`, `dsr.status_changed`. Action của miền khác (`modr.*`, `match.*` gồm xác nhận và nhập tay kết quả, `pred.*`, `ai.*`, `room.*`, `minr.*`) khai ở chương sở hữu, ghi vào cùng `audit_logs`. `staff.user_pii_viewed` có thêm trường `subject_is_minor` và `subject_type` (`user`, `guardian`) (D9).

Thông báo người dùng: chương này không định nghĩa loại mới. Thao tác admin kích hoạt thông báo qua sự kiện của chương sở hữu: thu hồi phiên → `security.sessions_revoked`; khôi phục, đổi số hỗ trợ → `security.phone_changed` (17_NOTI); sửa ngày sinh làm đổi nhóm tuổi → loại thông báo đổi nhóm tuổi (17_NOTI, 22); đổi hoặc hủy liên kết phụ huynh → SMS giao dịch tới phụ huynh (HM-MINR-106). Analytics: không ghi sự kiện T1 cho nhân sự; số liệu dashboard lấy từ T0 (21_ANL); khối trẻ em lấy từ view gộp (P2).

## 19.9. Cấu hình

| Key | Giá trị | Đơn vị | Khoảng cho phép | Lớp duyệt |
| --- | --- | --- | --- | --- |
| `adm.session.idle_timeout_minutes` | 15 | phút | 5–30 | dual |
| `adm.session.live_console_idle_timeout_minutes` (mới) | 60 | phút | 15–120 | dual |
| `adm.session.max_hours` | 8 | giờ | 4–12 | dual |
| `adm.stepup.max_age_minutes` | 10 | phút | 1–15 | dual |
| `adm.login.max_failures` (mới) | 5 | lần/15 phút | 3–10 | dual |
| `adm.login.lock_minutes` (mới) | 15 | phút | 5–60 | dual |
| `adm.mfa.max_credentials` (mới) | 5 | khóa | 2–10 | dual |
| `adm.network.allowlist` (mới) | IP ra của VPN doanh nghiệp (nhập khi dựng môi trường) | danh sách CIDR | ≥ 1 mục | dual |
| `adm.invite.ttl_hours` (mới) | 24 | giờ | 1–72 | dual |
| `adm.offboarding.revoke_hours` | 4 | giờ | 1–24 | dual |
| `adm.staff.inactive_disable_days` (mới) | 60 | ngày | 30–90 | dual |
| `adm.access_review.interval_days` | 90 | ngày | 30–180 | dual |
| `adm.super_admin.min_active` (mới) | 2 | người | 2–5 | dual |
| `adm.break_glass.ttl_minutes` | 60 | phút | 15–240 | dual |
| `adm.break_glass.request_ttl_minutes` (mới) | 30 | phút | 10–120 | dual |
| `adm.break_glass.review_business_days` | 2 | ngày làm việc | 1–5 | dual |
| `adm.approval.pending_ttl_hours` (mới) | 24 | giờ | 4–72 | dual |
| `adm.recovery.claimant_max_age_days` (mới) | 30 | ngày | 7–90 | dual |
| `adm.pii_reveal.display_seconds` (mới) | 60 | giây | 15–300 | dual |
| `adm.audit.export_max_rows` (mới) | 10000 | dòng | 1000–50000 | dual |
| `adm.dashboard.refresh_seconds` (mới) | 60 | giây | 15–300 | single |
| `adm.dashboard.min_cell_count` (mới) | 5 | tài khoản | 3–20 | single |
| `adm.live_console.poll_seconds` (mới) | 2 | giây | 1–10 | single |
| `adm.legal_metrics.compute_interval_minutes` (mới) | 60 | phút | 15–1440 | single |
| `legal.thresholds.alert_pct` (mới) | 80 | % | 50–95 | dual |

Tham chiếu (định nghĩa ở chương khác): `cache.staff_permissions.ttl_seconds = 60` (03), `ratelimit.admin.per_minute = 300` (03, lớp `adm`), `config.refresh_interval_seconds = 30` (03), `audit.retention_days = 0` (20_PRIV), `legal.thresholds.regular_users_per_month = 1000`, `legal.thresholds.visits_per_month = 10000`, `legal.license.type` (20_PRIV), `beta.max_active_users = 500` (10_AUTH), `auth.dob.age_up_corrections_max = 1`, `auth.age_review.deadline_days = 14` (10_AUTH), `pred.held.alert_after_minutes = 60`, `pred.result.final_after_hours = 72` (15_PRED), `room.slow_mode.emergency_seconds = 60`, `room.moderator_mute.durations` (13_CHAT), `match.settle.auto_enabled = false` (14_MATCH, cố định ở MVP), `match.override.pending_ttl_hours = 24` (14_MATCH), `ai.llm.answer_model = claude-opus-5-5` (16_AI, cố định), `minr.guardian.max_children = 5`, `minr.playtime.scope = whole_app`, `minr.playtime.per_game_minutes = 60`, `minr.playtime.daily_total_minutes = 180`, `minr.playtime.reminder_interval_minutes = 30`, `minr.ai.enabled_for_minors = false` (22_MINR).

## 19.10. Bảo mật, quyền riêng tư, chống lạm dụng

| Mối đe dọa | Biện pháp |
| --- | --- |
| Chiếm tài khoản nhân sự | WebAuthn phần cứng có UV, không mật khẩu, không SMS; network allowlist; idle 15 phút; step-up; khóa sau 5 lần sai; cảnh báo on-call |
| Lạm quyền nội bộ | RBAC tối thiểu (19.3.2); 4-eyes; COI (HM-ADM-513); PII che mặc định; audit cả việc đọc; rà soát 90 ngày; SA không có quyền kiểm duyệt hay xem PII |
| Tự phong quyền (HM-GOV-007) | DB CHECK `granted_by <> staff_id`, approval A1; `role_permissions` chỉ đổi bằng migration; không API người dùng nào chạm vai trò |
| Sửa dấu vết | Audit append-only, `row_hash`, niêm phong theo giờ vào Object Lock, xác minh hằng ngày |
| CSRF, XSS ở admin | Cookie SameSite=Strict, CSRF token, kiểm `Origin`; CSP nonce, `object-src 'none'`, `frame-ancestors 'none'`; UGC text trơ, không `dangerouslySetInnerHTML` |
| IDOR | Quyền kiểm ở service theo đối tượng (phòng được phân công, case của mình, trường PII theo vai trò); UUID không phải phân quyền |
| Lộ dữ liệu cá nhân | Không xuất hàng loạt; kho pháp lý chỉ CO, có `legal_request_id`; giá trị PII không vào log, Sentry hay audit; ảnh CSAM không bao giờ hiện trong màn thường |
| Lộ dữ liệu trẻ em và phụ huynh | D9: vai trò hỗ trợ chỉ thấy `age_band`; chỉ CO bật xem, gắn case S0/S1, yêu cầu pháp lý hoặc DSR, cảnh báo SA và CO mỗi lần; tìm theo số phụ huynh chỉ CO; dashboard chỉ số gộp, ô nhỏ hiện "< 5" |
| Chiếm quyền phụ huynh qua hỗ trợ | Đổi phụ huynh cần phụ huynh mới tự xác thực OTP và đồng ý (22 §22.3), 4-eyes SL → CO, SMS tới cả hai phụ huynh; không nhận ảnh giấy tờ |
| Kết quả trận sai hoặc bị sửa trái phép | Không chốt tự động; một Match Data Operator xác nhận có step-up; kết quả nhập tay cần người xác nhận khác người nhập; sửa sau xác nhận 4-eyes với SA; mọi bước có audit |
| Mất quyền truy cập (khóa hỏng, nghỉ việc) | ≥ 2 SA; reset khóa 4-eyes; break-glass niêm phong hai người |

Dữ liệu nhân sự (email, IP phiên) là dữ liệu cá nhân của nhân sự: dùng cho bảo mật, giữ theo 19.7, nêu trong quy chế nội bộ. Người phụ trách nội dung có quốc tịch Việt Nam (DEC-021) là yêu cầu tuyển dụng, không kiểm trong hệ thống.

## 19.11. Acceptance criteria và test case

| AC | Given | When | Then |
| --- | --- | --- | --- |
| AC-ADM-01 | Ma trận 19.3.2 đã seed | Mỗi vai trò gọi mỗi endpoint admin (của chương này và các chương khác) | Chỉ ô được phép trả 2xx; còn lại 403; 100% ô có TC |
| AC-ADM-02 | Một lệnh ghi admin bất kỳ | Thực hiện có và không có `reason_code`; thử UPDATE/DELETE `audit_logs` bằng mọi role DB của ứng dụng | Thiếu reason → 422 `ADM_REASON_REQUIRED`; có thì audit đủ actor, vai trò, action, target, reason, thời điểm, `request_id`; sửa/xóa audit bị từ chối |
| AC-ADM-03 | Nhân sự `invited` chưa đăng ký khóa | Gọi bất kỳ API admin | 401; chỉ kích hoạt được bằng link + mã + khóa FIDO2; không có đường mật khẩu, SMS, TOTP |
| AC-ADM-04 | Người dùng app hoặc nhân sự vai trò thấp | Tự đổi vai trò, tự duyệt vai trò của mình, gọi `/admin/*` bằng token app | 403 `ADM_SELF_ROLE_CHANGE` / 401; không thay đổi dữ liệu |
| AC-ADM-51 | Moderator xem case | Bật xem người báo cáo hoặc PII thiếu lý do; rồi có lý do | 422; có lý do thì trả giá trị, audit ghi trường và lý do, không ghi giá trị |
| AC-ADM-11 | Request từ IP ngoài `adm.network.allowlist` | Mở portal, gọi `/api/v1/admin/me` | 404 tại ingress |
| AC-ADM-12 | Phiên hoạt động lần cuối lúc T | Gọi API lúc T+14:59 và T+15:01 | Lần 1 thành công; lần 2 401 `ADM_SESSION_EXPIRED`. Phiên tạo lúc T0 hết hạn ở T0+8 giờ dù đang hoạt động |
| AC-ADM-13 | Lần xác thực cuối cách 11 phút | Bật xem PII | 401 `ADM_STEP_UP_REQUIRED`; chạm khóa rồi gửi lại cùng Idempotency-Key → 200, chỉ một bản ghi audit |
| AC-ADM-14 | Nhân sự đang mở 2 phiên | SA thu hồi vai trò `moderator` | Trong ≤ 60 giây mọi request của người đó cần quyền moderator trả 403; phiên bị thu hồi |
| AC-ADM-15 | Key `dual` `modr.premod.max_pending_hours` | A đề xuất; A duyệt; B (SL) duyệt | A duyệt → 403 `ADM_SELF_APPROVAL`; B duyệt → `applied`, version +1, `config_changes` có dòng, `config.changed` phát, node áp giá trị mới ≤ 30 giây |
| AC-ADM-16 | Approval tạo lúc T | Duyệt lúc T+24h+1s | 409 `ADM_APPROVAL_EXPIRED`; job chuyển `expired`; không đổi gì |
| AC-ADM-17 | Approval `pending` | Hai người duyệt cùng lúc | Một `applied`; người sau 409 `ADM_APPROVAL_NOT_PENDING`; thay đổi áp đúng một lần |
| AC-ADM-18 | Registry khoảng 5–30 cho `adm.session.idle_timeout_minutes` | Đề xuất 45 | 422 `ADM_CONFIG_OUT_OF_RANGE`; không tạo approval |
| AC-ADM-19 | Đề xuất với `base_version = 3`, trong lúc chờ key lên version 4 | Duyệt | Approval `failed`, 409 `ADM_CONFIG_VERSION_CONFLICT`; giá trị giữ version 4 |
| AC-ADM-20 | `ops.kill.chat_send` đang chạy | TO dừng; TO chạy lại; SA chạy lại kèm lý do | Dừng có hiệu lực ≤ 30 giây; TO chạy lại → 403; SA chạy lại thành công; ba dòng audit |
| AC-ADM-21 | Có đúng 2 SA `active` | Vô hiệu hóa hoặc thu hồi vai trò một SA | 409 `ADM_LAST_SUPER_ADMIN` |
| AC-ADM-22 | Break-glass `sealed` | SL yêu cầu, SL đó duyệt; rồi CO duyệt | Tự duyệt → 403; CO duyệt → `active`, mọi SA và CO nhận cảnh báo; tới phút 60 tự `sealed`, phiên bị thu hồi, có việc rà soát hạn 2 ngày làm việc |
| AC-ADM-23 | `legal.license.type = notification`, MAU pháp lý 799 | MAU lên 800, rồi 801; lượt truy cập lên 8.000 | 800: một cảnh báo `legal_mau` mức 80; 801: không cảnh báo trùng; 8.000: một cảnh báo `legal_visits`; với `legal.license.type = license` không cảnh báo |
| AC-ADM-24 | Beta có 399 người dùng hoạt động trong tháng | Người thứ 400 hoạt động | Cảnh báo trần beta 80%; ở 500 cảnh báo 100% |
| AC-ADM-25 | Tháng có dữ liệu `sessions` tổng hợp | So ADM-02 với truy vấn đối soát | Sai số 0 (AC-ANL-55); snapshot tháng trước `is_final` không đổi được |
| AC-ADM-26 | Nhân sự chỉ có `analyst` | Gọi `/admin/users/{id}`, `/admin/audit-logs`, `/admin/content/*` | 403; ADM-02 chỉ có khối gộp và ngưỡng pháp lý |
| AC-ADM-27 | Một dòng audit bị sửa trực tiếp trong DB bằng quyền superuser (test) | Job xác minh niêm phong chạy | `verify_status = mismatch`, cảnh báo, audit `audit.seal_verification_failed` |
| AC-ADM-28 | CO tra audit với bộ lọc | Mở ADM-09 | Có dòng `audit.viewed` ghi bộ lọc |
| AC-ADM-29 | Moderator khai `declared_user_id = U` | Hành động lên bài của U hoặc bật xem PII của U | 403 `ADM_CONFLICT_OF_INTEREST` |
| AC-ADM-30 | Tài khoản cũ `owner_unverified`, tài khoản người yêu cầu 3 ngày tuổi, không nội dung | SL đề xuất khôi phục, CO duyệt | Số chuyển sang tài khoản cũ, tài khoản cũ `active`, tài khoản người yêu cầu bị xóa, phiên hai bên thu hồi, `security.phone_changed` gửi; người yêu cầu có 1 bài → 409 `ADM_RECOVERY_CLAIMANT_NOT_EMPTY` |
| AC-ADM-31 | Người dùng 17 tuổi tự đăng ký, chưa từng sửa tuổi, không có phụ huynh liên kết | SL sửa ít tuổi hơn thành 15 tuổi; rồi đề xuất nhiều tuổi hơn hai lần | Ít tuổi hơn có hiệu lực ngay: `age_band = 13_15`, ma trận 22 §22.5 áp ngay, tài khoản khóa chờ phụ huynh tới khi hoàn tất 22 §22.3 (HM-MINR-003), tài khoản không bị xóa; lần nhiều tuổi đầu cần CO duyệt; lần hai → 409 `ADM_DOB_CORRECTION_LIMIT` |
| AC-ADM-32 | Moderator M không được phân công phòng R | M gỡ tin hoặc chỉnh slow mode ở R; SL làm cùng việc | M → 403; SL thành công, có audit; console hiện tin đã gỡ có nhãn |
| AC-ADM-33 | Nhân sự không đăng nhập 60 ngày | Job chạy | `disabled`, audit `staff.disabled` lý do `inactive` |
| AC-ADM-34 | Bật `feature.comm.media_image.enabled` khi `CsamGate` đóng; bật `feature.pred.auto_scoring.enabled` khi chưa đủ shadow | Đề xuất | Từ chối với mã validator của 12_COMM/15_PRED; không tạo approval |
| AC-ADM-35 | Lời mời tạo lúc T | Kích hoạt lúc T+25 giờ; lời mời khác nhập sai mã 5 lần | 422 `ADM_INVITE_INVALID`; lời mời thứ hai bị hủy |
| AC-ADM-36 | Bất kỳ vai trò nào, kể cả SA | Đề xuất `match.settle.auto_enabled = true`; đề xuất `ai.llm.answer_model` khác `claude-opus-5-5` | 422 `ADM_CONFIG_OUT_OF_RANGE`; không tạo approval; giá trị giữ nguyên |
| AC-ADM-37 | Trận MU kết thúc, hai nguồn khớp 2–1, không hiệp phụ | Mở ADM-11; MO bấm "Xác nhận kết quả" | Trước khi xác nhận: mục ở hàng chờ, tỷ số điền sẵn, 0 điểm được chấm; sau khi xác nhận: kết quả `final` revision 1, `fixture.result_final` phát đúng một lần, audit có người xác nhận; xác nhận lại → 409 |
| AC-ADM-38 | Hai nguồn lệch (2–1 và 2–2), hoặc chỉ một nguồn có trận | MO xác nhận không có `cross_check_ref`; rồi có `cross_check_ref` | Không điền sẵn tỷ số; lần 1 → 422; lần 2 → `final` theo tỷ số MO nhập |
| AC-ADM-39 | Kết quả đã xác nhận 2–1 | MO A đề xuất sửa thành 2–2; A tự duyệt; SA duyệt | A duyệt → 403; SA duyệt → revision 2, `fixture.result_corrected` phát; không có đường sửa một người |
| AC-ADM-40 | Trận chính thức không nguồn nào có | MO A tạo trận nhập tay, nhập 1–0; A xác nhận; MO B xác nhận | A xác nhận → 403, nút ẩn với A; B xác nhận → `final`; không có tab hay API nhập đội hình, diễn biến |
| AC-ADM-41 | Người dùng 14 tuổi có phụ huynh liên kết | SL mở ADM-06; SL bật xem `phone`, `birth_date`, `guardian.phone`; CO bật xem `guardian.phone` không gắn id; CO bật xem gắn `dsr_request_id` | ADM-06 không có ngày sinh, số điện thoại, thông tin phụ huynh; SL → 403 `ADM_MINOR_DATA_RESTRICTED`; CO không gắn id → 403 `ADM_MINOR_DATA_RESTRICTED`; CO có id → trả giá trị, audit `subject_type = guardian`, cảnh báo tới SA và CO |
| AC-ADM-42 | Trẻ 12 tuổi có phụ huynh P1; P2 đã xác thực OTP và đồng ý ở chế độ đổi phụ huynh | SL đề xuất `guardian_change` với đăng ký chưa xác thực; rồi với đăng ký của P2; SL tự duyệt; CO duyệt | Chưa xác thực → 409 `ADM_GUARDIAN_NOT_VERIFIED`; SL duyệt → 403 (không có `minr.guardian.change.approve`); CO duyệt → liên kết P1 có `unlinked_at`, liên kết P2 mới, phiên phụ huynh của P1 bị thu hồi, P1 và P2 nhận SMS, audit `account.guardian_changed` |
| AC-ADM-43 | Trẻ 14 tuổi và trẻ 16 tuổi, mỗi trẻ một phụ huynh | CO duyệt `guardian_unlink` cho cả hai | Trẻ 14 tuổi: tài khoản khóa chờ phụ huynh; trẻ 16 tuổi: hủy liên kết, không khóa, tự quản lý đồng ý |
| AC-ADM-44 | Tài khoản U có `age_review_lock` đặt lúc T | SL kết luận `confirmed` lúc T+3 ngày; tài khoản V không ai kết luận tới T+14 ngày | U được gỡ khóa, audit `account.age_review_resolved`; V chuyển `suspended` lý do `age_unverified`; không bước nào yêu cầu ảnh giấy tờ |
| AC-ADM-45 | Có 3 tài khoản `under_13` và 40 tài khoản `16_17` chạm giới hạn hôm nay | AN mở ADM-02; gọi mọi endpoint cấp người dùng | Khối Trẻ em hiện "< 5" và 40, khớp truy vấn đối soát trên `playtime_daily`; không có drill-down; endpoint cấp người dùng → 403 |
| AC-ADM-46 | CO đề xuất | `minr.playtime.daily_total_minutes = 200`; `minr.playtime.per_game_minutes = 45`; `minr.ai.enabled_for_minors = true` không `evidence_ref` | 200 → 422 `ADM_CONFIG_OUT_OF_RANGE`; 45 → approval `dual`, SA hoặc CO khác duyệt; bật AI không bằng chứng → 422 `ADM_EVIDENCE_REQUIRED` |

| TC | Kiểm tra | AC/HM |
| --- | --- | --- |
| TC-ADM-001 | Sinh tự động ma trận vai trò × endpoint từ `role_permissions` và OpenAPI; mỗi ô một test (allow/deny) | AC-ADM-01 |
| TC-ADM-002 | Mọi lệnh ghi admin thiếu `reason_code` → 422; có → audit đủ cột; `UPDATE audit_logs` bằng role ứng dụng → lỗi quyền | AC-ADM-02, HM-ADM-503 |
| TC-ADM-003 | E2E kích hoạt bằng authenticator ảo WebAuthn (Playwright); không có route mật khẩu/OTP trong OpenAPI admin | AC-ADM-03 |
| TC-ADM-004 | Token app gọi `/admin/me` → 401; cookie admin gọi `/api/v1/me` → 401 | AC-ADM-04, S1 |
| TC-ADM-005 | Tự cấp vai trò; tự duyệt; DB insert trực tiếp vi phạm CHECK | AC-ADM-04, A1 |
| TC-ADM-006 | Clock inject: idle 14:59/15:01; tối đa 8 giờ; ADM-17 dùng 60 phút chỉ khi được phân công phòng `active` | AC-ADM-12, S5 |
| TC-ADM-007 | Step-up 9:59/10:01 phút; retry cùng IK không tạo audit trùng | AC-ADM-13 |
| TC-ADM-008 | 5 lần assertion sai trong 15 phút → khóa; phút 16 mở | S7 |
| TC-ADM-009 | Thu hồi vai trò → cache `perm:` bị xóa; request thứ hai sau ≤ 60 giây bị 403 | AC-ADM-14 |
| TC-ADM-010 | Config single áp ngay; dual tạo approval; diff hiển thị đúng | AC-ADM-15, C2 |
| TC-ADM-011 | Approval hết hạn đúng biên 24h (T+24h−1s duyệt được, T+24h+1s không) | AC-ADM-16 |
| TC-ADM-012 | Hai transaction duyệt song song (test concurrency) | AC-ADM-17 |
| TC-ADM-013 | Giá trị biên khoảng cho phép (min, max, min−1, max+1) | AC-ADM-18 |
| TC-ADM-014 | Xung đột version | AC-ADM-19 |
| TC-ADM-015 | Kill switch dừng/chạy theo vai trò; trần LLM tự dừng, SA chạy lại trước 00:00 khi trần còn dư | AC-ADM-20, C10 |
| TC-ADM-016 | Không giảm dưới 2 SA bằng disable, revoke, hết hạn rà soát | AC-ADM-21 |
| TC-ADM-017 | Break-glass: yêu cầu hết hạn sau 30 phút; mở 60 phút; tự niêm phong | AC-ADM-22 |
| TC-ADM-018 | Ngưỡng pháp lý: 799/800/801, 7.999/8.000, 1.000 (mức 100), đổi `license.type`; dedupe theo tháng; sang tháng mới cảnh báo lại | AC-ADM-23, L2 |
| TC-ADM-019 | Snapshot cuối tháng chốt lúc 00:00 ngày 1 giờ Việt Nam (31/10 23:59:59 thuộc tháng 10) | AC-ADM-25, L4 |
| TC-ADM-020 | Analyst bị 403 ở mọi endpoint cấp người dùng; role DB `analyst` không SELECT được `legal`, `public` (TC-ANL-003) | AC-ADM-26 |
| TC-ADM-021 | Sửa một dòng audit trong DB test → job xác minh báo `mismatch` | AC-ADM-27 |
| TC-ADM-022 | Đọc audit, đọc kho pháp lý, bật xem PII đều sinh audit; không giá trị PII trong audit, log, Sentry (scanner) | AC-ADM-28, D2 |
| TC-ADM-023 | COI trên mọi lệnh ghi nhắm user/nội dung | AC-ADM-29 |
| TC-ADM-024 | Khôi phục: tài khoản người yêu cầu 31 ngày → 409; có dự đoán → 409; duyệt thành công phát đúng sự kiện | AC-ADM-30 |
| TC-ADM-025 | Sửa ngày sinh qua mọi ranh giới nhóm tuổi (18→17, 16→15, 13→12): `age_band` đúng, ma trận 22 §22.5 áp ngay, dưới 16 không phụ huynh → khóa chờ phụ huynh (TC-MINR-008); không tài khoản nào bị xóa; audit không chứa ngày sinh | AC-ADM-31, R3 |
| TC-ADM-026 | ADM-17 phân quyền phòng; poll `after_seq` không mất tin; đóng phòng cần step-up | AC-ADM-32, HM-ADM-509 |
| TC-ADM-027 | Job vô hiệu hóa nhân sự không hoạt động và thu hồi phân công trực; phòng `active` mất moderator → cảnh báo ADM-17 | AC-ADM-33, S10 |
| TC-ADM-028 | Validator module chạy cả lúc đề xuất và lúc duyệt (điều kiện đổi giữa hai thời điểm → `failed`) | AC-ADM-34, C5 |
| TC-ADM-029 | Gate flag production thiếu `evidence_ref` → 422 `ADM_EVIDENCE_REQUIRED` | C6 |
| TC-ADM-030 | Lời mời hết hạn, sai mã 5 lần | AC-ADM-35 |
| TC-ADM-031 | Không endpoint nào trả nội dung DM ngoài snapshot báo cáo; không endpoint xuất hàng loạt người dùng (quét OpenAPI) | HM-ADM-507, D4, D6 |
| TC-ADM-032 | XSS: `<script>`, `javascript:`, bidi trong nickname, bài, tin phòng hiển thị trơ ở ADM-04/06/07/17 | HM-ADM-514 |
| TC-ADM-033 | Ingress từ IP ngoài allowlist → 404 (test hạ tầng staging) | AC-ADM-11 |
| TC-ADM-034 | Registry: `match.settle.auto_enabled`, `ai.llm.answer_model` chỉ một giá trị hợp lệ; cận trên `minr.playtime.*` đúng 60/180/30 | AC-ADM-36, AC-ADM-46, C5 |
| TC-ADM-035 | Mock nguồn (football-data.org, API-Football): khớp, lệch, một nguồn, `duration = EXTRA_TIME` và `PENALTY_SHOOTOUT` lấy đúng `regularTime`; không có `fixture.result_final` nào khi chưa xác nhận | AC-ADM-37, AC-ADM-38, M1–M3 |
| TC-ADM-036 | Xác nhận đồng thời hai lần cùng mục → một thành công, một 409; retry cùng IK trả kết quả cũ | AC-ADM-37, M4 |
| TC-ADM-037 | Sửa kết quả: tự duyệt 403; SA duyệt; trong và sau 72 giờ đều chỉ qua override | AC-ADM-39, M5 |
| TC-ADM-038 | Nhập tay: người nhập không xác nhận được (API và UI); quét OpenAPI admin không có endpoint đội hình, diễn biến | AC-ADM-40, M6 |
| TC-ADM-039 | Ma trận D9: 8 vai trò × {người lớn, `16_17`, `13_15`, `under_13`, phụ huynh} × mỗi trường PII và tìm theo số | AC-ADM-41, D9 |
| TC-ADM-040 | Response `GET /admin/users/{id}` và `/guardian` của trẻ không chứa ngày sinh, số điện thoại, thông tin phụ huynh (kiểm schema) | AC-ADM-41, R8 |
| TC-ADM-041 | Đổi phụ huynh: đăng ký chưa xác thực, phụ huynh dưới 18 tuổi, đủ 5 con, đề xuất trùng; duyệt thành công phát `guardian.link_changed` và thu hồi phiên phụ huynh cũ | AC-ADM-42, R6 |
| TC-ADM-042 | Hủy liên kết theo nhóm tuổi; trẻ đăng nhập bằng số phụ huynh không đăng nhập được sau khi hủy | AC-ADM-43, R7 |
| TC-ADM-043 | Clock inject: `age_review_lock` ở biên 14 ngày; kết luận khi không có khóa → 409 | AC-ADM-44, R9 |
| TC-ADM-044 | Khối Trẻ em: ô 0, 1, 4, 5; múi giờ 00:00 Việt Nam; analyst không có endpoint cấp người dùng | AC-ADM-45, P1–P3 |
| TC-ADM-045 | COI: nhân sự là phụ huynh của trẻ T thao tác lên T → 403 `ADM_CONFLICT_OF_INTEREST` | HM-ADM-513, 19.3.2 |

## 19.12. Giả định, ngoài MVP, yêu cầu tới chương khác

| ID | Giả định | Lý do | Tác động nếu sai | Người duyệt |
| --- | --- | --- | --- | --- |
| ASM-290 | Không có IdP doanh nghiệp ở MVP; nhân sự dùng tài khoản nội bộ + khóa FIDO2 (thay ASM-019) | Đội nhỏ, ít phụ thuộc | Thêm SSO OIDC (CR-290) | Tech Lead |
| ASM-291 | Mọi nhân sự (kể cả trực đêm) truy cập qua VPN doanh nghiệp; allowlist là IP ra của VPN | Giảm bề mặt tấn công | Cần ZTNA hoặc thêm dải IP | Tech Lead |
| ASM-292 | Đối chiếu khôi phục tài khoản bằng `installation_id`, nickname, thời điểm tạo, nội dung gần nhất là đủ, không dùng giấy tờ | DEC-018 và Luật 91 Đ29 k1 không dùng ảnh giấy tờ | Tỷ lệ khôi phục thấp hoặc khôi phục nhầm; siết điều kiện R1 | Safety Lead, Compliance Officer |
| ASM-293 | Mỗi nhân sự được cấp ít nhất 1 khóa FIDO2 phần cứng; khuyến khích 2 | Chi phí thấp, chống phishing | Nhiều yêu cầu reset khóa | PO |
| ASM-294 | Xác nhận kết quả lần đầu do một `match_operator` (trận có nguồn API) hoặc hai người (trận nhập tay). Sửa kết quả sau xác nhận cần người thứ hai có `match.override.approve` (`match_operator` khác hoặc `super_admin`) | An toàn cho điểm (DEC-025, DEC-032) mà không phụ thuộc vào một Super Admin | Cần ít nhất 2 `match_operator` (ASM-296) | PO | Đã chốt |
| ASM-296 | Có ít nhất 2 nhân sự giữ vai trò `match_operator`, trong đó ít nhất 1 người trực trong khung mỗi trận MU (từ khi trận kết thúc tới 60 phút sau) | Mọi kết quả cần người xác nhận (DEC-025); kết quả nhập tay cần người thứ hai (M6) | Lượt dự đoán `held` lâu; trận nhập tay không chốt được | PO |
| ASM-297 | Đối chiếu đổi phụ huynh bằng OTP của phụ huynh cũ hoặc ghi chú đối chiếu, không dùng giấy tờ, là đủ | HM-MINR-104 không thu ảnh giấy tờ; X-14 đang chờ luật sư | Đổi nhầm phụ huynh; siết R6 theo ý kiến luật sư | Compliance Officer |
| ASM-295 | Admin không cần WebSocket; poll 2 giây đủ cho console phòng ≤ 3.000 người xem (DEC-010) | Giảm độ phức tạp xác thực WS | Thêm kênh WS audience `admin` | Tech Lead |

Change Request (không thuộc MVP): CR-290 SSO OIDC cho nhân sự; CR-291 quản lý lịch trực trong portal (MVP: lịch trực theo runbook, phân công theo phòng ở ADM-17).

Ngoài MVP: [V1] màn Thanh toán, vai trò `finance_operator`, điều chỉnh số dư; [V1] quản lý quiz, huy hiệu, Fan Squad; [V2] mọi màn kết nối fan (tính năng chỉ dành cho người 18+, DEC-004); nhập đội hình và diễn biến trận.

**Yêu cầu tới chương khác**

| Chương | Yêu cầu |
| --- | --- |
| 03_Kien_truc_va_Ha_tang | Thêm dòng lớp rate limit `adm` (`ratelimit.admin.per_minute = 300`) vào 3.2.3; thêm tiền tố `ADM_` và các mã ở 19.6 vào registry lỗi; bảng 3.6 ghi DDL của `audit_logs`, `audit_seals`, `approvals`, `config_changes` ở 19_ADM; ingress `admin.` áp `adm.network.allowlist`; thống nhất tên kill switch (03 dùng `ops.kill.*`, 12_COMM dùng `ops.media.upload.enabled`, 16_AI dùng `ops.ai.llm_calls.enabled`, 17_NOTI dùng `ops.noti.push.enabled`) |
| 10_AUTH_Tai_khoan | Cung cấp service: chuyển số sang tài khoản cũ và xóa tài khoản người yêu cầu (R1, R2); sửa ngày sinh có đếm `age_up`, tính lại `age_band` và đặt khóa chờ phụ huynh khi dưới 16 tuổi không có phụ huynh (R3, HM-MINR-003), không xóa tài khoản người dưới 18 tuổi; gỡ `age_review_lock` theo kết luận R9 và job chuyển `suspended` lý do `age_unverified` khi quá hạn; bỏ tham chiếu tới luồng xóa tài khoản dưới 18 tuổi của HM-AUTH-506; tạo/thu hồi `beta_invites`; xoay mã tài khoản review (R5) |
| 13_CHAT_Tin_nhan_Match_Room | `GET /admin/rooms/{id}/messages` hỗ trợ `after_seq` cho poll; vô hiệu hóa nhân sự được phép gỡ moderator trực cuối cùng (S10) và phát cảnh báo thay vì 409 |
| 14_MATCH_Match_Center | Xác nhận ánh xạ quyền 19.3.2 (`match.override.approve` cho `match_operator` và SA, người duyệt khác người đề xuất). Định nghĩa endpoint admin cho 19.3.7: hàng chờ xác nhận và lệnh xác nhận (permission `match.result.confirm`, bắt buộc `cross_check_ref` khi `mismatch`, `single_source`, `manual`; xác nhận lại → 409; người xác nhận khác người nhập tay → 403), tạo và sửa trận `source = manual`, nhập tỷ số (permission `match.manual.manage`), đánh dấu `manual_only`; mã lỗi tương ứng ở tiền tố `MATCH_`. `match.settle.auto_enabled` chỉ có giá trị `false` trong registry; bỏ gate tự chốt và mọi nội dung Sportmonks. Trạng thái so sánh M2 và trường nguồn cho ADM-11; hạn mức gọi API còn lại của từng nguồn cho ADM-02 |
| 15_PRED_Du_doan_Leaderboard | Xác nhận ánh xạ quyền (`pred.ops.approve`, `pred.rule.approve` chỉ SA; `pred.integrity.review` SL, MOD). Chấm điểm chỉ khi nhận `fixture.result_final` sau xác nhận ở ADM-11 (DEC-025) |
| 16_AI_Manucian | Đổi tên vai trò trong 16.12: "Community Manager" → `content_editor`, "Content Moderator" → `moderator`; `POST /admin/ai/kill-switch` dùng `ops.kill.stop` (SA, TO) và `ops.kill.resume` (SA). Model cố định `ai.llm.answer_model = claude-opus-5-5`, bỏ `ai.llm.allowed_models` và đường đổi model ở ADM-08 (DEC-037); cung cấp số câu ở chế độ trẻ em cho ADM-13 |
| 17_NOTI_Thong_bao | Loại thông báo đổi nhóm tuổi được kích hoạt cả khi admin sửa ngày sinh (R3) |
| 18_MODR_An_toan_Kiem_duyet | Định nghĩa endpoint case, action, kháng nghị, kiểm duyệt trước, yêu cầu pháp lý, bằng chứng với permission ở 19.3.2; dùng `approvals` loại `modr_ban`, `modr_evidence_open`; quy định phạm vi dữ liệu của `legal_disclosure`; ưu tiên hàng đợi và khóa case cho ADM-03. Lý do báo cáo `suspected_age_misrepresentation` (thay `suspected_minor`) và `child_safety`; hành động `age_review_lock` theo 22 §22.9 (không còn xóa tài khoản dưới 18 tuổi); hành động gắn nhãn `adults_only`; cờ "có người dưới 18 tuổi" trên case cho bộ lọc ADM-03 (D8) |
| 20_PRIV_Quyen_rieng_tu_Tuan_thu | Tham chiếu `legal.thresholds.alert_pct` (19.9) trong HM-LEGAL-016; trạng thái `dsr_requests` dùng endpoint ở 19.6; `dsr_requests` có trường người gửi (người dùng hoặc phụ huynh) cho ADM-15 |
| 21_ANL_Analytics | Cung cấp truy vấn MAU pháp lý và lượt truy cập theo tháng cho job L1 và truy vấn đối soát cho AC-ADM-25; view gộp cho khối Trẻ em và thời gian chơi (P1–P2) và truy vấn đối soát trên `playtime_daily` cho AC-ADM-45 |
| 22_MINR_Tre_em_Phu_huynh_Thoi_gian_choi | Chế độ "đổi phụ huynh" của luồng 22 §22.3 bước 2–4 trên tài khoản trẻ đã có (tạo bản ghi đăng ký `verified` để admin tham chiếu, R6); Khu vực phụ huynh có lối gửi yêu cầu hỗ trợ (đổi phụ huynh, sửa ngày sinh) mang sẵn `child_user_id`; consumer `guardian.link_changed` (SMS theo HM-MINR-106, thu hồi phiên phụ huynh, khóa chờ phụ huynh); thêm "đổi hoặc hủy liên kết phụ huynh" vào danh sách SMS của HM-MINR-106 |
| 40_Phu_luc_Cau_hinh | Đăng ký key ở 19.9 (gồm key mới); thêm trường `change_approval` và `group` cho mọi key theo C2, C3 (`minr.*` thuộc nhóm `legal`, `dual`); khoảng cho phép một giá trị cho `match.settle.auto_enabled` và `ai.llm.answer_model`; cận trên mức luật cho `minr.playtime.*` (C5) |
| 30_QA_Kiem_thu_Phat_hanh | Ma trận quyền 19.3.2 là nguồn sinh TC-ADM-001; ma trận D9 (TC-ADM-039) vào bộ an toàn trẻ em; staging có authenticator ảo cho e2e admin |

## 19.13. Ghi đè phụ lục

| Phụ lục | Mục | Bị thay thế | Quy định v3.1 |
| --- | --- | --- | --- |
| P-J | J.4, J.7 xác minh tuổi Mức 2 ở phía admin | Xác minh tuổi bằng giấy tờ; quy tắc riêng cho 16–17 tuổi; xóa tài khoản xác định dưới 18 tuổi | Mọi lứa tuổi (APR-002, 22). Không dùng ảnh giấy tờ; xem xét tuổi theo 22 §22.9 và R9; sửa ngày sinh theo HM-MINR-003 và R3 |
| P-J | J.7 quyền xem dữ liệu người dùng | Không phân biệt người lớn và trẻ em | D9: vai trò hỗ trợ chỉ thấy `age_band`; chỉ CO bật xem dữ liệu của trẻ và phụ huynh, có audit; quyền `minr.guardian.*` (19.3.2) |
| P-C | C.2, C.3 phần vận hành admin | Age band 16_17/18_plus; gói bảo vệ chỉ cho 16–17 tuổi | Bốn nhóm tuổi (22 §22.2); hỗ trợ phụ huynh R6–R8; khối gộp thời gian chơi P1–P3 |
| P-E | E.3.9 ADM-06 | Không có khung phụ huynh | Khung "Phụ huynh và bảo vệ trẻ em" (19.5), lối đổi và hủy liên kết phụ huynh, kết luận xem xét tuổi |
| P-E | E.3.9 ADM-11 | Màn vận hành provider có hợp đồng (Sportmonks), đội hình, diễn biến; kết quả tự chốt khi hai provider khớp | Nguồn miễn phí football-data.org và API-Football, nhập tay; hàng chờ xác nhận kết quả là đường duy nhất để chốt; không đội hình, diễn biến (19.3.7) |
| P-E | E.3.9 ADM-02 | Không có khối trẻ em | Khối "Trẻ em và thời gian chơi" chỉ số gộp (P1–P3); khối Vận hành có hàng chờ xác nhận kết quả |
| P-F | F.7 admin match override, settle | Sửa kết quả 4-eyes là đường chốt khi tự chốt tắt; bật `match.settle.auto_enabled` qua gate | Xác nhận một người ở hàng chờ (M4); 4-eyes chỉ cho sửa sau xác nhận (M5); `match.settle.auto_enabled = false` cố định |
| P-B | `ai.llm.*` ở ADM-08 | Đổi model trong danh sách cho phép | `ai.llm.answer_model = claude-opus-5-5` cố định (DEC-037, C5) |
| P-J | J.7 HM-ADM-501 (danh sách vai trò) | SA, CMod (`senior`), CMgr, Sup, Fin, Ana, CO | 8 vai trò 19.3.2: `super_admin`, `safety_lead` (thay CMod senior), `moderator`, `compliance_officer`, `content_editor` (thay CMgr), `match_operator`, `analyst`, `tech_ops`. Bỏ Support (chia cho SL, MOD) và Finance Operator (V1) |
| P-J | J.7 bảng hành động | Ma trận hành động × vai trò và chú thích (1)–(19) | Ma trận permission 19.3.2. CMgr theo nhóm/Fan Squad bỏ (Fan Squad V1); "Điều chỉnh số dư, hoàn tiền" bỏ (V1); "Xuất dữ liệu" của Ana bỏ (analyst chỉ số gộp, không xuất); "Xem audit log" theo phạm vi vai trò ở 19.3.2 |
| P-J | J.7 chú thích (6), (7) và dòng "Xem nội dung DM" | Xem tin được báo cáo ± `modr.dm_context.messages` tin; CO xem DM theo yêu cầu pháp lý four-eyes | Chỉ snapshot tin người báo cáo đính kèm (DEC-047, 13_CHAT QT-09); không API đọc hội thoại; cung cấp cho cơ quan có thẩm quyền qua approval `legal_disclosure` theo 18_MODR |
| P-J | J.7 chú thích (8), (9), (10) | Support thấy email/SĐT che một phần; Fin thấy giao dịch; có email | Không có email người dùng (DEC-001); che và bật xem theo D1–D2; SL bật xem số điện thoại, CO mọi trường khi gắn yêu cầu pháp lý hoặc DSR |
| P-J | J.7 HM-ADM-502 MFA | WebAuthn cho SA, CO, CMod senior, Fin; TOTP cho vai trò khác | WebAuthn khóa FIDO2 phần cứng có UV cho mọi vai trò; không TOTP, không SMS, không mật khẩu |
| P-J | J.7 HM-ADM-502 SSO | "SSO OIDC nếu có IdP doanh nghiệp (ASM-019)" | Không SSO ở MVP (ASM-290, CR-290) |
| P-J | J.7 HM-ADM-502 mạng | "VPN/ZTNA hoặc IP allowlist `adm.network.allowlist`" | VPN doanh nghiệp + IP allowlist ở ingress; ngoài danh sách trả 404 (S3) |
| P-J | J.7 HM-ADM-502 four-eyes | Danh sách gồm "xem DM ngoài phạm vi report", "điều chỉnh số dư trên ngưỡng", "xuất hàng loạt" | Loại approval ở 19.3.3; không có xem DM ngoài báo cáo, không điều chỉnh số dư, không xuất hàng loạt ở MVP |
| P-J | J.7 HM-ADM-502 break-glass | Mở cần hai người, không nói ai | Approval `break_glass` (SA, SL, CO duyệt, khác người yêu cầu), hạn yêu cầu 30 phút, mở 60 phút (S14) |
| P-E | E.3.9 ADM-01…ADM-14 | Danh mục màn và cột vai trò theo §16.1 cũ; ADM-14 Thanh toán; ADM-02 "ẩn khối payment" | Danh mục ADM-01…13, 15, 16, 17 ở 19.5 với quyền theo 19.3.2; ADM-14 bỏ; ADM-02 không có khối thanh toán, thêm khối ngưỡng pháp lý; ADM-09 không chỉ SA |
| P-E | E.3.9 ADM-07 | "Xem tin nhắn riêng phải nhập lý do" | Không xem tin nhắn riêng ngoài snapshot báo cáo (D4) |
| P-E | E.3.9 ADM-08 | "Super Admin + người duyệt" cho mọi cấu hình | Lớp `single`/`dual` và nhóm key theo C2–C3 |
| P-F | F.7 admin `GET /admin/users…`, `POST …/sessions/revoke` | Permission `support.user.read`, `support.session.revoke` | `user.read`, `user.session.revoke`; PII theo D1–D2 |
| P-F | F.7 admin config | `POST /admin/config/changes/{id}/approve`; permission `config.read`, `config.request`, `config.approve` | Duyệt qua `POST /admin/approvals/{id}/approve`; permission theo nhóm key (C3) |
| P-F | F.7 admin staff, audit | `GET, POST, DELETE /admin/staff/{id}/roles`, `system.role.manage` | `POST /admin/staff/{id}/roles` tạo approval `role_grant`; `DELETE` thu hồi ngay; permission `staff.manage`, `staff.approve` |
| P-F | F.7 admin jobs | `GET /admin/jobs/failed; POST /admin/jobs/{id}/retry` | `/admin/ops/jobs`, `/admin/ops/dead-events` (19.6), permission `ops.jobs` |
| P-F | F.7 admin wallets | `POST /admin/wallets/{user_id}/adjustments` | Không có ở MVP [V1] |
| P-F | F.5 scope `admin` | "Staff đăng nhập portal + MFA (§20)" không nêu cơ chế | Cookie phiên qua BFF, WebAuthn, network allowlist, idle 15 phút, tối đa 8 giờ, step-up 10 phút (19.3.1) |
| P-G | G.3 `staff_users` | Cột `email_normalized`, `status` ∈ {active, disabled}, `mfa_enrolled_at` | DDL 19.7: thêm `display_name`, `is_break_glass`, `declared_user_id`, `status` ∈ {invited, active, disabled, expired, sealed} |
| P-G | G.3 `staff_role_assignments` | `role_code` ∈ {super_admin, content_moderator, community_manager, support, finance_operator, analyst}; CHECK `super_admin` cần `approved_by` | `role_code` theo 8 vai trò 19.3.2; mọi lần cấp vai trò cần approval `role_grant`; thêm `id`, `approval_id`, `revoked_by`, `revoke_reason` |
| P-G | G.2 dòng "Config, flag" | `config_change_requests` có `CHECK (approved_by <> requested_by)` | `approvals` (loại `config_change`) + `config_changes` append-only (19.7) |
| P-G | G.3 `audit_logs` | Không có `approval_id`; `target_id uuid` | Thêm `approval_id`; `target_id text` (key cấu hình); thêm index `(action, occurred_at)`; DDL thuộc 19_ADM |
| P-G | G.3 HM-ADM-201 | "Super admin đầu tiên tạo bằng thủ tục break-glass có audit" | Lệnh CLI `hangmu-admin bootstrap` tạo 2 lời mời SA và tài khoản break-glass `sealed` khi chưa có nhân sự (S13) |
| P-G | G.7 nhóm "staff, config" | Danh sách action `staff.*`, `config.*` | Danh sách 19.8 |
| P-G | G.7 nhóm "ops, V1" | `ledger.adjustment_*`, `payment.*` | Không có ở MVP |
| P-B | `audit.retention_days` | "Giữ" | `audit.retention_days = 0` = không xóa (20_PRIV) |
| P-B | B.2 `adm.*` | Nhãn ĐỀ XUẤT MẶC ĐỊNH | Giá trị chốt và khoảng cho phép ở 19.9; thêm key (mới) |
| P-L | L.6 bảng phương án feature flag A/B/C | Ba phương án | Tự xây trong PostgreSQL, sửa qua ADM-08 với approval và audit của 19_ADM |
| P-L | L.7 registry mẫu | `label: CẦN PHÊ DUYỆT`, `default.production: null` (chưa quyết), `change_approval: dual` cho mọi key cần duyệt | Không còn giá trị `null` hay nhãn chờ duyệt; `change_approval` và `group` theo C2–C3 |
| P-M | M AC-ADM-01…04 | Ma trận role theo §16.1; MFA "enroll" chung | AC-ADM-01…04 viết lại ở 19.11 theo ma trận 19.3.2 và WebAuthn |
| P-K | K.4 HM-LEGAL-004 | "Vai trò mới Compliance Officer (§16.1)" | `compliance_officer` với quyền ở 19.3.2; quy trình hàng đợi ở 18_MODR, màn ADM-15 |
| §16.1, §16.2 (v2.0) | Vai trò, màn admin | Support, Finance Operator, Community Manager; "Payment operations"; dashboard "payment exceptions" | Vai trò 19.3.2; màn 19.5; không thanh toán ở MVP |
