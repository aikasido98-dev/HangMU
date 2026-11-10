# 41. Phụ lục tra cứu

## 41.1. Thuật ngữ

| Thuật ngữ | Định nghĩa | Không nhầm với |
| --- | --- | --- |
| MVP, V1, V2 | Phạm vi phát hành (01 §1.5). MVP = closed beta và bản 1.0 | Pha triển khai, slice (31 §31.6) |
| Slice | Một lát dọc của MVP, deploy độc lập (31 §31.6) | Phase |
| G0–G8 | Cổng duyệt của người (31 §31.5) | Gate phát hành ở [XNBN] |
| APR | Biên bản phê duyệt của PO. APR-001 chốt toàn bộ spec v3.0 | — |
| [XNBN] | Xác nhận bên ngoài cần có trước một gate phát hành; không chặn code (02 §2.6) | [V1]/[V2] |
| CR | Change Request: mọi thay đổi phạm vi, luật, contract sau G0 | ASM (giả định của agent) |
| Mạng xã hội lưu lượng lớn | Theo NĐ 147 Đ24 k6a: trên 1.000 người sử dụng thường xuyên/tháng hoặc từ 10.000 lượt truy cập/tháng; cần Giấy phép | Mạng lưu lượng thấp: chỉ cần Giấy xác nhận thông báo |
| Nhóm chat | Hội thoại nhiều người, vào bằng lời mời, tối đa 100 thành viên; không có feed, không khám phá công khai | Fan Squad [V1] |
| Match Room | Phòng chat chữ duy nhất của một trận chính thức của MU, do hệ thống tạo, mở 60 phút trước trận, chỉ đọc 60 phút sau trận (DEC-015) | Nhóm chat, Watch Party [V2] |
| Dự đoán | Trò chơi điện tử G2 (APR-002): dự đoán tỷ số hết thời gian chính thức (90 phút + bù giờ) của một trận chính thức; miễn phí, không thưởng, không cá cược | Trò chơi, cá cược (không dùng những từ này trong UI) |
| Điểm dự đoán | Chỉ sinh từ chấm điểm (5/3/2/0); quyết định leaderboard; không mua, đổi, chuyển | Fan Point [V1], tiền ảo [V2] |
| Rule version | Phiên bản luật chấm điểm, lưu dạng dữ liệu; mỗi điểm gắn với một rule version | — |
| Void | Dự đoán không được tính điểm (hoãn, hủy, xử thắng, bỏ dở quá hạn); có bút toán đảo nếu đã chấm | Xóa |
| Shadow ingestion | Chạy song song provider dự phòng để đối chiếu, không hiển thị | Failover |
| Grounded answer | Câu trả lời AI có nguồn từ KB hoặc tool | Trao đổi (discussion), không có dữ kiện cụ thể |
| KB | Kho tri thức nội bộ của AI do đội nội dung viết | Dữ liệu provider |
| T0 / T1 | Bộ đếm gộp không định danh / sự kiện giả danh cần đồng ý (21_ANL) | Log bảo mật, audit |
| Kho pháp lý | Bộ dữ liệu tối thiểu giữ 24 tháng theo NĐ 147 Đ27 k2b, schema `legal` | Backup |
| S0–S3 | Mức độ nghiêm trọng của vụ việc kiểm duyệt (18_MODR) | S1–S4 mức độ lỗi phần mềm (30 §30.9) |
| Strike | Điểm vi phạm có thời hạn, dẫn tới xử phạt theo thang (18_MODR) | — |
| Idempotency | Gửi lại cùng một yêu cầu không tạo tác động trùng | — |
| Outbox | Ghi sự kiện cùng transaction nghiệp vụ, relay phát sau | — |
| SLO, p95/p99 | Mục tiêu chất lượng đo được; 95%/99% request nhanh hơn giá trị đó | — |
| Feature flag | Công tắc bật/tắt tính năng MVP mà không phát hành code mới; không dùng cho V1/V2 | Tham số cấu hình |
| Ledger | Sổ cái chỉ thêm để truy vết biến động điểm | — |
| Theo dõi / bạn bè | Theo dõi là một chiều; bạn bè [V1] là theo dõi lẫn nhau | — |
| Nhóm tuổi (`age_band`) | `under_13`, `13_15`, `16_17`, `18_plus`, tính theo ngày sinh khai và giờ Việt Nam (22.2) | Phân loại độ tuổi trò chơi (00+, 12+, 16+, 18+) |
| Phụ huynh (`guardian`) | Cha, mẹ hoặc người giám hộ đăng ký và đồng ý thay cho trẻ dưới 16 tuổi, đăng nhập bằng số điện thoại của mình (22.3) | Người theo dõi |
| Khu vực phụ huynh | Màn MINR-01: thời gian chơi, hoạt động, cài đặt, đồng ý, xóa dữ liệu của trẻ (22.4) | Cài đặt của trẻ |
| Thời gian chơi | Thời gian dùng app (mặc định toàn app) của người dưới 18 tuổi, tối đa 60 phút mỗi game và 180 phút mỗi ngày (22.6) | Phiên đăng nhập |
| `adults_only` | Nhãn nội dung không phù hợp với trẻ em; người dưới 18 tuổi không thấy (22.7) | Nội dung bị gỡ |
| Trò chơi G2 | Trò chơi điện tử chỉ có tương tác giữa người chơi với máy chủ của doanh nghiệp (NĐ 147 Đ37); cần Giấy chứng nhận và thông báo phát hành | G1 (nhiều người chơi tương tác đồng thời, cần giấy phép) |
| Pseudonymize | Thay định danh bằng giá trị không truy ngược được; dùng khi xóa tài khoản cho dữ liệu cần giữ (dự đoán, ledger) | Ẩn danh hoàn toàn |

## 41.2. Backlog sau MVP

Mỗi mục cần CR có APR trước khi thiết kế. Điều kiện nêu ở cột phải phải có trước khi làm.

