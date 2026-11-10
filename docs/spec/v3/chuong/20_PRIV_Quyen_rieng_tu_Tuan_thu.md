# 20. Quyền riêng tư và tuân thủ (PRIV, LEGAL)

## 20.1. Mục tiêu, phạm vi MVP, quyết định liên quan

Chương này đưa nghĩa vụ pháp lý vào sản phẩm. Căn cứ: NĐ 147/2024 (mạng xã hội), Luật Bảo vệ dữ liệu cá nhân 91/2025 và NĐ 356/2025, Luật An ninh mạng 116/2025 và NĐ 333/2026, Luật AI 134/2025 và NĐ 142/2026, chính sách Apple và Google. Chương gồm: đồng ý theo mục đích, quyền của chủ thể dữ liệu (truy cập, xuất, sửa, rút đồng ý, xóa), lịch lưu giữ, kho dữ liệu pháp lý, sổ nhà cung cấp, nghĩa vụ hiển thị và các trang pháp lý.

- **Quyết định áp dụng:** DEC-011, DEC-012, DEC-014, DEC-018 (APR-002, chương 22), DEC-022 (mạng xã hội và trò chơi G2), DEC-023, DEC-027, DEC-043, DEC-047.
- **Xác nhận bên ngoài:** X-01, X-02, X-05, X-06, X-11 (2.6).
- **Không phải kết luận pháp lý:** mọi mục ghi [XNBN] có phương án an toàn đã mô tả.

## 20.2. Yêu cầu

