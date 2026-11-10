# 30. Kiểm thử, chất lượng và phát hành (QA)

Chi tiết đầy đủ (danh mục TC theo module, kịch bản mock, mẫu evidence) ở P-M. Chương này thắng khi lệch.

## 30.1. Nguyên tắc

1. Một yêu cầu chỉ "Done" khi mọi AC của nó có ít nhất một TC tự động pass trên nhánh chính, kèm bằng chứng. TC thủ công phải ghi lý do không tự động hóa được. AI agent không tự khai "Done"; trạng thái lấy từ báo cáo truy vết (30.8).
2. Kiểm ở tầng API và domain trước, vì server là nguồn sự thật về quyền, deadline, điểm, quota, tuổi. E2E UI chỉ phủ hành trình quan trọng (30.7).
3. Mỗi suite gắn tag phase (`mvp`) và flag. Không viết test cho tính năng V1/V2.
4. Chấm điểm dự đoán được test với bảng điểm thật 5/3/2/0 (DEC-002) và với bảng điểm giả `TEST_ONLY` để kiểm tính tổng quát của engine luật.

## 30.2. Môi trường và dữ liệu test

| Môi trường | Dùng cho | Dữ liệu | Phụ thuộc ngoài |
| --- | --- | --- | --- |
| local | Unit, integration, debug | Factory và seed tối thiểu | Toàn bộ test double |
| CI | Gate PR, nightly | Factory; DB, Redis, storage riêng mỗi job | Chỉ dùng double; chặn egress |
| staging | E2E, hiệu năng, DAST, UAT, eval AI | Chỉ dữ liệu tổng hợp | Mock hoặc sandbox provider; API miễn phí thật (football-data.org, API-Football) trong giới hạn gọi; không có dữ liệu cá nhân |
| production | Smoke sau deploy, giám sát tổng hợp | Tài khoản `is_synthetic` | Dịch vụ thật; cấm mọi test hook |

Ngoài production chỉ có dữ liệu tổng hợp; không bao giờ copy dữ liệu production xuống. Tên người, đội, cầu thủ và hình trong seed và ảnh chụp test đều hư cấu ("Đội A", "Cầu thủ 07"). Riêng shadow ingestion ở staging dùng dữ liệu provider thật để đối chiếu, không hiển thị cho người dùng.

## 30.3. Test double và điều khiển thời gian

| Double | Thay cho | Hành vi bắt buộc |
| --- | --- | --- |
| SMS sink | Aggregator SMS | Lưu OTP, đọc qua API hỗ trợ test; mô phỏng lỗi, trễ, DLR thất bại, aggregator chính sập |
| Football provider mock | Adapter football-data.org và API-Football (14_MATCH) | Đúng contract adapter; chạy kịch bản theo Clock; bơm 5xx, timeout, 429, sai schema; hai nguồn trả tỷ số lệch nhau |
| LLM mock | Anthropic qua LLMGateway | Response ghi sẵn (gồm `tool_use`, structured output, `stop_reason = refusal`, `max_tokens`); lỗi, timeout, stream đứt. Eval với model thật chạy riêng ở staging |
| Push sink | FCM/APNs | Lưu payload; kiểm dedupe key, deep link, payload không chứa nội dung |
| Media scanner double | ClamAV, NSFW, HMA | File EICAR; ảnh có điểm NSFW cấu hình được; hash nằm trong danh sách test (không dùng ảnh CSAM thật dưới bất kỳ hình thức nào) |
| Object storage | S3 | MinIO |

**Test hook** (API hỗ trợ test, OTP cố định, chỉnh đồng hồ, provider mock):
- chỉ khởi tạo ở local, CI, staging;
- build production từ chối khởi động nếu thấy cờ test hook;
- riêng tài khoản review store (DEC-046) là tính năng production có kiểm soát, không phải test hook.

**Thời gian:** mọi logic thời gian (deadline, OTP, cooldown, slow mode, ân hạn xóa, hạn DSR, cửa sổ chấm lại) đọc qua `Clock`. Lint cấm đọc giờ hệ thống trong tầng domain.

**WebSocket harness:** ngắt mạng giữa lúc gửi và lúc ack, gửi trùng, reconnect, đo độ trễ.