| Giai đoạn | Tính năng | Điều kiện trước |
| --- | --- | --- |
| V1 | Bộ lọc "Đang thảo luận" | Công bố rule phân phối nội dung (NĐ 147 Đ28 k2e) |
| V1 | Video, GIF, ảnh trong tin nhắn | Mở rộng pipeline media; đánh giá lại DPIA |
| V1 | Typing, read receipt, presence (opt-in) | Đánh giá quyền riêng tư |
| V1 | Thông báo sự kiện trận, giờ yên lặng | Đủ năng lực push ngày trận (load test) |
| V1 | Leaderboard bạn bè, quiz, Fan Challenge, poll | Luật sư xác nhận phân loại trò chơi (X-03) |
| V1 | Huy hiệu, Hall of Fame, showcase, Fan Point | Rule cấp huy hiệu công bố; tra cứu tên (DEC-011) |
| V1 | Fan Squad | Mô hình quản trị cộng đồng con |
| V1 | Gói trả phí, quota AI premium | Giấy phép mạng xã hội; IAP; DEC-006 |
| V1 | Đăng nhập phụ Apple/Google | Sign in with Apple bắt buộc nếu có Google (Apple 4.8) |
| V1 | OTP qua Zalo ZNS; phân loại văn bản tự động | Đánh giá chi phí; luật sư xác nhận ZNS thỏa yêu cầu xác thực |
| V1 | Chia phòng trận (sharding phòng) | Số đo vượt năng lực ở 03 §3.12 |
| V1 | Đội hình, diễn biến trận, thống kê cầu thủ | Có nguồn dữ liệu trả phí hoặc gói API cho phép (APR-002 chỉ dùng gói miễn phí) |
| V2 | Kết nối fan (Red Devils Match) | 18+; DPIA riêng; luật sư; khai mục Dating trên App Store; cân nhắc app riêng |
| V2 | Tiền ảo, cosmetic, Battle Pass | Giấy phép; phân loại pháp lý; IAP; tên trung tính |
| V2 | Fan Shop, Fan Club tiers, Watch Party, Match Day Club | Luật TMĐT; Giấy phép; đánh giá tải voice |
| Ngoài phạm vi | Quảng cáo, ad-free, virtual gifts, livestream, web người dùng, giao diện tiếng Anh, creator analytics | CR riêng |

## 41.3. Truy vết v2.0 → v3.1

| Mục v2.0 | Chương v3.1 | Ghi chú |
| --- | --- | --- |
| §0 Cách dùng, nhãn, luật bất biến, quy trình thiếu yêu cầu | 00 | Nhãn rút còn ĐÃ CHỐT, [XNBN], [V1]/[V2] |
| §1 Tầm nhìn, trụ cột, persona, nguyên tắc | 01 §1.1–1.4 | — |
| §2 Phạm vi | 01 §1.5 | Ma trận hợp nhất 41 dòng |
| §3 Điều hướng, bản đồ màn hình | 01 §1.6 | — |
| §4 UI/UX chung, design system, trạng thái | 01 §1.6 | — |
| §5 Module A — Auth, hồ sơ | 10, 11 | Bỏ email, mật khẩu, social login |
| §6.1–6.2 Feed, reaction, comment, follow | 12, 11 | — |
| §6.3 Moderation | 18, 19 | — |
| §7.1–7.2 Chat 1:1, nhóm | 13 | — |
| §7.3 Match Room | 13 | MVP sau flag |
| §7.4 WebSocket | 03 §3.4, 13 | — |
| §8 Match Center | 14 | — |
| §9 Prediction, leaderboard | 15 | Quiz, Fan Challenge là V1 |
| §10 AI Manucian | 16 | — |
| §11 Red Devils Match | 41.2 (V2) | — |
| §12 Identity, badges, My Old Trafford | 11 (identity); 41.2 (V1) | — |
| §13 Virtual economy, subscription | 41.2 (V1/V2) | — |
| §14 Fan Club, Squad, Watch Party, Match Day Club | 41.2 (V1/V2) | — |
| §15 Notifications | 17 | — |
| §16 Admin | 19 | — |
| §17 Database | 03 §3.6 và các chương module | DDL đầy đủ ở P-G |
| §18 Backend, API | 03, các chương module | — |
| §19 NFR, load test | 03 §3.12–3.13 | — |
| §20 Security, privacy, compliance | 03 §3.10, 20, 18 | — |
| §21 Analytics | 21 | — |
| §22 QA | 30 | — |
| §23 Roadmap | 01 §1.8, 31 §31.6 | — |
| §24, §25 Prompt | 31 §31.7 | — |
| §26 Decision log | 02 | DEC-001…057 đã chốt |
| §27 Nguồn tham chiếu | 20, nghiên cứu ngày 09/11/2026 | — |
| §28, §29 Checklist, thứ tự triển khai | 31 | — |
| §30 Glossary | 41.1 | — |

**AC của v2.0 (số cũ 11–60):**

| Số cũ | ID v3.1 | Chương |
| --- | --- | --- |
| 11–15 | AC-AUTH-01…05 | 10, 11 (AC-AUTH-05) |
| 16–20 | AC-COMM-01…05 | 12, 18 |
| 21–25 | AC-CHAT-01…05 | 13 |
| 26–30 | AC-MATCH-01…05 | 14 |
| 31–35 | AC-PRED-01…05 | 15 |
| 36–47 | Bước pipeline AI và AC-AI-01…05 | 16 |
| 48–60 | Red Devils Match | V2, không dùng ở MVP |

## 41.4. Sổ giả định (ASM) và Change Request (CR)

Hai bảng dưới được sinh tự động khi đóng gói, từ các mục "Giả định" của từng chương và phụ lục. Agent thêm giả định mới vào `docs/assumptions.md` theo mẫu ASM, không sửa bảng này.

### 41.4.1. Giả định (ASM)