| ID | Yêu cầu | Nguồn |
| --- | --- | --- |
| HM-LEGAL-001 | Flag server `legal.revenue_features.enabled = false` chặn mọi API phát sinh doanh thu (`FEATURE_DISABLED`). Bật cần duyệt hai người và phải có số Giấy phép MXH trong cấu hình `legal.license.number` | K-VN-02, DEC-022 |
| HM-LEGAL-002 | Mọi tài khoản đều đã xác thực số di động Việt Nam (10_AUTH), nên mọi hành động đăng, bình luận, chia sẻ, tương tác chỉ đến từ tài khoản đã xác thực. Server từ chối mọi hành động ghi từ token scope `pending` | K-VN-04, NĐ 333 Đ16 k2 |
| HM-LEGAL-003 | Ngày sinh và họ tên bắt buộc, mã hóa, tách khỏi nickname, không hiển thị | K-VN-04, 10_AUTH |
| HM-LEGAL-004 | Hàng đợi "Yêu cầu pháp lý" trong admin (quy trình ở 18_MODR, màn ADM-15) | K-VN-07 |
| HM-LEGAL-006 | Khi xóa tài khoản vẫn giữ bộ dữ liệu pháp lý tối thiểu `data.retention.legal_hold_days = 730` ngày: định danh tài khoản, số điện thoại, thời điểm đăng nhập/đăng xuất, IP, nhật ký xử lý nội dung | NĐ 147 Đ27 k2b, DEC-012 |
| HM-LEGAL-007 | Xóa tài khoản khởi tạo được trong app (AUTH-12) và trên web (trang yêu cầu xóa, xác thực bằng OTP). App nêu rõ dữ liệu bị giữ và lý do | K-PF-08 |
| HM-LEGAL-008 | Loại đồng ý ở MVP: `terms`, `community_standards`, `privacy_notice` (đã đọc), `analytics`, `ai_third_party`, `dm_processing`. Không tick sẵn. Rút đồng ý có hiệu lực trong `privacy.consent.withdrawal_deadline_days = 15` ngày; hệ thống áp dụng ngay khi bấm | K-VN-14, Luật 91 Đ29 |
| HM-LEGAL-009 | Header màn chính hiện tên app, ngay dưới là dòng "Mạng xã hội" với cỡ chữ bằng 2/3 cỡ tên app. Màn LEGAL-02 hiện thông tin pháp lý đọc từ cấu hình `legal.operator.*`: tên doanh nghiệp, địa chỉ, điện thoại, email, người chịu trách nhiệm nội dung, số và ngày cấp Giấy xác nhận thông báo hoặc Giấy phép | NĐ 147 Đ24 k9, DEC-022 |
| HM-LEGAL-010 | Nickname, tên nhóm chat và các tên do người dùng đặt được kiểm tra với `legal.name_denylist.press_terms` (khớp theo từ, có dấu và không dấu) | NĐ 147 Đ26 k1 |
| HM-LEGAL-011 | API path, enum, tên flag và tên sự kiện dùng mã trung tính (01 §1.9) | DEC-011 |
| HM-LEGAL-012 | Trước câu hỏi AI đầu tiên phải có đồng ý `ai_third_party` ở màn AI-06. Màn nêu: nhà cung cấp (Anthropic, Hoa Kỳ), dữ liệu gửi đi (nội dung câu hỏi và ngữ cảnh, không định danh), mục đích, thời gian lưu phía nhà cung cấp, quyền rút đồng ý. Không gửi số điện thoại, họ tên, ngày sinh vào prompt | K-PF-10, Luật 91 Đ20 |
| HM-LEGAL-013 | Bản gửi store không chứa code bật được cho tính năng [V1]/[V2] | K-PF-04, DEC-013 |
| HM-LEGAL-014 | Sổ nhà cung cấp và SDK (20.3.7): dữ liệu, mục đích, nơi lưu, trạng thái hồ sơ chuyển dữ liệu xuyên biên giới. CI chặn thêm SDK ngoài danh sách | K-VN-15, K-PF-11 |
| HM-LEGAL-015 | Gắn đoạn mã xác nhận (badge) của cơ quan cấp phép vào mô tả trên kho ứng dụng và trên trang web công khai. Đoạn mã lưu trong cấu hình `legal.license.badge_html` | NĐ 147, DEC-022 |
| HM-LEGAL-016 | Admin có báo cáo theo tháng: số người dùng hoạt động (MAU) và số lượt mở app (session). Cảnh báo khi đạt 80% ngưỡng `legal.thresholds.regular_users_per_month = 1000` hoặc `legal.thresholds.visits_per_month = 10000` khi đơn vị vận hành chỉ có Giấy xác nhận thông báo (`legal.license.type = notification`) | DEC-022 |
| HM-LEGAL-017 | Màn chat AI luôn có nhãn "Bạn đang trò chuyện với AI"; mỗi câu trả lời có nhãn "AI". MVP không tạo ảnh, âm thanh, video bằng AI | Luật AI Đ11, NĐ 142 Đ18 |
| HM-LEGAL-018 | Trang web công khai không dùng cookie theo dõi. Admin web chỉ dùng cookie phiên cần thiết | Luật 91 Đ29 k2 |
| HM-PRIV-509 | Có inventory dữ liệu theo lớp: C1 công khai trong app, C2 nội bộ, C3 cá nhân, C4 nhạy cảm. Mỗi lớp có lịch lưu giữ và cách xử lý khi xóa (20.3.4). Dữ liệu hành vi sử dụng mạng xã hội xếp vào C4 (NĐ 356 Đ4 k1 điểm l) | P-J |
| HM-PRIV-510 | Quy trình xóa tài khoản theo 20.3.3 | DEC-012 |
| HM-PRIV-511 | Xuất dữ liệu theo 20.3.5 | Luật 91, NĐ 356 Đ5 k3 |
| HM-PRIV-512 | Bản ghi đồng ý lưu: loại, version và hash tài liệu, thời điểm, bề mặt UI, `app_version`, `locale`, hành động (`granted`/`withdrawn`). Đổi nội dung đáng kể là version major, phải hỏi lại (LEGAL-03). Sửa câu chữ là version minor, chỉ thông báo | P-J |
| HM-PRIV-513 | Cập nhật DPIA và hồ sơ chuyển dữ liệu xuyên biên giới mỗi khi thêm dữ liệu C4, nhà cung cấp mới, luồng xuyên biên giới mới, quyết định tự động ảnh hưởng người dùng, hoặc đổi nhà cung cấp LLM. Danh sách thay đổi lấy từ sổ nhà cung cấp | P-J, DEC-023 |
| HM-PRIV-514 | Yêu cầu của chủ thể dữ liệu:<br>- phản hồi tiếp nhận trong 2 ngày làm việc;<br>- truy cập hoặc xuất dữ liệu trong `privacy.dsr.access_deadline_days = 10` ngày;<br>- rút đồng ý, hạn chế, phản đối trong 15 ngày;<br>- xóa trong `privacy.dsr.deletion_deadline_days = 20` ngày.<br>Tính theo ngày lịch. Gia hạn tối đa một lần, phải báo lý do | NĐ 356 Đ5 |
| HM-PRIV-515 | Vi phạm dữ liệu cá nhân: thông báo cơ quan chuyên trách (A05, Bộ Công an) trong 72 giờ kể từ khi phát hiện, theo runbook ở 03. Lưu hồ sơ vi phạm 5 năm | Luật 91 Đ23, NĐ 356 Đ29 |
| HM-PRIV-516 | Có tùy chọn "không theo dõi": analytics hành vi chỉ ghi khi có đồng ý `analytics` (mặc định tắt). Thống kê vận hành gộp, không gắn với từng người (đếm phiên, đếm người dùng hoạt động theo ngày) được tính từ log vận hành để phục vụ HM-LEGAL-016 và NFR | Luật 91 Đ29 k3, DEC-043 |
| HM-PRIV-518 | Dữ liệu trẻ em (APR-002, Luật 91 Đ24): người dưới 16 tuổi chỉ được xử lý dữ liệu khi phụ huynh đồng ý (`guardian_consents`, 22.3). Phụ huynh thực hiện các quyền truy cập, xuất, sửa, rút đồng ý, xóa thay cho con qua Khu vực phụ huynh (22.4). Người 16–17 tuổi tự thực hiện. Công khai nội dung do trẻ từ 7 tuổi tạo cần trẻ xác nhận (22.3 bước 5). Dữ liệu của người dưới 18 tuổi được truy cập ở mức C4 (chỉ role được phép, có audit) | 22 |
| HM-PRIV-519 | DPIA (X-06) có phần riêng cho dữ liệu trẻ em: luồng phụ huynh, thời gian chơi, AI cho người dưới 18 tuổi. Chính sách quyền riêng tư có bản dành cho phụ huynh và bản ngắn dễ hiểu cho trẻ | 22, Luật 91 |
| HM-PRIV-517 | Lần đầu dùng tin nhắn phải có đồng ý `dm_processing`. Nội dung đồng ý: tin nhắn được lọc tự động chống spam và lừa đảo; tin nhắn bị báo cáo có thể được kiểm duyệt viên xem trong phạm vi người báo cáo đính kèm | Luật 91 Đ29 k4, DEC-047 |