**Kịch bản mock trận bắt buộc:**
- trận bình thường;
- hoãn;
- đổi giờ sau khi đã có dự đoán;
- đá sớm hơn lịch;
- bỏ dở rồi đá tiếp; bỏ dở rồi đá lại;
- xử thắng; hủy;
- hiệp phụ và luân lưu;
- sửa kết quả trong 72 giờ; sửa sau 72 giờ;
- hai provider lệch tỷ số;
- nguồn miễn phí trả 429 vì hết hạn mức gọi;
- trận không nguồn nào có, admin nhập tay;
- admin xác nhận kết quả, sửa kết quả cần người thứ hai duyệt;
- provider lỗi kéo dài, failover sang dự phòng;
- đổi ID fixture;
- payload sai schema.

## 30.4. Tầng kiểm thử và công cụ

| Tầng | Công cụ | Chạy |
| --- | --- | --- |
| Unit backend; web; mobile | pytest; Vitest + Testing Library; flutter_test + golden | Mỗi PR |
| Integration | pytest + Testcontainers (PostgreSQL có pgvector, Redis, MinIO) | Mỗi PR |
| Contract | Spectral; Schemathesis (fuzz mọi endpoint); JSON Schema cho sự kiện WebSocket | Mỗi PR |
| E2E | Web: Playwright. Mobile: Flutter `integration_test` và Maestro | Smoke mỗi PR; full nightly; device farm trước release |
| Trợ năng | axe-core; Flutter accessibility guideline; TalkBack và VoiceOver thủ công | Nightly và trước release |
| Bảo mật | Semgrep, Bandit, pip-audit, npm audit, gitleaks, Trivy, OWASP ZAP | PR; DAST nightly; pentest bên thứ ba trước 1.0 |
| Hiệu năng | k6 (HTTP và WebSocket), profile ở 03 §3.12 | Smoke nightly; full trước beta và trước 1.0 |
| Eval AI | Bộ eval ở 16_AI | Smoke 50 câu ở PR chạm AI; full hằng đêm và trước release |
| Backup/restore | Restore PITR ra môi trường tạm, chạy smoke | Hằng tháng và trước 1.0 |

## 30.5. Ma trận thiết bị (DEC-042)

| Nền tảng | Phạm vi |
| --- | --- |
| iOS | iOS 16, 17, 18, 26 và bản mới nhất tại thời điểm release; iPhone SE (375 pt), một iPhone kích thước thường, một Pro Max |
| Android | 8.0 (API 26) tới bản mới nhất; một máy cấu hình thấp tham chiếu (RAM 3 GB, chiều rộng 360 dp) để đo hiệu năng; một máy Samsung và một máy Xiaomi hoặc OPPO phổ biến tại Việt Nam |
| Admin web | 2 bản mới nhất của Chrome và Edge trên desktop, chiều rộng tối thiểu 1.280 px |
| Trang công khai | Chrome, Safari, Firefox trên mobile và desktop, chiều rộng tối thiểu 360 px |

Sau 4 tuần beta, rà lại ma trận theo phân bố thiết bị thật.

## 30.6. Quality gate (CI)

| Gate | Ngưỡng | Chặn merge |
| --- | --- | --- |
| Lint, format, type check | 0 lỗi | Có |
| Unit, integration, contract | 100% pass | Có |
| Coverage dòng mới hoặc sửa | ≥ 80% | Có |
| Coverage module trọng yếu (chấm điểm, phân quyền, idempotency, ledger, deadline, quy tắc chặn, xóa dữ liệu, quota AI) | ≥ 90% dòng; mọi hàng của bảng quyết định có TC | Có |
| Coverage tổng backend / web / mobile | ≥ 80% / 70% / 70% | Cảnh báo 4 tuần đầu, sau đó chặn |
| SAST, phụ thuộc | 0 lỗ hổng critical/high chưa được chấp thuận | Có |
| Secret scan | 0 phát hiện | Có |
| Eval AI smoke | Không dưới ngưỡng DEC-038, không giảm quá 2 điểm phần trăm | Có (PR chạm AI) |
| Thời gian pipeline | PR p90 ≤ 15 phút; nightly ≤ 90 phút | Theo dõi |

Test flaky được quarantine tối đa 24 giờ (có owner), lâu nhất 7 ngày. Test thuộc hành trình quan trọng và ma trận an toàn không được quarantine.

## 30.7. Hành trình quan trọng và ma trận an toàn