| ID | Nội dung | Ở |
| --- | --- | --- |
| ASM-001 | Câu bắt buộc không nhãn của v2.0 là ý định của PO (BASELINE v2.0) \| §0.1 nói mọi yêu cầu đã được phân loại \| Gỡ phần đã làm \| PO \| Chờ duyệt ở G0 | P-A1 |
| ASM-002 | P0–P5 của §23 là MVP; closed beta chạy bản MVP \| §23 đặt beta ở P5 \| Lệch lịch V1 \| PO \| Chờ duyệt | P-A1 |
| ASM-003 | "squad" ở §1.3 là Fan Squad \| Ngữ cảnh persona \| Thiếu màn đội hình cầu thủ \| PO \| Chờ duyệt | P-A1 |
| ASM-004 | "bạn bè" ở §9.2 là theo dõi lẫn nhau \| §17 không có quan hệ bạn bè \| Đổi logic leaderboard \| PO \| Chờ duyệt | P-A1 |
| ASM-005 | Mobile MVP chỉ hướng dọc trên điện thoại; tablet dùng layout điện thoại giới hạn `ui.content.max_width_dp` \| Giảm phạm vi thiết kế, test \| Thêm layout tablet/ngang \| PO, Lead Designer | P-E |
| ASM-006 | MVP chỉ tiếng Việt; chuỗi đã externalize \| §19 "Vietnamese-first" \| Thêm bản dịch, QA \| PO | P-E |
| ASM-007 | Mọi màn yêu cầu đăng nhập trừ AUTH, LEGAL, NAV-01/03/04/06; không chế độ khách \| Spec không có guest mode \| Thiết kế quyền cho khách; Phụ lục K kiểm tra chính sách nền tảng về bắt buộc đăng nhập \| PO, Phụ lục K | P-E |
| ASM-008 | Match widget và tab Match hiển thị trận của Manchester United theo phạm vi giải do DEC-003/Phụ lục H/I chốt \| Định vị §1.1 \| Đổi bố cục MATCH-01, NAV-02 \| PO, Phụ lục H/I | P-E |
| ASM-009 | Tin nhắn chat không xuất hiện trong NOTI-01 \| Tránh trùng unread ở CHAT-01 \| Thêm loại vào NOTI-01 \| PO | P-E |
| ASM-010 | Không hiển thị read receipt, typing, online ở MVP \| DEC-009 chưa chốt (§7.1) \| Thêm UI trạng thái \| PO | P-E |
| ASM-013 | Phạm vi MVP theo bảng §2 cho tới khi mâu thuẫn §2 ↔ §7.3 ("room chính thức ... cho MVP") ↔ §23 P4 được xử lý \| suite ROOM, AI citation vào cổng MVP \| PO | P-M |
| ASM-014 | Closed beta chạy trên production (invite + feature flag) \| cần môi trường beta riêng \| PO + SRE | P-M |
| ASM-015 | Provider (DEC-003) có sandbox hoặc cho lưu payload; nếu không, mock dựng từ tài liệu provider \| mock lệch thực tế; thêm contract test với provider \| Tech lead | P-M |
| ASM-016 | OpenAPI được duyệt trước khi tích hợp (§29 #77) và là nguồn cho contract test \| không chạy được contract test \| Architect | P-M |
| ASM-017 | (chờ duyệt, PO): MVP có follow (§6.2) và tìm người (§3); nếu sai, bỏ dòng tương ứng ở C.1.4, C.2.2. | P-C |
| ASM-018 | (chờ duyệt, Architect): `dm_allow_from` lưu trong `field_visibility`/cài đặt hồ sơ (G.2 thay `privacy_json`); nếu cần lọc nhanh thì tách thành cột. | P-C |
| ASM-019 | (chờ duyệt, PO): chưa biết có IdP doanh nghiệp; nếu không, dùng tài khoản nội bộ + WebAuthn. | P-J |
| ASM-020 | (chờ duyệt, PO): MVP chỉ ảnh tĩnh (DEC-017), DM chỉ text (§7.1); nếu sai, thêm pipeline video/DM media và DPIA. | P-J |
| ASM-021 | (chờ duyệt, Safety Lead): moderator nói tiếng Việt, làm theo giờ Việt Nam. | P-J |
| ASM-022 | [ĐÃ CHỐT]: đơn vị vận hành là doanh nghiệp thành lập tại Việt Nam. Nếu sai (đơn vị nước ngoài), K-VN-01…05 phải đánh giá lại theo chế độ cung cấp thông tin xuyên biên giới (NĐ 147 Đ23) và Đ37 k4 (game chỉ do doanh nghiệp | P-K |
| ASM-023 | [ĐÃ CHỐT]: người dùng chủ yếu ở Việt Nam; phân phối qua App Store, Google Play và web. | P-K |
| ASM-024 | [ĐÃ CHỐT]: chính sách nền tảng như tại ngày kiểm tra (Apple Guidelines ghi "Last Updated: October 16, 2026"). | P-K |
| ASM-025 | Nguồn tách tỷ số theo giai đoạn: football-data.org v4 có `score.duration`, `regularTime`, `extraTime`, `penalties`; API-Football có `score.fulltime`, `extratime`, `penalty`. Xác nhận bằng payload ghi sẵn trước closed bet | 14 |
| ASM-026 | ID trận của nguồn giữ nguyên khi đổi giờ/hoãn; luồng re-link 14.3.5 phòng trường hợp sai \| Tăng case re-link \| Tech Lead | 14 |
| ASM-027 | Không còn dùng (APR-002: không có diễn biến trận ở MVP) \| — \| — | 14 |
| ASM-028 | Thiết bị cung cấp được múi giờ IANA \| Phải hỏi múi giờ người dùng \| Phụ lục E | P-H |
| ASM-029 | (giữ) \| Đội nội dung soạn đủ KB tiếng Việt cho các nhóm eval trước closed beta \| P-I \| Nhiều câu `no_source`, không đạt citation recall \| PO | 16 |
| ASM-030 | (sửa theo APR-002) \| Điều khoản gói miễn phí của football-data.org và API-Football cho phép dùng dữ liệu trận trong câu trả lời AI (X-07) \| DEC-003, DEC-028 \| Tool tắt, dùng R6 \| Tech Lead | 16 |
| ASM-031 | (đã xử lý bởi DEC-037) \| Vendor không dùng dữ liệu để huấn luyện, có DPA \| — \| — \| — | 16 |
| ASM-032 | Repo trên GitHub (Actions, CODEOWNERS, Environments, OIDC) \| Phổ biến, đủ tính năng cho L.3, L.5 \| Ánh xạ L.3, L.5 sang công cụ tương đương \| Tech Lead \| Chờ duyệt | P-L |
| ASM-033 | Agent dùng tài khoản bot riêng: ghi nhánh, mở PR; không approve, bypass, deploy; không giữ secret staging/production \| Quyền tối thiểu, A.7.6 \| Thiết kế lại quyền (DEC-030) \| PO, Tech Lead \| Chờ duyệt | P-L |
| ASM-034 | Web MVP gồm admin và trang pháp lý (khuyến nghị DEC-014) \| A.5 #45 \| Thêm SSR công khai, SEO, mục tiêu LCP (N.2) \| PO \| Chờ duyệt | P-L |
| ASM-035 | (tham số load profile) ở N.3. | P-L |
| ASM-036 | LLM, FCM/APNs, Sentry SaaS (nếu dùng) xử lý dữ liệu ngoài Việt Nam \| Nhà cung cấp quốc tế \| Thuộc DEC-023; cần luật sư xác nhận \| PO, luật sư \| Chờ duyệt | P-L |
| ASM-200 | aggregator SMS trả DLR trong ≤ 60 giây cho đa số tin. Nếu sai, cần đổi cách tính "lỗi gửi" sang hết thời gian chờ. | 10 |
| ASM-201 | đầu số di động Việt Nam lấy từ danh sách cấu hình `auth.phone.vn_mobile_prefixes` (mới). Admin cập nhật khi nhà mạng thêm đầu số. | 10 |
| ASM-210 | 24 avatar có sẵn do designer vẽ, không dùng hình cầu thủ hay crest. | 11 |
| ASM-220 | Hash CSAM tính trên bản gốc (SHA-256, PDQ) và PDQ trên bản re-encode \| Danh sách hash khớp chính xác cần tệp gốc; PDQ bản đầu ra bắt biến thể \| Bỏ sót ảnh khớp danh sách SHA/MD5 \| Tech Lead, Safety Lead | 12 |
| ASM-221 | Dịch vụ hash từ xa (PhotoDNA Cloud, Google Content Safety API) chỉ nhận bản re-encode và chỉ sau khi nộp hồ sơ chuyển dữ liệu (X-06); HMA tại Việt Nam là đường chính \| DEC-017 cho phép các nguồn này; DEC-023 hạn chế dữ l | 12 |
| ASM-222 | MVP không có ghim bài \| DEC-013 chỉ có feed sắp theo thời gian; giảm nhánh \| Thêm cột, quyền Community Manager (CR-220) \| PO | 12 |
| ASM-223 | "Tài khoản mới" cho giới hạn chống spam dùng chung định nghĩa 72 giờ của DEC-020 \| Một định nghĩa duy nhất \| Đổi khóa ở R4 \| Safety Lead | 12 |
| ASM-224 | Kết quả tìm bài sắp theo thời gian, không xếp theo độ liên quan \| Cursor ổn định; không phải công bố rule xếp hạng (K-VN-09) \| Thêm xếp hạng cần công bố rule \| PO | 12 |
| ASM-225 | Bài chưa `published` của tác giả không nằm trong feed; tác giả xem ở PROF-01, COMM-03 \| Keyset theo `published_at` \| Thêm khối "Bài của bạn đang chờ duyệt" ở COMM-01 \| PO | 12 |
| ASM-226 | Bài của tác giả đang chờ xóa tài khoản bị ẩn khỏi feed, tìm kiếm \| DEC-012 "ẩn tài khoản ngay" \| Bài hiện lại trong ân hạn \| Compliance Officer | 12 |
| ASM-227 | Sửa bài `published` mà hook trả `hold` thì bài về `pending_moderation` \| DEC-020 áp cho nội dung, không chỉ lúc tạo \| Nội dung vi phạm lọt qua đường sửa \| Safety Lead | 12 |
| ASM-228 | Feed "Theo dõi" gồm cả bài của chính viewer \| Người dùng thấy bài mình vừa đăng \| Đổi điều kiện truy vấn \| PO | 12 |
| ASM-229 | Quyết định của moderator với bài có ảnh `pending_review` áp cho cả bài và ảnh \| Một thao tác, không trạng thái lệch \| Thêm thao tác duyệt từng ảnh ở ADM-16 \| Safety Lead | 12 |
| ASM-230 | Người `under_13`, `13_15` không upload ảnh ở mọi `purpose`, kể cả `group_avatar` \| 22 §22.5 cấm ảnh trong bài và chỉ cho avatar có sẵn; một quy tắc cho mọi ảnh tải lên \| Mở `group_avatar` cho `13_15` cần CR \| Safety Lead | 12 |
| ASM-231 | Mention và gợi ý mention dùng cùng điều kiện với tìm kiếm người dùng ở 22 §22.5 \| Mention sinh thông báo, là một cách người lớn liên hệ trẻ em \| Người lớn trả lời bình luận của người `13_15` không gửi được thông báo tới  | 12 |
| ASM-232 | Bài `adults_only` trả 404 với người dưới 18 tuổi ở `GET /posts/{id}`; bình luận `adults_only` hiện placeholder \| 22 §22.7 chỉ nêu feed, tìm kiếm, thông báo và luồng bình luận; link chia sẻ dùng cùng predicate \| Hiện thêm | 12 |
| ASM-233 | Đóng phòng là cuối cùng cho trận đó \| Lệnh mở lại cần CR \| Tech Lead | 13 |
| ASM-234 | Phòng tự chỉ đọc sau `kickoff_at + 6 giờ` khi không có trạng thái kết thúc, để không giữ phòng mở ngoài khung trực \| Chỉnh tham số \| Tech Lead | 13 |
| ASM-235 | Badge tab đếm tin chưa đọc, không đếm lời mời; lời mời hiện số ở CHAT-01 \| Cộng lời mời vào badge \| Tech Lead | 13 |
| ASM-236 | Staff không gửi tin trong phòng; thông báo của moderator là tin hệ thống sinh từ hành động \| Tin của moderator cần CR \| Tech Lead | 13 |
| ASM-237 | Cột `16_17` của 22 §22.5 "chỉ với người đã theo dõi lẫn nhau" áp cho mọi người kia (cả người dưới 18 tuổi), theo cả hai chiều, nên không có lời mời nhắn tin nào liên quan tới người dưới 18 tuổi (mức hạn chế hơn) \| Cho ng | 13 |
| ASM-238 | Nhóm có thành viên `13_15` mất điều kiện "mọi thành viên dưới 18 tuổi" thì chặn quyền của thành viên `13_15`, không tự gỡ ai và không tin hệ thống (không lộ tuổi) \| Tự gỡ thành viên cần CR \| Safety Lead | 13 |
| ASM-239 | Consent `chat_messaging` của trẻ `13_15` do phụ huynh cấp khi bật công tắc tin nhắn hoặc nhóm (Luật 91 Đ24), trẻ chỉ đọc sheet \| Nếu luật sư cho trẻ tự xác nhận kèm phụ huynh thì thêm bước xác nhận của trẻ (X-14) \| Compl | 13 |
| ASM-240 | Ánh xạ status và tỷ số của API-Football, cách báo hết quota (200 kèm `errors.requests`) dựa trên kiến thức cũ. Gói Free truy cập được mùa hiện hành của các giải MU tham dự. Xác nhận bằng payload ghi sẵn trước closed beta | 14 |
| ASM-241 | `score.fulltime` của API-Football và `score.regularTime` của football-data.org là tỷ số hết 90 phút cộng bù giờ, không gồm hiệp phụ \| Đề xuất sai cho trận có hiệp phụ; giảm thiểu bằng đối soát hai nguồn và người xác nhận | 14 |
| ASM-242 | Không còn dùng (APR-002: không có VAR ở MVP) \| — \| — | 14 |
| ASM-243 | Hiển thị theo múi giờ thiết bị, dự phòng Asia/Ho_Chi_Minh; văn bản server dùng Asia/Ho_Chi_Minh \| Người dùng ở nước ngoài thấy giờ khác push \| PO | 14 |
| ASM-244 | Điều khoản gói Free cho lưu lâu dài dữ kiện đã chuẩn hóa (lịch, tỷ số, bảng xếp hạng) (X-07); nếu không, chỉ giữ `result_home/away` đã xác nhận cho leaderboard \| Mất lịch sử hiển thị \| Tech Lead, PO | 14 |
| ASM-245 | Liên kết đội/giải giữa các nguồn do người làm, không tự khớp tên \| Thêm việc vận hành mỗi mùa \| PO | 14 |
| ASM-246 | Quyết định đá tiếp/đá lại của trận bỏ dở luôn do người nhập, vì nguồn không báo tin cậy \| Chậm xử lý dự đoán \| PO | 14 |
| ASM-247 | Tỷ số trực tiếp của gói Free có độ trễ. MVP không đặt mục tiêu độ trễ, chỉ hiện nhãn "Tỷ số có thể trễ". Trong closed beta đo độ trễ của từng nguồn để chỉnh polling \| Người dùng phàn nàn tỷ số chậm; chỉnh chu kỳ trong kh | 14 |
| ASM-248 | Chỉ nguồn gốc của giải tạo fixture; giải mới từ api_football chờ vận hành phân loại \| Thiếu trận vài giờ khi có giải mới; alert `unclassified_competition` ngay khi thấy \| Tech Lead | 14 |
| ASM-249 | football-data.org v4: `SCHEDULED` là chưa chốt giờ, `TIMED` là đã chốt giờ; `PAUSED` dùng cho mọi quãng nghỉ; `fullTime` của trận luân lưu có thể gồm hoặc không gồm bàn luân lưu. Xác nhận bằng payload ghi sẵn trước close | 14 |
| ASM-250 | Tham gia dự đoán thì nickname được hiện trên leaderboard, bất kể mức hiển thị "thống kê dự đoán" trên hồ sơ. Mức hiển thị đó chỉ áp cho khối thống kê ở PROF-01/02. PRED-05 nêu rõ điều này \| DEC-005 có nói nickname luôn c | 15 |
| ASM-251 | `fixture_id` giữ nguyên khi trận dời giờ hoặc hoãn (X-07 điểm 4). Nếu provider đổi danh tính, vận hành gộp fixture ở ADM-11 (14_MATCH), PRED trỏ lượt sang fixture mới bằng migration dữ liệu có duyệt hai người \| DEC-003 \| | 15 |
| ASM-252 | Phân biệt "đá tiếp" với "đá lại" sau khi bỏ dở dựa trên chuỗi status (mục 17). Nhân sự có thể thay bằng quyết định `void` hai người \| DEC-026 \| Chấm hoặc void nhầm trận bỏ dở hiếm gặp \| Tech Lead | 15 |
| ASM-253 | Reveal PRED-06 được lưu cục bộ trên từng bản cài đặt, nên có thể phát lại trên thiết bị thứ hai \| Tránh thêm API ghi \| Người dùng nhiều thiết bị thấy reveal hai lần \| Lead Designer | 15 |
| ASM-254 | `outcome_count` dùng cho tie-break là số dự đoán đúng kết quả, gồm cả đúng tỷ số và đúng hiệu số \| DEC-002 không định nghĩa rõ \| Đổi thứ tự trong vài trường hợp đồng điểm \| PO | 15 |
| ASM-255 | `prediction.reminder` chỉ gửi cho người đã bật nhóm nhắc và chưa dự đoán trong lượt \| Nhắc người đã dự đoán không có giá trị \| Đổi bộ lọc người nhận \| PO | 15 |
| ASM-256 | Mùa lưu ở bảng `prediction_seasons`, không ở config key. Trận ngoài mọi mùa chỉ có leaderboard theo trận \| DEC-034 "mùa do admin cấu hình"; cần lịch sử mùa \| Thêm migration \| Tech Lead | 15 |
| ASM-257 | Chấm lại thủ công sau khi mùa đã đóng tạo snapshot version mới thay vì giữ bất biến. MVP không có huy hiệu nào dựa vào snapshot \| Người dùng cần thứ hạng đúng \| Khi có huy hiệu [V1] phải xem lại \| PO | 15 |
| ASM-258 | Khi tắt `feature.pred.enabled`, các job vẫn chạy. Dữ liệu vẫn được tạo nhưng không hiển thị \| Bật lại không cần sửa dữ liệu \| Nếu luật sư yêu cầu ngừng xử lý hẳn thì thêm công tắc job \| Tech Lead, luật sư | 15 |
| ASM-260 | Bản chụp đã che PII trong báo cáo được giữ 180 ngày kể cả khi người dùng xóa lịch sử, có thông báo trên AI-05 \| Cần bằng chứng để xử lý báo cáo \| Luật sư không chấp nhận: xóa bản chụp cùng lịch sử \| Luật sư, Compliance O | 16 |
| ASM-261 | `ai.retrieval.min_rerank_score = 0.3` là điểm khởi đầu \| Chưa có số đo trên KB thật \| Quá cao: nhiều `no_source`; quá thấp: trích sai. Hiệu chỉnh ở bake-off \| Tech Lead | 16 |
| ASM-262 | Phần trước LLM (guard, quota, truy hồi, rerank CPU) đạt p95 ≤ 1,5 s \| R6 ước rerank CPU 0,6–1,2 s \| Vượt: giảm `ai.retrieval.candidates` xuống 24 hoặc rerank trên GPU \| Tech Lead | 16 |
| ASM-263 | AI luôn trả lời tiếng Việt, kể cả câu hỏi tiếng Anh \| DEC-013: chỉ tiếng Việt; eval chất lượng đo tiếng Việt \| Người dùng muốn tiếng Anh: CR \| PO | 16 |
| ASM-264 | Gửi lịch sử hội thoại dạng dữ liệu `<history>` trong lượt user (không replay lượt assistant cũ) giữ đủ chất lượng hội thoại nhiều lượt \| Tránh ràng buộc thinking theo lượt, coi lịch sử là dữ liệu không tin cậy \| Eval nhi | 16 |
| ASM-265 | Luật C2 (đoạn thảo luận không có con số trừ sơ đồ chiến thuật) không làm từ chối nhầm vượt 0,05 \| Quy tắc kiểm được bằng máy \| Vượt: thu hẹp mẫu bắt trong C2 \| Tech Lead | 16 |
| ASM-266 | Một khối `kid_mode` chung cho mọi nhóm dưới 18 tuổi đủ an toàn và đạt bộ eval chế độ trẻ em \| Ít nhánh, không gửi nhóm tuổi tới vendor (M5) \| Eval không đạt với nhóm nhỏ tuổi: tách khối theo nhóm qua PR có Tech Lead duyệ | 16 |
| ASM-270 | Push chỉ có chữ chung theo loại (loc-key trong app), không nickname, không trích đoạn \| Cách hiểu chặt DEC-023, DEC-047 \| Trải nghiệm kém hơn; nâng cấp qua CR-270 | 17 |
| ASM-271 | Tùy chọn chỉ điều khiển push; trung tâm luôn nhận \| Ít nhánh; trung tâm là kênh kéo \| Thêm công tắc trung tâm qua CR | 17 |
| ASM-272 | Nhắc dự đoán là một công tắc chung cho mọi trận đang mở mà người dùng chưa dự đoán \| "Theo dõi trận" là V1 \| Opt-in theo trận chờ V1 | 17 |
| ASM-273 | Không có badge số trên icon app \| Payload tối thiểu \| Thêm qua CR-271 | 17 |
| ASM-274 | `security.*` push chỉ tới token còn active; mọi phiên bị thu hồi thì chỉ vào trung tâm \| Không gửi tới thiết bị có thể đã bị chiếm \| Người dùng biết ở lần đăng nhập sau | 17 |
| ASM-275 | Trạng thái mời bật push lưu cục bộ theo installation \| Ít trạng thái server \| Cài lại app có thể hỏi thêm tối đa 3 lần | 17 |
| ASM-276 | Foreground không hiện banner; đăng xuất xóa khay thông báo \| Tránh trùng UI và lộ thông báo tài khoản trước \| — | 17 |
| ASM-277 | Tách `social.comment` và `social.reply`, ưu tiên mention > reply > comment \| Mẫu và nhóm gom khác nhau \| — | 17 |
| ASM-278 | Push token ở `push_tokens` (NOTI), tách khỏi thiết bị và phiên của 10_AUTH \| Mỗi bảng một chủ (00 §0.7) \| 10_AUTH bỏ cột push khỏi bảng thiết bị | 17 |
| ASM-280 | SLA S0 là 60 phút đúng theo DEC-021, thay 30 phút của P-B \| Quyết định thắng phụ lục \| Đổi `modr.sla.s0_first_action_minutes` \| Safety Lead | 18 |
| ASM-281 | Rule ER-1 được bật ở MVP với giá trị P-B, coi như "rule an toàn khẩn cấp đã duyệt" của v2.0 §6.3 (APR-001 duyệt giá trị khởi tạo của registry) \| Phương án an toàn hơn cho `csam`, `violence` \| Bỏ rule, chỉ còn người xử lý | 18 |
| ASM-282 | `suspected_age_misrepresentation` xếp S1 (P-J để S2 cho `underage_user`) \| Theo 22.9 HM-MINR-601; trẻ khai tuổi lớn hơn thì không được ma trận 22.5 bảo vệ và có thể tiếp xúc người lạ qua DM \| Không hạ được: 22.9 quy định | 18 |
| ASM-283 | "Vi phạm pháp luật" cho LV-1 = strike có `legal_violation = true` theo danh sách reason code hoặc Compliance Officer đánh dấu \| Luật không định nghĩa cách đếm trong app \| Đổi danh sách `modr.legal_violation.reason_codes` | 18 |
| ASM-284 | Bằng chứng CSAM giữ 730 ngày hoặc tới khi Compliance Officer giải phóng legal hold \| P-B để "luật sư quyết định"; 730 khớp kho pháp lý \| Đổi `modr.csam.evidence_retention_days` \| Luật sư (X-08) | 18 |
| ASM-285 | Hàng đợi bỏ tiêu chí "lượt xem 1 giờ qua" của P-J \| MVP không đo lượt xem nội dung \| Thêm khi có số đo \| Safety Lead | 18 |
| ASM-286 | Báo cáo tin Match Room đang live có SLA riêng 10 phút \| Nội dung phòng trôi nhanh, có người trực \| Đổi `modr.sla.room_live_first_action_minutes` \| Safety Lead | 18 |
| ASM-287 | `hide_content` không tạo notice; tác giả chỉ thấy banner "Đang được xem xét" \| Không báo trước cho người vi phạm S0; giảm thông báo tạm \| Thêm notice cho `hide_content` \| Safety Lead | 18 |
| ASM-288 | Tài khoản bị `suspended` có thời hạn vẫn hiện hồ sơ và bài cũ; chỉ `ban` ẩn nội dung \| Không bêu tên công khai; khớp 12_COMM R16 \| Ẩn hồ sơ khi suspend \| PO | 18 |
| ASM-290 | Không có IdP doanh nghiệp ở MVP; nhân sự dùng tài khoản nội bộ + khóa FIDO2 (thay ASM-019) \| Đội nhỏ, ít phụ thuộc \| Thêm SSO OIDC (CR-290) \| Tech Lead | 19 |
| ASM-291 | Mọi nhân sự (kể cả trực đêm) truy cập qua VPN doanh nghiệp; allowlist là IP ra của VPN \| Giảm bề mặt tấn công \| Cần ZTNA hoặc thêm dải IP \| Tech Lead | 19 |
| ASM-292 | Đối chiếu khôi phục tài khoản bằng `installation_id`, nickname, thời điểm tạo, nội dung gần nhất là đủ, không dùng giấy tờ \| DEC-018 và Luật 91 Đ29 k1 không dùng ảnh giấy tờ \| Tỷ lệ khôi phục thấp hoặc khôi phục nhầm; si | 19 |
| ASM-293 | Mỗi nhân sự được cấp ít nhất 1 khóa FIDO2 phần cứng; khuyến khích 2 \| Chi phí thấp, chống phishing \| Nhiều yêu cầu reset khóa \| PO | 19 |
| ASM-294 | Xác nhận kết quả lần đầu do một `match_operator` (trận có nguồn API) hoặc hai người (trận nhập tay). Sửa kết quả sau xác nhận cần người thứ hai có `match.override.approve` (`match_operator` khác hoặc `super_admin`) \| An  | 19 |
| ASM-295 | Admin không cần WebSocket; poll 2 giây đủ cho console phòng ≤ 3.000 người xem (DEC-010) \| Giảm độ phức tạp xác thực WS \| Thêm kênh WS audience `admin` \| Tech Lead | 19 |
| ASM-296 | Có ít nhất 2 nhân sự giữ vai trò `match_operator`, trong đó ít nhất 1 người trực trong khung mỗi trận MU (từ khi trận kết thúc tới 60 phút sau) \| Mọi kết quả cần người xác nhận (DEC-025); kết quả nhập tay cần người thứ h | 19 |
| ASM-297 | Đối chiếu đổi phụ huynh bằng OTP của phụ huynh cũ hoặc ghi chú đối chiếu, không dùng giấy tờ, là đủ \| HM-MINR-104 không thu ảnh giấy tờ; X-14 đang chờ luật sư \| Đổi nhầm phụ huynh; siết R6 theo ý kiến luật sư \| Complianc | 19 |
| ASM-300 | [XNBN, X-01]: "lượt truy cập" trong app được đếm bằng số phiên mở app. Luật sư xác nhận cách đếm. | 20 |
| ASM-301 | [XNBN]: thống kê gộp từ log vận hành (HM-PRIV-516) không cần đồng ý `analytics`. | 20 |
| ASM-380 | Mức tối thiểu S1 cho vụ việc có người dưới 18 tuổi không áp cho hàng `premod`; bài của nhóm `13_15` chờ duyệt theo SLA S2 và `modr.premod.max_pending_hours = 24` \| Bài kiểm duyệt trước không phải vụ việc; nếu áp S1 thì n | 18 |
| ASM-381 | Strike tính theo mức của vi phạm, không theo mức tối thiểu S1 của case \| Mức tối thiểu là để ưu tiên xử lý, không để phạt nặng hơn người dưới 18 tuổi \| Đổi cách tính điểm \| Safety Lead | 18 |
| ASM-382 | Rule CG-1 chạy theo một báo cáo, chỉ cắt liên lạc với người dưới 18 tuổi, chưa khóa tài khoản; moderator khóa trong SLA S0 \| Cân bằng giữa "khóa ngay" (22.9) và rủi ro báo cáo sai \| Cho CG-1 tự `suspend` \| Safety Lead, P | 18 |
| ASM-383 | Tin DM và nhóm có thành viên dưới 18 tuổi bị từ chối khi khớp mục `hold` hoặc `adults_only` (dòng 1a) \| Ma trận 22.5 cho người 16–17 tuổi nhắn với người lớn đã theo dõi lẫn nhau; DM không có kiểm duyệt trước \| Chỉ áp `re | 18 |
| ASM-384 | SMS phụ huynh gửi khi moderator xác nhận trẻ là nạn nhân, không gửi lúc mới có báo cáo \| Tránh báo động sai; phụ huynh có thể chính là người cần biết sau xác nhận \| Gửi lúc tạo case \| Safety Lead, luật sư (X-14) | 18 |

### 41.4.2. Change Request (chưa duyệt, không thuộc phạm vi)

| ID | Nội dung | Ở |
| --- | --- | --- |
| CR-001 | …024 | 00 |
| CR-002 | /CR-012), ghim hội thoại, link mời nhóm (CR-014), mute người dùng toàn app (CR-010/CR-013), link preview (CR-008), mention trong chat | 13 |
| CR-003 | repost/quote trong app và chia sẻ bài vào tin nhắn | P-E |
| CR-004 | gợi ý người nên theo dõi | P-E |
| CR-005 | tour hướng dẫn lần đầu | P-E |
| CR-006 | lưu bài và danh sách người đã thích | P-E |
| CR-007 | "chủ đề" cho Community (cần mô hình dữ liệu mới | P-E |
| CR-008 | mention trong chat | 13 |
| CR-009 | tải ảnh về máy từ COMM-05 | P-E |
| CR-010 | /CR-013), link preview (CR-008), mention trong chat | 13 |
| CR-011 | chưa duyệt | 16 |
| CR-012 | ghim hội thoại, link mời nhóm (CR-014), mute người dùng toàn app (CR-010/CR-013), link preview (CR-008), mention trong chat | 13 |
| CR-013 | link preview (CR-008), mention trong chat | 13 |
| CR-014 | mute người dùng toàn app (CR-010/CR-013), link preview (CR-008), mention trong chat | 13 |
| CR-015 | CR-016 | 18 |
| CR-016 | nhãn "Tin đồn/chưa xác minh" cho bài chuyển nhượng | P-J |
| CR-017 | chủ bài giới hạn ai được bình luận (hữu ích cho minor | P-C |
| CR-018 | tách Date mode sang ứng dụng riêng 18+ (DEC-004 | P-K |
| CR-019 | quảng cáo qua mạng quảng cáo bên thứ ba (DEC-057 | P-K |
| CR-020 | giải thưởng hiện vật | 15 |
| CR-021 | câu phụ "đội đi tiếp"; CR-022 rút dự đoán; CR-023 dự đoán trận không có MU; CR-020 giải thưởng hiện vật \| CR chưa duyệt, không dựng | 15 |
| CR-022 | chưa duyệt). Rate limit `pred.edit.rate_limit_per_minute = 10` mỗi người dùng | 15 |
| CR-023 | dự đoán trận không có MU | 15 |
| CR-024 | thưởng điểm tốc độ trong quiz | P-H |
| CR-220 | link preview (DEC-050), lưu bài, repost hoặc chia sẻ vào tin nhắn, reaction khác Like, chủ đề, tải ảnh về máy, tìm nhóm hoặc phòng, xếp hạng tìm kiếm theo độ | 12 |
| CR-240 | tab thống kê trận và thống kê cầu thủ | 14 |
| CR-241 | nguồn trả phí) được duyệt | 14 |
| CR-260 | Tạo lại câu trả lời (HM-AI-201) — cần CR có APR. | 16 |
| CR-261 | Mô hình phục hồi dấu tự host cho câu không dấu — chỉ khi `ai.eval.unaccented_recall_ratio_min` không đạt. | 16 |
| CR-262 | Mở rộng nguồn KB (báo chí có license, bách khoa giấy phép mở) — sau khi luật sư xác nhận (DEC-028). | 16 |
| CR-270 | ** push có xem trước nội dung, tải từ server trong nước qua Notification Service Extension (iOS) hoặc data message (Android), nội dung không đi qua FCM | 17 |
| CR-271 | ** badge số chưa đọc trên icon app | 17 |
| CR-290 | SSO OIDC cho nhân sự | 19 |
| CR-291 | quản lý lịch trực trong portal (MVP: lịch trực theo runbook, phân công theo phòng ở ADM-17 | 19 |

## 41.5. Mục v2.0 bị thay thế (tổng hợp từ các chương)

| Mục v2.0 | Chi tiết | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- | --- |
| §18.1 (v2.0) |  | "Stack đề xuất" | Đã chốt (DEC-029) | 03 |
| §5.2 (v2.0) | AUTH-02 | "email hoặc số điện thoại", "mật khẩu nếu dùng password" | Chỉ số di động + OTP | 10 |
| §5.3 (v2.0) |  | "Password hash Argon2id/bcrypt", "reset password" | Không áp dụng | 10 |
| §17 (v2.0) | `user_profiles.privacy_json` | Thay bằng `field_visibility` có schema | — | 11 |
| v3.0 chương 14 | 14.1, 14.3.2–14.3.7, 14.4.3, 14.9, 14.12 | Sportmonks (chính), API-Football gói Pro (shadow, failover), Football-Data.org (đối soát bậc ba); gate shadow 5 trận; chốt tự động khi hai nguồn khớp; diễn biến, VAR, đội hình ở MVP | Theo APR-002 (bản này): football-data.org Free (chính), API-Football Free (phụ), nhập tay; mọi kết quả cuối do Match Data Operator xác nhận; `match.settle.auto_enabled = false` cố định; không diễn biến, không đội hình ở MVP | 14 |
| 16 v3.0 | 16.3.7, 16.3.15, 16.9, AC-AI-27 | `ai.llm.allowed_models`, quy trình đổi model, bảng chi phí `claude-sonnet-5-5` và `claude-haiku-5-5` | Model cố định `claude-opus-5-5` (APR-002, DEC-037); bỏ `ai.llm.allowed_models` | 16 |
| 16 v3.0 | 16.1, 16.3.6, ASM-030 | X-07 là hợp đồng Sportmonks | X-07 là điều khoản gói miễn phí của football-data.org và API-Football (APR-002, DEC-003); không còn Sportmonks | 16 |
| 16 v3.0 | 16.1, I.5 | DEC-018 "18+" | Mọi lứa tuổi; quy tắc người dưới 18 tuổi ở 22_MINR, phần AI ở 16.3.16 | 16 |
| §6.3 (v2.0) | Moderation | 8 lý do báo cáo; "rule an toàn khẩn cấp đã được phê duyệt" chưa định nghĩa | 16 nhóm (18.3.1); rule CSAM-1, CG-1, ER-1, KW-1, KW-2, LV-1 (18.3.6) | 18 |
| §16.2 (v2.0) | Report queue | "filter severity/type/age" | "age" là tuổi case (thời gian chờ), không phải tuổi người dùng; lọc theo người dưới 18 tuổi dùng bộ lọc riêng `minor_involved` | 18 |
| §16.1, §16.2 (v2.0) | Vai trò, màn admin | Support, Finance Operator, Community Manager; "Payment operations"; dashboard "payment exceptions" | Vai trò 19.3.2; màn 19.5; không thanh toán ở MVP | 19 |
| §20 (v2.0) |  | "cần luật sư rà soát trước phát hành" | Các mục cụ thể nằm ở danh sách [XNBN] 2.6 | 20 |
| §21 (v2.0) | Monetization funnel | — | [V1] | 21 |
| §22 (v2.0) |  | — | Chương này thay thế | 30 |
| §23, §24, §28, §29 (v2.0) | Roadmap, 15 prompt, checklist, thứ tự triển khai | Thay bằng 31.5–31.7 | — | 31 |