## 20.3. Quy tắc nghiệp vụ

### 20.3.1. Đồng ý

| Loại | Khi hỏi | Bắt buộc để dùng | Rút đồng ý thì |
| --- | --- | --- | --- |
| `terms` | AUTH-09, LEGAL-03 khi có version major | Có | Không dùng được dịch vụ. App hướng dẫn xóa tài khoản |
| `community_standards` | AUTH-09 | Có | Như trên |
| `privacy_notice` | AUTH-09 (xác nhận đã đọc) | Có | — |
| `analytics` | AUTH-09 (công tắc riêng, mặc định tắt), PRIV-03 | Không | Ngừng ghi sự kiện ngay; xóa dữ liệu analytics gắn với người đó trong 15 ngày |
| `ai_third_party` | AI-06 trước câu hỏi đầu tiên | Chỉ để dùng AI | AI bị khóa; lịch sử AI giữ theo 16_AI, người dùng có thể xóa |
| `dm_processing` | Lần đầu mở CHAT-02 hoặc gửi tin | Chỉ để dùng tin nhắn | Không gửi tin mới được; hội thoại cũ vẫn đọc được |
| `guardian_*` (22.3) | AUTH-16 và MINR-01, do phụ huynh cấp thay cho trẻ dưới 16 tuổi | Như loại tương ứng | Như loại tương ứng; rút `terms` thì tài khoản trẻ bị khóa (HM-MINR-105) |

Không có đồng ý marketing ở MVP. Không gửi thông báo khuyến mại.

### 20.3.2. Văn bản pháp lý

- Bảng `legal_documents` lưu: loại, version (`major.minor`), hash, nội dung Markdown, ngày hiệu lực, người duyệt.
- App đọc bản hiện hành qua `GET /legal/documents/current`.
- Trang web tĩnh sinh từ cùng nguồn.
- Danh sách văn bản:
  - Điều khoản dịch vụ (thỏa thuận cung cấp dịch vụ theo NĐ 147 Đ28 k2a);
  - Tiêu chuẩn cộng đồng;
  - Chính sách quyền riêng tư;
  - Tiêu chuẩn an toàn trẻ em (chống CSAE, đầu mối liên hệ; yêu cầu của Google Play);
  - Chính sách quyền riêng tư cho phụ huynh và bản dành cho trẻ (APR-002);
  - Thông tin trò chơi Dự đoán: số Giấy chứng nhận G2, số Giấy xác nhận thông báo phát hành, phân loại độ tuổi, quy định thời gian chơi cho người dưới 18 tuổi (DEC-022, 22.6);
  - Thông tin doanh nghiệp và giấy phép;
  - Luật Dự đoán (nội dung ở 15_PRED);
  - Thông báo xử lý dữ liệu khi dùng AI.