**16 hành trình e2e của MVP:**
1. Đăng ký bằng số điện thoại tới Home (kể cả bị chặn vì dưới 18).
2. Đăng nhập hai thiết bị, xoay refresh token, đăng xuất tất cả.
3. Đăng bài có ảnh, retry cùng key.
4. Báo cáo → xử lý → thông báo → kháng nghị.
5. Chặn và hiệu lực trên mọi bề mặt.
6. Chat 1:1 mất mạng rồi replay.
7. Nhóm chat: mời, xóa thành viên.
8. Match Center qua các kịch bản provider.
9. Dự đoán từ lúc gửi tới khi lên leaderboard, gồm trận hoãn.
10. Match Room: mở, slow mode, moderator mute, chuyển chỉ đọc.
11. AI: đồng ý, hỏi có nguồn, hết quota, câu bị từ chối.
12. Xóa tài khoản: ân hạn, hủy, hoàn tất.
13. Xuất dữ liệu.
14. Thông báo và deep link.
15. Từng role admin, gồm duyệt hai người.
16. Suspend giữa phiên; offline.
17. Phụ huynh đăng ký cho trẻ 12 tuổi (AUTH-15, AUTH-16); trẻ đăng nhập bằng số phụ huynh và chọn hồ sơ (AUTH-17); Khu vực phụ huynh (MINR-01).
18. Người 15 tuổi dùng app tới hết 60 phút: nhắc ở phút 30, khóa ở phút 60, mở lại lúc 00:00 (MINR-02, MINR-03).

**6 ma trận an toàn:**
1. Lan truyền chặn qua REST, WebSocket, thông báo, tìm kiếm, leaderboard, Match Room.
2. IDOR theo từng loại tài nguyên (bài, bình luận, hội thoại, tin nhắn, dự đoán, hội thoại AI, export, báo cáo).
3. Race tại deadline dự đoán: gửi lúc deadline − 1 giây, đúng deadline, + 1 giây; giờ máy client lệch ± 1 giờ.
4. Idempotency khi retry.
5. Reconnect và replay.
6. Quyền riêng tư: mức hiển thị hồ sơ, analytics khi chưa đồng ý, dữ liệu không ra khỏi Việt Nam trừ luồng đã đăng ký.
7. Nhóm tuổi (22.5): ba nhóm dưới 18 tuổi × mọi bề mặt × REST và WebSocket; người lớn không liên lạc riêng được với trẻ chưa theo dõi lẫn nhau; tuổi của người khác không bao giờ lộ qua thông điệp lỗi.

**Ví dụ AC viết lại:**
- **AC-PRED-01.** Given fixture có deadline D và user đã đăng nhập, When user gửi `PUT` dự đoán tại D hoặc sau D, Then server trả `409 PRED_LOCKED` và version không đổi, kể cả khi client vẫn mở màn hình cũ.
- **AC-CHAT-02.** Given tin đã gửi với `client_message_id` X, When client gửi lại X qua WebSocket hoặc REST, Then DB chỉ có một bản ghi và cả hai lần nhận cùng `message_id`.

## 30.8. Bằng chứng, truy vết, Definition of Ready, Definition of Done

**Bằng chứng hợp lệ:**
- JUnit có ID của TC, AC, HM; commit SHA; build ID; môi trường;
- log request/response đã che PII;
- ảnh chụp và video khi fail;
- báo cáo k6, SARIF, axe, eval AI.

**Truy vết:** mỗi build sinh báo cáo HM → AC → TC → kết quả → link bằng chứng, kèm danh sách khoảng trống. Lệnh `just trace` tạo báo cáo này.

**Definition of Ready** (AI chỉ bắt đầu code một slice khi đủ 10 điều kiện):
1. Có HM-ID và AC Given/When/Then cho mọi hành vi trong slice (trong chương module).
2. Mọi DEC liên quan đã chốt (02). Giá trị nằm trong registry.
3. Màn hình có đủ trạng thái (01 §1.6.4), chuỗi tiếng Việt và deep link.
4. Endpoint có trong OpenAPI; sự kiện WebSocket có JSON Schema.
5. Thay đổi DB có migration, index, lịch lưu giữ, phân loại PII.
6. Có dòng trong ma trận quyền (19_ADM với admin; chương module với người dùng) và phần threat model.
7. Sự kiện analytics có trong từ điển (21_ANL).
8. Factory và test double cần thiết đã có; danh sách TC đã viết.
9. Endpoint mới đã gán lớp NFR (03 §3.12).
10. Slice deploy độc lập được, sau flag nếu cần.