Nội dung văn bản do luật sư soạn [XNBN]. Code không hard-code nội dung.

### 20.3.3. Xóa tài khoản (HM-PRIV-510)

1. **Bắt đầu:** người dùng mở AUTH-12, đọc hậu quả, xác nhận lại bằng OTP, rồi gửi `POST /me/deletion-request`.
2. **Ngay khi nhận yêu cầu:**
   - đặt `deletion_requested_at` và `deletion_scheduled_for = now + privacy.deletion.grace_days (14 ngày)`;
   - thu hồi mọi phiên khác; phiên hiện tại chuyển scope `limited.deletion`;
   - trong `priv.deletion.public_hide_minutes = 15` phút: ẩn hồ sơ, bài và bình luận khỏi người khác, rút khỏi tìm kiếm và leaderboard, hủy lời mời nhắn tin đang chờ;
   - gửi thông báo `security.deletion_requested` có ngày dự kiến xóa.
3. **Trong ân hạn:**
   - Đăng nhập lại thì thấy màn "Tài khoản đang chờ xóa vào {date}" với hai lựa chọn: "Hủy yêu cầu xóa" và "Tiếp tục". Chỉ nút hủy mới hủy yêu cầu (`DELETE /me/deletion-request`).
   - Hủy thì mọi thứ được khôi phục, trừ phiên đã thu hồi.
4. **Hết ân hạn:** job `account_deletion` chạy idempotent, xử lý dữ liệu theo cột "Khi xóa" của bảng 20.3.4.
   - Hoàn tất trước ngày thứ 20 kể từ yêu cầu.
   - Dữ liệu của case kiểm duyệt đang mở hoặc đang bị legal hold được giữ tới khi đóng case.
   - Cuối cùng gửi xác nhận qua SMS: "Tai khoan {APP} cua ban da duoc xoa."
5. **`users` sau khi xóa:** giữ `id` cho khóa ngoại; xóa họ tên, ngày sinh, số điện thoại; nickname đổi thành "Người dùng đã xóa"; giải phóng số điện thoại để đăng ký mới; đặt `pseudonymized_at`.
6. **Khôi phục từ backup:** trước khi mở lại dịch vụ, phải phát lại nhật ký các lần xóa (`deletion_log`).

### 20.3.4. Lịch lưu giữ (HM-PRIV-509)

| Dữ liệu | Lớp | Khi tài khoản còn | Khi xóa tài khoản |
| --- | --- | --- | --- |
| Số điện thoại, họ tên, ngày sinh | C3 | Suốt thời gian dùng | Xóa khỏi `users`; số điện thoại và mốc đăng nhập chuyển vào kho pháp lý |
| Hồ sơ, avatar, sở thích | C1/C3 | Suốt thời gian dùng | Xóa; purge CDN |
| Bài, bình luận, ảnh | C1 | Người dùng xóa bài: ẩn ngay, giữ `data.retention.deleted_content_days = 30` ngày để điều tra lạm dụng rồi xóa hẳn | Xóa nội dung và ảnh; giữ tombstone (id, parent, thời gian). Luồng của người khác hiển thị "Nội dung đã bị xóa" |
| Like, follow, chặn | C3 | Suốt thời gian dùng | Xóa; tính lại bộ đếm |
| Tin nhắn 1:1 và nhóm | C3 | Không tự xóa (`chat.message.retention_days = 0`) | Xóa nội dung; người kia thấy "Tin nhắn đã bị xóa" |
| Tin Match Room | C3 | 30 ngày sau trận (`room.message_retention_days = 30`) | Xóa nội dung |
| Dự đoán, điểm, ledger | C2 | Suốt thời gian dùng | Giữ, gắn với user đã pseudonymize; leaderboard hiện "Người dùng đã xóa" |
| Lịch sử AI | C3 | `ai.history.retention_days = 90` ngày; người dùng xóa thì ẩn ngay, xóa cứng trong `ai.history.hard_delete_hours = 24` giờ | Xóa |
| Bản ghi đồng ý | C3 | Suốt thời gian dùng | Chuyển vào kho pháp lý làm bằng chứng, giữ 730 ngày |
| Phiên, IP, log đăng nhập | C3 | `auth.login_log.retention_days = 730` | Kho pháp lý `data.retention.legal_hold_days = 730`, chỉ Compliance Officer truy cập |
| Nhật ký gửi OTP | C3 | 24 giờ | Xóa |
| Báo cáo, hành động kiểm duyệt, strike | C3 | Hành động `modr.action_log.retention_days = 730`; bằng chứng `modr.evidence.retention_days = 180` ngày sau khi đóng case | `reporter_id` → null; hành động gắn user đã pseudonymize; hash định danh tài khoản bị ban giữ `modr.ban_evasion.hash_retention_days = 365` |
| Bằng chứng CSAM | C4 | Theo quy trình S0 (18_MODR), legal hold | Legal hold |
| Audit admin | C2 | Giữ vĩnh viễn (`audit.retention_days = 0` nghĩa là không xóa) | Giữ |
| Analytics hành vi | C4 | `anl.raw_events.retention_days = 400` | Xóa |
| Thông báo trong app | C3 | 90 ngày | Xóa |
| Nhật ký hệ thống, nhật ký định danh IP | C3 | Tối thiểu 12 tháng (`ops.logs.security_retention_days = 400`, mới) | Theo thời hạn |
| Backup | — | PITR `ops.backup.pitr_days = 14`; snapshot `ops.backup.snapshot_retention_days = 35` | Hết hạn tự nhiên |

### 20.3.5. Xuất dữ liệu (HM-PRIV-511)

- **Yêu cầu:** người dùng xác thực lại bằng OTP, gửi `POST /me/data-exports`. Mỗi `privacy.export.cooldown_days = 30` ngày được yêu cầu một lần.
- **Job tạo ZIP gồm JSON và ảnh:**
  - hồ sơ, bài, bình luận, Like, follow, danh sách chặn;
  - tin nhắn trong các hội thoại người dùng tham gia (người khác chỉ hiện nickname);
  - lịch sử AI, dự đoán và điểm, bản ghi đồng ý, phiên đăng nhập, thông báo xử lý vi phạm.
- **Không gồm:** danh tính người báo cáo, ghi chú nội bộ của moderator, điểm rủi ro.
- **Thời hạn:** xong trong `privacy.dsr.access_deadline_days = 10` ngày; mục tiêu vận hành là trong 24 giờ.
- **Tải về:** link chỉ mở được khi đã đăng nhập, hết hạn sau `privacy.export.download_ttl_hours = 48` giờ.

### 20.3.6. Yêu cầu khác của chủ thể

- Yêu cầu không làm được trong app (sửa họ tên, sửa ngày sinh, phản đối xử lý) gửi qua LEGAL-02 → tạo `dsr_requests`.
- Admin xử lý ở 19_ADM với đồng hồ đếm theo HM-PRIV-514. Còn 2 ngày tới hạn thì cảnh báo.

### 20.3.7. Sổ nhà cung cấp và luồng xuyên biên giới (HM-LEGAL-014)

| Nhà cung cấp | Dữ liệu | Nơi xử lý | Xuyên biên giới | Hồ sơ |
| --- | --- | --- | --- | --- |
| FPT Cloud (DEC-023) | Toàn bộ dữ liệu chính | Việt Nam | Không | DPA |
| Aggregator SMS (2 bên) | Số điện thoại, nội dung OTP | Việt Nam | Không | DPA |
| football-data.org, API-Football (gói miễn phí) | Không có dữ liệu cá nhân | Nước ngoài | Không có dữ liệu cá nhân | Điều khoản gói miễn phí (X-07) |
| Anthropic (LLM) | Câu hỏi AI và ngữ cảnh, không định danh | Hoa Kỳ | Có | DPA, hồ sơ chuyển dữ liệu (X-06) |
| Google FCM, Apple APNs | Push token, payload tối thiểu | Hoa Kỳ | Có | Hồ sơ chuyển dữ liệu |
| CDN | Ảnh đã kiểm duyệt (công khai trong app) | Có POP tại Việt Nam và nước ngoài | Có | Hồ sơ chuyển dữ liệu |
| Sentry | Lỗi ứng dụng đã scrub PII, ID người dùng dạng hash | EU | Có | DPA, hồ sơ chuyển dữ liệu |
| Nguồn hash CSAM (NCMEC, PhotoDNA, Google, Thorn) | Chỉ hash, hoặc ảnh nếu dùng API | Hoa Kỳ | Có (khi dùng API) | Hồ sơ chuyển dữ liệu |
| Metabase, embedding, reranker, ClamAV, model NSFW | Tự host | Việt Nam | Không | — |

- DPIA và hồ sơ chuyển dữ liệu nộp trước closed beta (X-06). Luật cho tối đa 60 ngày kể từ lần xử lý hoặc chuyển đầu tiên.
- Trước khi có hồ sơ: staging chỉ dùng dữ liệu tổng hợp; mọi luồng xuyên biên giới bị tắt trên dữ liệu thật.

### 20.3.8. Kê khai trên kho ứng dụng