**Definition of Done:**
- mọi AC có TC tự động pass trên main, kèm bằng chứng;
- có telemetry và runbook;
- có flag và kế hoạch rollback;
- CODEOWNER là người đã approve (DEC-030);
- chương spec liên quan không bị sửa trong PR.

## 30.9. Mức độ lỗi

| Mức | Định nghĩa | Ví dụ | Giảm thiểu / sửa xong |
| --- | --- | --- | --- |
| S1 | Rò rỉ dữ liệu, leo quyền; mất hoặc hỏng dữ liệu; vi phạm luật bất biến; sai điểm; không đăng nhập được hàng loạt; dữ liệu cá nhân ra khỏi Việt Nam ngoài luồng đã đăng ký | Đọc được tin nhắn riêng của người khác; chặn không chặn tin nhắn; chấm điểm hai lần | ≤ 4 giờ / ≤ 24 giờ |
| S2 | Chức năng cốt lõi hỏng, không có cách vòng | Không đăng được bài; dự đoán hợp lệ bị từ chối; mất tin sau reconnect | ≤ 1 / ≤ 3 ngày làm việc |
| S3 | Sai một phần, có cách vòng; thiếu trạng thái UI | Thiếu empty state; sai định dạng ngày | — / ≤ 30 ngày |
| S4 | Thẩm mỹ, chính tả | Lệch layout nhỏ | Backlog |

## 30.10. Tiêu chí phát hành (DEC-041)

| Tiêu chí | Closed beta | Bản 1.0 |
| --- | --- | --- |
| Bug mở | S1 = 0; S2 = 0 trong hành trình quan trọng; S2 khác ≤ 5 và có cách vòng | S1 = 0; S2 = 0; S3 ≤ 20 và PO chấp thuận |
| Hành trình quan trọng | 100% pass, 3 nightly liên tiếp | 100% pass, cả trên thiết bị thật |
| Ma trận an toàn | 100% pass | 100% pass; pentest không còn critical/high mở |
| Truy vết | 100% yêu cầu MVP có TC; ≥ 95% có bằng chứng pass | 100% có bằng chứng pass |
| Ổn định app | Crash-free sessions ≥ 99,0% trong 7 ngày dogfood | ≥ 99,5% trong 14 ngày cuối beta |
| Hiệu năng | P-BASE và P-MATCH đạt ở mức tải beta | Toàn bộ profile ở 03 §3.12 đạt |
| AI | Eval đạt ngưỡng DEC-038 | Như beta, cộng chất lượng tiếng Việt ≥ 4,0 trên mẫu người chấm mới |
| Tín hiệu sản phẩm (mục tiêu ban đầu, đo lại sau beta) | Dashboard 21_ANL chạy đủ | Retention D30 của nhóm beta ≥ 15%; ≥ 30% người dùng hoạt động trong tuần có trận MU gửi ít nhất 1 dự đoán; tỷ lệ câu AI `answered` ≥ 85% |
| Pháp lý và vận hành | Đủ điều kiện ở 01 §1.8 cho beta | Đủ điều kiện ở 01 §1.8 cho 1.0 |

## 30.11. Ghi đè phụ lục

| Phụ lục | Mục | Bị thay thế | Quy định v3.0 |
| --- | --- | --- | --- |
| P-M | M.1 | "production giữ scoring tắt tới khi DEC-002 chốt" | Bảng điểm 5/3/2/0 đã chốt; bật theo điều kiện shadow ở 3.7 |
| P-M | M.3 | Email sink; quiet hours trong push sink | Không có email; quiet hours là V1 |
| P-M | M.4 | Ma trận thiết bị "CẦN PHÊ DUYỆT" | 30.5 |
| P-M | M.7 | Ngưỡng tín hiệu sản phẩm để trống | 30.10 |
| P-M | M.9 | Hành trình viết sẵn cho quiz, Red Devils Match; ma trận cách ly age cohort | Quiz, Red Devils Match là V1/V2; ma trận age cohort thay bằng ma trận nhóm tuổi 22.5 (APR-002). Thêm hành trình Match Room và xuất dữ liệu |
| §22 (v2.0) | | — | Chương này thay thế |