- Apple App Privacy, privacy manifest và Google Data safety khai đúng các dữ liệu trên, kể cả của SDK.
- Danh sách SDK lấy từ sổ nhà cung cấp; CI kiểm tra khớp.
- Không có tracking qua ATT (không quảng cáo, không chia sẻ cho bên thứ ba vì mục đích quảng cáo).

## 20.4. Trạng thái

| Thực thể | Trạng thái | Chuyển tiếp |
| --- | --- | --- |
| `deletion_requests` | `pending_grace` → `cancelled` \| `processing` → `completed` \| `blocked_legal_hold` (chờ case đóng) → `processing` | Job và người dùng |
| `data_exports` | `queued` → `building` → `ready` → `expired` \| `failed` (thử lại tối đa 3 lần rồi cảnh báo) | Job |
| `dsr_requests` | `received` → `acknowledged` (≤ 2 ngày làm việc) → `in_progress` → `completed` \| `rejected` (có lý do) \| `extended` (một lần) | Admin |
| `user_consents` | Bản ghi chỉ thêm (append-only); trạng thái hiện hành = bản ghi mới nhất theo loại | Người dùng |

## 20.5. Màn hình

| ID | Mục đích | Nội dung chính |
| --- | --- | --- |
| AUTH-09 | Đồng ý khi đăng ký | 20.3.1; link tới từng văn bản |
| AUTH-12 | Xóa tài khoản | 20.3.3 |
| AI-06 | Đồng ý dùng AI | HM-LEGAL-012 |
| PRIV-01 | Quyền riêng tư | Mức hiển thị hồ sơ (11_PROF), ai được nhắn tin cho tôi (13_CHAT), danh sách theo dõi, thống kê dự đoán |
| PRIV-02 | Đã chặn | Danh sách người đã chặn, bỏ chặn (18_MODR) |
| PRIV-03 | Quản lý đồng ý | Bật hoặc tắt `analytics`, `ai_third_party`, `dm_processing`; xem version đã đồng ý |
| PRIV-04 | Bản sao dữ liệu | Yêu cầu xuất, trạng thái, tải về |
| LEGAL-01 | Văn bản pháp lý | Danh sách văn bản ở 20.3.2 |
| LEGAL-02 | Trợ giúp và liên hệ | Thông tin pháp lý (HM-LEGAL-009), gửi yêu cầu quyền riêng tư, gửi khiếu nại |
| LEGAL-03 | Đồng ý điều khoản mới | Chặn sử dụng tới khi đồng ý version major mới. Có nút xem thay đổi và nút xóa tài khoản |

## 20.6. API

| Method, path | Quyền | Mục đích | Idem |
| --- | --- | --- | --- |
| GET /legal/documents/current | anon | Danh sách văn bản hiện hành (type, version, url, hash) | — |
| GET /legal/operator-info | anon | Thông tin pháp lý của doanh nghiệp và giấy phép | — |
| GET /me/consents; PUT /me/consents/{type} | user, pend, lim | Xem và cấp hoặc rút đồng ý: `{action: grant\|withdraw, document_version}` | nat |
| POST /me/deletion-request; DELETE /me/deletion-request | user, lim | Yêu cầu, hủy yêu cầu xóa. Yêu cầu cần `reauth_token` (OTP) | IK; nat |
| POST /me/data-exports; GET /me/data-exports/{id} | user, lim | Xuất dữ liệu | IK |
| POST /me/privacy-requests | user, lim | Gửi yêu cầu chủ thể khác (`correction`, `objection`, `restriction`, `other`) | IK |
| POST /public/deletion-requests | anon (OTP) | Yêu cầu xóa từ web công khai | IK |

## 20.7. Dữ liệu

| Bảng | Cột chính |
| --- | --- |
| `legal_documents` | `id`, `doc_type`, `version_major`, `version_minor`, `content_md`, `content_hash`, `effective_at`, `approved_by` |
| `user_consents` | `id`, `user_id`, `consent_type`, `action`, `document_version`, `document_hash`, `surface`, `app_version`, `locale`, `occurred_at` (chỉ thêm) |
| `deletion_requests` | `id`, `user_id`, `requested_at`, `scheduled_for`, `status`, `channel` (`app`/`web`), `completed_at`, `hold_reason` |
| `deletion_log` | `user_id`, `completed_at` (dùng để phát lại sau khi restore backup) |
| `data_exports` | `id`, `user_id`, `status`, `object_key`, `expires_at`, `attempts` |
| `dsr_requests` | `id`, `user_id`, `type`, `received_at`, `acknowledged_at`, `due_at`, `extended_until`, `status`, `handler_id`, `resolution` |
| `legal_hold_records` | `id`, `subject_user_id`, `phone_e164_enc`, `record_type` (`login`, `logout`, `content_action`), `ip`, `occurred_at`, `expires_at` (schema riêng `legal`, chỉ role Compliance đọc được) |
| `privacy_breaches` | `id`, `detected_at`, `reported_at`, `scope`, `actions`, `retain_until` (5 năm) |

DDL đầy đủ ở P-G §G.5.

## 20.8. Sự kiện, thông báo, analytics

- **Sự kiện miền:** `consent.changed`, `deletion.requested`, `deletion.cancelled`, `deletion.completed`, `data_export.ready`.
- **Thông báo:** `security.deletion_requested`, `security.deletion_cancelled`, `security.data_export_ready` (17_NOTI).
- **Analytics:** chỉ `consent_changed` (không chứa nội dung), và chỉ khi có đồng ý `analytics`.

## 20.9. Cấu hình

| Key | Giá trị |
| --- | --- |
| `legal.revenue_features.enabled` | false |
| `legal.license.type` (mới) | `notification` cho tới khi có Giấy phép, sau đó `license` |
| `legal.license.number`, `legal.license.issued_at`, `legal.license.badge_html` (mới) | Nhập khi có giấy tờ |
| `legal.operator.*` (mới) | Tên, địa chỉ, điện thoại, email doanh nghiệp, người chịu trách nhiệm nội dung |
| `legal.thresholds.regular_users_per_month` (mới) | 1000 |
| `legal.thresholds.visits_per_month` (mới) | 10000 |
| `legal.thresholds.alert_ratio` (mới) | 0.8 |
| `legal.name_denylist.press_terms` | Danh sách do Compliance quản lý |
| `legal.policy_recheck.interval_days` | 90 |
| `privacy.deletion.grace_days` | 14 |
| `privacy.dsr.deletion_deadline_days` | 20 |
| `privacy.dsr.access_deadline_days` | 10 |
| `privacy.consent.withdrawal_deadline_days` | 15 |
| `priv.deletion.public_hide_minutes` | 15 |
| `privacy.export.cooldown_days` | 30 |
| `privacy.export.download_ttl_hours` | 48 |
| `data.retention.deleted_content_days` | 30 |
| `data.retention.legal_hold_days` | 730 |
| `auth.login_log.retention_days` | 730 |
| `ops.logs.security_retention_days` (mới) | 400 |

## 20.10. Bảo mật

- Kho pháp lý nằm ở schema riêng `legal`, được mã hóa. Chỉ role `compliance_officer` đọc được qua 19_ADM, và mỗi lần đọc đều có audit.
- File export lưu trong bucket riêng, mã hóa, có thời hạn. Link tải không công khai.
- Dữ liệu C4 (analytics hành vi, bằng chứng CSAM) có quyền truy cập riêng, ghi audit.

## 20.11. Acceptance criteria và test case

| AC | Given / When / Then |
| --- | --- |
| AC-PRIV-11 | Given người dùng gửi yêu cầu xóa, When trong 15 phút, Then hồ sơ, bài và bình luận không còn hiện với người khác. When 14 ngày trôi qua mà không hủy, Then job xóa chạy và hoàn tất trước ngày 20. Dữ liệu trong kho pháp lý còn lại đúng loại và có `expires_at` sau 730 ngày |
| AC-PRIV-12 | Given yêu cầu xóa đang trong ân hạn, When người dùng chỉ đăng nhập mà không bấm hủy, Then yêu cầu vẫn giữ nguyên. When bấm "Hủy yêu cầu xóa", Then tài khoản hoạt động lại |
| AC-PRIV-13 | Given người dùng chưa đồng ý `analytics`, When dùng app, Then không có sự kiện hành vi nào gắn với người đó được ghi. When bật rồi tắt, Then việc ghi dừng ngay; dữ liệu cũ bị xóa trong 15 ngày |
| AC-PRIV-14 | Given chưa đồng ý `ai_third_party`, When gửi câu hỏi AI, Then bị từ chối `AI_CONSENT_REQUIRED` (16_AI) và app mở AI-06 |
| AC-PRIV-15 | Given yêu cầu xuất dữ liệu, Then ZIP có đủ các nhóm ở 20.3.5, không chứa danh tính người báo cáo, và link hết hạn sau 48 giờ |
| AC-PRIV-16 | Given văn bản `terms` có version major mới, When người dùng mở app, Then bị chặn ở LEGAL-03 tới khi đồng ý (vẫn xóa được tài khoản) |
| AC-PRIV-17 | Given `legal.license.type = notification` và MAU đạt 800, Then admin nhận cảnh báo ngưỡng |
| AC-PRIV-18 | Given khôi phục DB từ backup trước thời điểm một tài khoản bị xóa, When chạy quy trình restore, Then `deletion_log` được phát lại và tài khoản đó không xuất hiện lại |
| AC-PRIV-19 | Header màn chính hiện tên app và dòng "Mạng xã hội"; LEGAL-02 hiện đúng thông tin trong `legal.operator.*` và số giấy phép |

| TC | Kiểm tra | AC/HM |
| --- | --- | --- |
| TC-PRIV-001 | Job xóa chạy hai lần cho cùng user → kết quả giống nhau, không lỗi | HM-PRIV-510 |
| TC-PRIV-002 | User có case kiểm duyệt đang mở → `blocked_legal_hold`, xóa tiếp khi case đóng, vẫn trước hạn 20 ngày hoặc ghi gia hạn có lý do | HM-PRIV-514 |
| TC-PRIV-003 | Sau xóa: tìm theo số điện thoại cũ không ra gì trong schema chính; số đó đăng ký mới được | 20.3.3 |
| TC-PRIV-004 | Prompt gửi LLM (bắt bằng gateway mock) không chứa số điện thoại, họ tên, ngày sinh | HM-LEGAL-012 |
| TC-PRIV-005 | API doanh thu bất kỳ khi flag tắt → `FEATURE_DISABLED` | HM-LEGAL-001 |
| TC-PRIV-006 | CI fail khi thêm SDK không có trong sổ nhà cung cấp | HM-LEGAL-014 |
| TC-PRIV-007 | Clock inject: yêu cầu DSR có `due_at` đúng 10/15/20 ngày lịch; cảnh báo lúc còn 2 ngày | HM-PRIV-514 |

## 20.12. Giả định, yêu cầu tới chương khác

- ASM-300 [XNBN, X-01]: "lượt truy cập" trong app được đếm bằng số phiên mở app. Luật sư xác nhận cách đếm.
- ASM-301 [XNBN]: thống kê gộp từ log vận hành (HM-PRIV-516) không cần đồng ý `analytics`.
- **Yêu cầu tới chương khác:**
  - 16_AI: chặn câu hỏi khi chưa có `ai_third_party`.
  - 13_CHAT: màn đồng ý `dm_processing`.
  - 19_ADM: ADM-15 yêu cầu pháp lý, màn DSR, xem kho pháp lý.
  - 21_ANL: kiểm tra đồng ý trước khi ghi sự kiện.
  - 03: runbook vi phạm dữ liệu 72 giờ, schema `legal`.

## 20.13. Ghi đè phụ lục

| Phụ lục | Mục | Bị thay thế | Quy định v3.0 |
| --- | --- | --- | --- |
| P-K | HM-LEGAL-002 | `verification_status` với `unverified`, `eid_verified` | Mọi tài khoản đã xác thực số di động; không có số định danh ở MVP |
| P-K | HM-LEGAL-008 | Có `marketing`, `rdm_pool` | MVP chỉ có 6 loại ở 20.3.1 |
| P-K | K-VN-01 | Ngưỡng chưa rõ | Ngưỡng NĐ 147 Đ24 k6a: trên 1.000 người sử dụng thường xuyên/tháng hoặc từ 10.000 lượt truy cập/tháng → cần Giấy phép |
| P-J | J.9 HM-PRIV-509 | "dữ liệu của minor truy cập như C4"; tin nhắn khi xóa có hai phương án | Dữ liệu người dưới 18 tuổi truy cập ở mức C4 (HM-PRIV-518); tin nhắn: xóa nội dung, người kia thấy "Tin nhắn đã bị xóa"; dữ liệu hành vi xếp C4 |
| P-J | J.9 HM-PRIV-510 | Thu hồi token Sign in with Apple, rút khỏi pool | Không có đăng nhập Apple và pool ở MVP |
| P-B | `privacy.export.link_ttl_days = 2` | Hai tham số trùng nghĩa | Dùng `privacy.export.download_ttl_hours = 48` |
| P-K | K-VN-05 | Cơ chế cho người dưới 16 | Luồng phụ huynh và Khu vực phụ huynh ở chương 22 (APR-002) |
| §20 (v2.0) | | "cần luật sư rà soát trước phát hành" | Các mục cụ thể nằm ở danh sách [XNBN] 2.6 |
