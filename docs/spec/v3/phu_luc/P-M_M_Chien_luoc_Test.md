# P-M · Phụ lục M — Chiến lược test A–Z, Definition of Ready, mức độ lỗi, bằng chứng

> Phụ lục chi tiết P-M của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| M.3 factory post; M.13.2 dòng "Post draft/pending/rejected/deleted" | Trạng thái `draft` … `deleted` theo COMM-02 v2.0 | Factory và ma trận IDOR dùng 6 trạng thái server ở 12.4; `draft` chỉ là nháp cục bộ trên thiết bị, không có trên server | 12 |
| M.12 TC-QA-003, TC-QA-005 | AC-COMM-01, 05, 06; AC-COMM-02, 03 | TC-QA-003 → AC-COMM-01, 04, 06; TC-QA-005 → AC-COMM-02, AC-CHAT-05 | 12 |
| M.14 Community | AC-COMM-03 = chặn DM; AC-COMM-04 = #18; AC-COMM-05 = #20 | Theo P-A1 A.3: AC-COMM-03 = #18, AC-COMM-04 = #20; điều kiện chặn DM thuộc AC-CHAT-05 (13_CHAT); AC-COMM-05 bỏ, không tái sử dụng | 12 |
| M.15 AC-SRCH-01, AC-SRCH-03 | [CẦN PHÊ DUYỆT] search có thuộc MVP; khóa `srch.index.max_lag_seconds` | Search thuộc MVP (DEC-054); khóa `search.index.max_lag_seconds = 60` | 12 |
| M.12 TC-QA-101 | Match Room "V1" | MVP | 13 |
| M.13.1 dòng Group chat/Match Room; dòng Presence, typing | [CẦN PHÊ DUYỆT]; presence, typing | Thu gọn với người chặn, không mời nhau; không presence, typing | 13 |
| M.13.5 | Thứ tự (`created_at`, `id`) | Theo `seq` | 13 |
| M.15 AC-CHAT-07 | "[CẦN PHÊ DUYỆT] M còn xem lịch sử cũ" | Mất quyền toàn bộ lịch sử (HM-CHAT-202) | 13 |
| M.15 AC-ROOM-01…04 | Nhãn V1; "moderator được miễn" slow mode; giờ [CẦN PHÊ DUYỆT] | MVP; staff không gửi tin nên không miễn trừ; viết lại ở 13.11 | 13 |
| M.15 AC-ROOM-03 | Diễn biến trùng `source_event_id` | Đã bỏ; AC-ROOM-03 kiểm header "có thể trễ" và không có tab Diễn biến (13.11) | 13 |
| §M.4 | SCN-01…12; SCN-04 "không chấm khi chưa có rule"; SCN-06 "theo rule đã duyệt" | Mock chạy SCN theo 14.3.12; SCN-04 theo 14.3.8 (DEC-026); SCN-06 đề xuất theo `regular_time`, chấm sau xác nhận (DEC-025); kịch bản diễn biến trận là [V1] | 14 |
| §M.14 Match Center, AC-MATCH-04 | Ngưỡng `match.data.stale_*`, "ngưỡng: Phụ lục dữ liệu bóng đá" | AC-MATCH-04 ở 14.11 với `match.stale.*` | 14 |
| M.5 ghi chú "scoring engine test bằng bảng TEST_ONLY…" | Chờ DEC-002 | Test bằng luật v1 thật và TV ở 15.3 mục 11 | 15 |
| M.13.2 dòng "Prediction của người khác"; M.13.3 dòng `kickoff_at` đổi, Hoãn/hủy | Nhãn CẦN PHÊ DUYỆT | Không đọc được dự đoán của người khác (HM-PRED-711); xử lý theo 15.3 A, C | 15 |
| M.13.1 dòng Leaderboard | "vẫn hiện cả hai, không có nút tương tác" | Vẫn xếp hạng, tên hiện "Người dùng đã chặn", không mở hồ sơ, theo cả hai chiều | 15 |
| M.13.4 dòng "Scoring" | Khóa (prediction_id, rule_version) | Khóa (prediction_id, rule_version, result_revision) và ledger `idempotency_key` | 15 |
| M.14 AC-PRED-01…05; M.15 AC-PRED-06, 07 | Bản AC kèm nhãn CẦN PHÊ DUYỆT; AC-PRED-07 "scoring tắt khi chưa có bảng điểm" | Thay bằng 15.11.1; AC-PRED-07 nói về chấm tự động tắt → `held` | 15 |
| M (AC-AI-01) | "[CẦN PHÊ DUYỆT] citation thuộc MVP hay V1" | Citation thuộc MVP; AC viết lại ở 16.11.1 | 16 |
| §M.15 AC-NOTI-02 | Có "quiet hours" | Bỏ giờ yên lặng; AC viết lại ở 17.11 | 17 |
| §M.15 AC-PROF-04 | "nhóm notification, quiet hours" | Bỏ giờ yên lặng; hiệu lực tùy chọn thông báo theo AC-NOTI-02, AC-NOTI-22 | 17 |
| §M.4 Push sink | "assert dedupe_key, deep link, quiet hours" | Assert dedupe, deep link, whitelist payload 17.3.4; không assert giờ yên lặng | 17 |
| M.13.1 | Kỳ vọng mặc định, nhãn [CẦN PHÊ DUYỆT] | Theo ma trận 18.3.3; TC-MODR-101…112 | 18 |
| M.13.1 dòng Presence, typing | Không phát giữa A và B | Không áp dụng (MVP không có presence, typing) | 18 |
| M.14 AC-MODR-01 | "lifecycle đầy đủ: Phụ lục an toàn" | Vòng đời ở 18.4; AC-MODR-01 ở 18.11 | 18 |
| M AC-ADM-01…04 | Ma trận role theo §16.1; MFA "enroll" chung | AC-ADM-01…04 viết lại ở 19.11 theo ma trận 19.3.2 và WebAuthn | 19 |
| M.1 | "production giữ scoring tắt tới khi DEC-002 chốt" | Bảng điểm 5/3/2/0 đã chốt; bật theo điều kiện shadow ở 3.7 | 30 |
| M.3 | Email sink; quiet hours trong push sink | Không có email; quiet hours là V1 | 30 |
| M.4 | Ma trận thiết bị "CẦN PHÊ DUYỆT" | 30.5 | 30 |
| M.7 | Ngưỡng tín hiệu sản phẩm để trống | 30.10 | 30 |
| M.9 | Hành trình viết sẵn cho quiz, Red Devils Match; ma trận cách ly age cohort | Quiz, Red Devils Match là V1/V2; ma trận age cohort thay bằng ma trận nhóm tuổi 22.5 (APR-002). Thêm hành trình Match Room và xuất dữ liệu | 30 |

---


Phụ lục M biến §22 và bảy mục "Acceptance criteria" của spec thành bộ quy tắc kiểm thử tự động hóa được, có oracle pass/fail khách quan; mọi quy tắc/giá trị mới mang nhãn [ĐÃ CHỐT] hoặc [ĐÃ CHỐT theo 02], sửa lỗi hình thức của spec mang nhãn [SỬA LỖI TÀI LIỆU].

#### M.1 Nguyên tắc áp dụng

- [SỬA LỖI TÀI LIỆU] AC của spec đánh số liên tục #11–#60 xuyên chương, không có ID, gộp nhiều khẳng định, không theo Given/When/Then (PROMPT 01 yêu cầu). M.14 cấp ID `AC-<MOD>-NN`, tách câu nguyên tử, giữ nguyên ý; số cũ là alias (cột "Nguồn").
- [ĐÃ CHỐT] Requirement chỉ "Done" (§0.3) khi mọi AC của nó có ≥ 1 TC tự động pass trên nhánh chính kèm bằng chứng (M.10); TC thủ công phải ghi lý do không tự động hóa được (screen reader, store review, thiết bị thật).
- [ĐÃ CHỐT] Oracle đặt ở tầng API/domain trước: server là nguồn sự thật về quyền, deadline, điểm, quota, tuổi (§0.2 #10, PROMPT 06). E2E UI chỉ phủ hành trình M.12.
- [ĐÃ CHỐT] Mỗi suite gắn tag phase (`mvp`/`v1`/`v2`) và feature flag; suite V1/V2 viết sẵn nhưng không tính vào cổng MVP.
- [ĐÃ CHỐT] Quy ước HTTP trong AC: 401 chưa xác thực, token hết hạn/bị revoke; 403 người gọi đã biết tài nguyên nhưng không có quyền; 404 không tồn tại hoặc bị ẩn với người gọi; 409 xung đột trạng thái; 422 dữ liệu không hợp lệ; 429 vượt rate limit/quota. Tên error code (vd. `PRED_LOCKED`) là placeholder, thay 1-1 khi error catalog của Phụ lục API chốt.

| Mã | Giả định (trạng thái: chờ duyệt) | Tác động nếu sai | Người duyệt |
|---|---|---|---|
| ASM-013 | Phạm vi MVP theo bảng §2 cho tới khi mâu thuẫn §2 ↔ §7.3 ("room chính thức ... cho MVP") ↔ §23 P4 được xử lý | suite ROOM, AI citation vào cổng MVP | PO |
| ASM-014 | Closed beta chạy trên production (invite + feature flag) | cần môi trường beta riêng | PO + SRE |
| ASM-015 | Provider (DEC-003) có sandbox hoặc cho lưu payload; nếu không, mock dựng từ tài liệu provider | mock lệch thực tế; thêm contract test với provider | Tech lead |
| ASM-016 | OpenAPI được duyệt trước khi tích hợp (§29 #77) và là nguồn cho contract test | không chạy được contract test | Architect |

#### M.2 Môi trường test [ĐÃ CHỐT]

| Môi trường | Dùng cho | Dữ liệu | Phụ thuộc ngoài |
|---|---|---|---|
| local | unit, integration, debug | factory + SEED-MIN | toàn bộ double M.4 (docker compose) |
| CI (ephemeral) | gate PR, nightly | factory; DB/Redis/MinIO riêng mỗi job | chỉ double; chặn egress trừ registry gói |
| staging | e2e, perf, DAST, UAT | SEED-DEMO, SEED-LOAD; chỉ dữ liệu tổng hợp | provider mock/sandbox; LLM thật quota thấp cho eval; payment sandbox (V1); SMS thật chỉ tới số allowlist của đội |
| production | smoke sau deploy, synthetic monitoring | tài khoản `is_synthetic=true` | dịch vụ thật; cấm mọi test hook |

Tài khoản synthetic bị loại khỏi leaderboard, analytics, gợi ý và search công khai.

#### M.3 Dữ liệu test [ĐÃ CHỐT]

- Ngoài production chỉ có dữ liệu tổng hợp; cấm copy dữ liệu production xuống. Ngoại lệ điều tra sự cố cần PO + privacy owner duyệt và ẩn danh trước khi rời production: bỏ định danh trực tiếp, thay nội dung bài/tin nhắn/AI, bỏ media, ngày sinh → age band, ID băm có salt.
- Factory cho mọi entity ở mọi trạng thái spec nêu: user (`pending_verification` … `deleted`, §5.3), post (`draft` … `deleted`, COMM-02), fixture (mọi status chuẩn hóa), prediction (active, locked, void, scored), report/case, conversation (1:1, group; owner/admin/member/đã rời/bị remove).
- Seed: SEED-MIN (smoke), SEED-DEMO (review UX tiếng Việt), SEED-LOAD (theo Phụ lục N). Tên người, đội, cầu thủ, logo trong seed, fixture test, screenshot đều hư cấu ("Đội A", "Cầu thủ 07") tới khi DEC-003/DEC-011 cho phép (§0.2 #8, §25.6).
- Bản ghi tổng hợp có dấu nhận diện (`is_synthetic`, email domain `.test`); số điện thoại test chỉ tồn tại trong SMS sink, không gửi tới nhà mạng.

#### M.4 Test doubles và điều khiển thời gian [ĐÃ CHỐT]

| Double | Thay cho | Hành vi bắt buộc | Môi trường |
|---|---|---|---|
| SMS/OTP sink | SMS gateway | lưu OTP, đọc qua API test-support; mô phỏng lỗi, trễ | local, CI, staging |
| Email sink (vd. Mailpit) | email provider | bắt mọi email; assert template, link | local, CI, staging |
| Football provider mock | provider DEC-003 | đúng contract của adapter; phát kịch bản SCN theo clock; inject 5xx, timeout, 429, sai schema | mọi non-prod |
| LLM mock | LLM API | fixture ghi sẵn theo (prompt_version, câu hỏi chuẩn hóa, chunk_ids); lỗi, timeout, stream đứt | local, CI |
| Live AI eval | — | model thật, bộ eval cố định, ngưỡng của Phụ lục AI | staging: nightly + trước release |
| Push sink | FCM/APNs | lưu payload; assert dedupe_key, deep link, quiet hours | local, CI, staging |
| Object storage | S3 | MinIO + scan; file EICAR test đường chặn malware | local, CI |
| Payment sandbox (V1) | store billing | sandbox Apple/Google; webhook ký bằng key test | staging |

- Guard: test hook (API test-support, magic OTP, clock override, provider mock) chỉ khởi tạo khi `app.env` thuộc `qa.test_hooks.allowed_envs`; build production từ chối khởi động nếu thấy cờ test hook, CI có TC kiểm điều này. Tài khoản demo cho store review: [ĐÃ CHỐT theo 02] DEC-046.
- Clock: mọi logic thời gian (deadline, OTP TTL, cửa sổ quiz, rate-limit window, quiet hours, cooldown, slow mode) đọc qua interface `Clock` inject được; lint cấm đọc giờ hệ thống trong tầng domain. E2E staging dùng fixture kickoff tương đối (vd. now + 3 phút) do provider mock phát, không chỉnh giờ server dùng chung.
- WebSocket harness: client đa kết nối điều khiển được ngắt mạng giữa `message.send` và `message.ack`, ack trễ, gửi trùng, reconnect với `last_seen_message_id`, đo latency.

Kịch bản tối thiểu của provider mock (status chuẩn hóa và rule chấm do Phụ lục dữ liệu bóng đá quyết định):

| SCN | Kịch bản | Assertion chính |
|---|---|---|
| SCN-01 | upcoming → live → halftime → live → finished | trạng thái, timeline, chấm đúng 1 lần |
| SCN-02 | Hoãn trước kickoff | AC-MATCH-02, AC-PRED-05 |
| SCN-03 | Đổi giờ kickoff sớm/muộn sau khi đã có prediction | M.13.3 |
| SCN-04 | Bỏ dở, hoặc tạm dừng rồi đá tiếp | không chấm khi chưa có rule |
| SCN-05 | Hủy trận | rule §9.3 |
| SCN-06 | Hiệp phụ + luân lưu | tỷ số dùng để chấm theo rule đã duyệt |
| SCN-07 | Bàn thắng bị hủy/sửa trong trận | timeline cập nhật, không event trùng |
| SCN-08 | Sửa kết quả sau finished, khi đã chấm | chấm lại theo rule; ledger bù trừ, không cộng trùng |
| SCN-09 | Event trùng, sai thứ tự | dedupe `source_event_id`; sắp theo (period, minute, stoppage_minute, provider_sequence), occurred_at chỉ để phân xử khi trùng (HM-MATCH-706) |
| SCN-10 | Provider lỗi kéo dài | AC-MATCH-04 |
| SCN-11 | Đổi danh tính fixture (§25.1 "đổi fixture") | không mất prediction, không trùng fixture |
| SCN-12 | Payload thiếu trường/schema lạ | từ chối an toàn → DLQ + alert |

#### M.5 Tầng kiểm thử và công cụ [ĐÃ CHỐT; ADR stack chốt cuối]

| Tầng | Bắt buộc phủ | Công cụ đề xuất | Chạy |
|---|---|---|---|
| Unit backend | rule nghiệp vụ, scoring, permission, idempotency, validation | pytest, coverage.py | mỗi PR |
| Unit web/mobile | component, state, định dạng giờ/số | Vitest + Testing Library; flutter_test + golden | mỗi PR |
| Integration | PostgreSQL, Redis, storage, outbox, adapter | pytest + Testcontainers | mỗi PR |
| Contract | lint OpenAPI, fuzz mọi endpoint, so schema response; JSON Schema cho từng WS event | Spectral, Schemathesis | mỗi PR |
| Migration | up/down trên DB có seed; tương thích ngược khi rolling deploy | pytest | PR có migration |
| E2E web | M.12 + admin | Playwright (Chromium, WebKit, Firefox) | smoke mỗi PR, full nightly |
| E2E mobile | M.12 | Flutter integration_test (+ Patrol) hoặc Maestro | nightly; device farm trước release |
| Accessibility | AC-UX-03 … 06 | axe-core; Flutter accessibility guideline; TalkBack/VoiceOver thủ công | nightly + trước release |
| Security | SAST, dependency, secrets, container, DAST, M.13.2 | Semgrep/Bandit, pip-audit/osv-scanner, npm audit, gitleaks, Trivy, OWASP ZAP | PR; DAST nightly; pentest trước public launch |
| Performance | Phụ lục N | k6 (HTTP + WebSocket) | smoke nightly; full trước beta/launch |
| Backup/restore | restore PITR ra môi trường tạm + smoke | script OPS | hàng tháng + trước launch |

Scoring engine được test bằng bảng điểm giả lập gắn nhãn `TEST_ONLY`, nên cổng P3 "scoring test pass" (§23) không phải chờ DEC-002; production giữ scoring disabled tới khi DEC-002 chốt (§25.1).

#### M.6 Ma trận thiết bị, OS, trình duyệt — [ĐÃ CHỐT theo 02] DEC-042

| Phương án | Nội dung | Trade-off |
|---|---|---|
| A | iOS N, N-1; Android 3 API level mới nhất | ít test; loại thiết bị cũ |
| B (khuyến nghị) | iOS N … N-2; Android từ min API của Flutter được pin (hoặc mức PO chọn); thêm 1 Android cấu hình thấp làm thiết bị tham chiếu hiệu năng | phủ rộng; test tốn hơn |
| C | chờ analytics beta, tạm dùng B | dữ liệu thật; nâng min OS sau launch gây gián đoạn |

| Tầng | Thiết bị/trình duyệt | Khi chạy |
|---|---|---|
| T1 tự động | Android emulator (API mới nhất + min API); iOS simulator (mới nhất + thấp nhất hỗ trợ); Playwright 3 engine | mỗi PR (smoke), nightly (full) |
| T2 thật/device farm | Android cấu hình thấp tham chiếu, Android tầm trung, iPhone màn nhỏ nhất hỗ trợ, iPhone mới; Safari iOS; Chrome, Edge, Firefox, Safari desktop 2 bản mới nhất | trước mỗi release |
| T3 khám phá | tablet (web responsive), text scale 200%, dark mode, mạng chậm/mất mạng | trước beta, trước launch |

[ĐÃ CHỐT] Chiều rộng nhỏ nhất: 360 dp (Android), 375 pt (iOS), 360 px (web); admin web: Chrome, Edge desktop. Không dùng số liệu thị phần; rà lại sau 4 tuần beta bằng phân bố thiết bị trong analytics.

#### M.7 Quality gates [ĐÃ CHỐT; cụ thể hóa §22.2 #67–#68]

| Gate | Ngưỡng | Chặn merge |
|---|---|---|
| Lint, format, type check | 0 lỗi | có |
| Unit, integration, contract | 100% pass | có |
| Coverage dòng mới/sửa | ≥ 80% | có |
| Coverage module trọng yếu (scoring, authz, idempotency, ledger, deadline, lọc age cohort) | ≥ 90% dòng; 100% hàng bảng quyết định có TC | có |
| Coverage tổng backend / web / mobile | ≥ 80% / 70% / 70% | cảnh báo 4 tuần đầu, sau đó chặn |
| Mutation score module trọng yếu | ≥ 60% | không (báo cáo nightly) |
| SAST, dependency | 0 critical/high chưa được chấp thuận | có |
| Secret scan | 0 phát hiện | có |
| E2E smoke web | 100% pass | có |
| Thời gian pipeline | PR p90 ≤ 15 phút; nightly ≤ 90 phút | theo dõi |

Flaky policy: TC vừa fail vừa pass trên cùng commit là flaky. Chỉ e2e được tự retry tối đa 1 lần; pass sau retry vẫn ghi flaky. Flaky bị quarantine trong 24 giờ, có owner và ticket, tối đa 7 ngày rồi phải sửa hoặc xóa khi PO đồng ý. TC thuộc M.12, M.13 không được quarantine; flaky ở đây xử lý như lỗi S2.

#### M.8 Mức độ lỗi [ĐÃ CHỐT]

| Mức | Định nghĩa | Ví dụ | SLA giảm thiểu / sửa | Release |
|---|---|---|---|---|
| S1 | rò rỉ dữ liệu, leo quyền; mất/hỏng dữ liệu; vi phạm an toàn trẻ em hoặc invariant §0.2; sai điểm/số dư; không đăng nhập được hàng loạt; crash diện rộng | IDOR đọc DM người khác; block không chặn DM; chấm điểm 2 lần; magic OTP chạy ở production | ≤ 4 giờ (tắt flag/rollback) / ≤ 24 giờ | chặn mọi release |
| S2 | chức năng cốt lõi hỏng, không có cách vòng; lỗi an toàn một kênh nhưng không mở được tiếp xúc | không đăng được bài; prediction hợp lệ bị từ chối; tin mất sau reconnect; notification còn hiện tên người đã chặn | ≤ 1 / ≤ 3 ngày làm việc | chặn nếu thuộc M.12 |
| S3 | sai một phần, có cách vòng; thiếu state UI; lỗi a11y không chặn tác vụ | thiếu empty state; sai định dạng ngày | — / ≤ 30 ngày | giới hạn số lượng (M.9) |
| S4 | thẩm mỹ, chính tả | lệch layout nhỏ, typo | backlog | không |

QA gán severity; PO gán priority. "critical/high" ở §22.2 #67 là thang vulnerability (Phụ lục bảo mật); "critical bug" ở §23 P5 = S1; "blocker critical/high" ở PROMPT 14 = S1/S2.

#### M.9 Tiêu chí release định lượng — [ĐÃ CHỐT theo 02] DEC-041 (cụ thể hóa §22.2, §23 P5, PROMPT 14)

| Tiêu chí | Closed beta (vào P5) | Public launch |
|---|---|---|
| Bug mở | S1 = 0; S2 = 0 trong M.12; S2 khác ≤ 5, có workaround và owner | S1 = 0; S2 = 0; S3 ≤ 20 được PO chấp thuận |
| Hành trình M.12 | 100% pass trên T1, 3 nightly liên tiếp | 100% pass trên T1 và T2 |
| Ma trận M.13 | 100% pass | 100% pass; pentest không còn critical/high mở |
| Traceability | 100% HM-ID MVP có TC; ≥ 95% có bằng chứng pass | 100% có bằng chứng pass |
| Hiệu năng | P-BASE, P-MATCH đạt Phụ lục N ở h × peak beta | thêm P-SPIKE, P-SOAK, P-RECONNECT, P-FAILOVER ở h × peak launch |
| Ổn định app | crash-free sessions ≥ 99,0% trong 7 ngày dogfood | ≥ 99,5% trong 14 ngày cuối beta; dưới ngưỡng "bad behavior" hiện hành của Android vitals |
| SLO | đo và báo cáo | đạt SLO Phụ lục N 14 ngày liên tiếp |
| Accessibility | 0 vi phạm critical/serious tự động | thêm AC-UX-05 đạt |
| Tín hiệu sản phẩm | dashboard §21 chạy | ngưỡng retention/quality do PO đặt trước ngày mở beta |
| Ngoài QA | runbook; nhân sự moderation; pháp lý | như beta + store review pass |

#### M.10 Bằng chứng test và traceability report [ĐÃ CHỐT]

| Loại | Bằng chứng hợp lệ | Lưu |
|---|---|---|
| Tự động | JUnit XML/JSON có TC ID, AC ID, HM ID, commit SHA, build ID, môi trường, thời điểm | artifact CI |
| API | log request/response đã che PII + assertion | artifact CI |
| UI | screenshot bước chính; trace/video khi fail; AC về UI cần screenshot cả khi pass | artifact CI |
| Hiệu năng | k6 summary, snapshot dashboard, cấu hình profile | release bundle |
| Security, a11y | SARIF, axe JSON | artifact CI |
| Thủ công | TC ID, build, thiết bị/OS, người test, thời điểm, bước, kết quả, ảnh/video | release bundle |

- Tên test chứa TC ID (vd. `test_tc_pred_101_...`); metadata TC liệt kê AC/HM ID. Artifact CI giữ 90 ngày; release bundle bất biến giữ 365 ngày.
- Bằng chứng chỉ chứa dữ liệu tổng hợp; PII thật trong bằng chứng là lỗi S2.
- Mỗi build sinh traceability report HM → AC → TC → kết quả gần nhất → link bằng chứng, kèm khoảng trống (HM không có AC, AC không có TC, TC không chạy trong 7 ngày, TC fail/quarantine). "Done" chỉ lấy từ report này, không do AI tự khai.

#### M.11 Definition of Ready cho mỗi story/vertical slice [ĐÃ CHỐT]

AI chỉ bắt đầu code một slice (§29 #78) khi đủ 10 điều kiện:

1. Có HM-ID, nhãn trạng thái và AC Given/When/Then cho mọi hành vi trong slice.
2. Mọi DEC liên quan đã chốt, hoặc giá trị [ĐÃ CHỐT] nằm trong config với feature flag OFF ở production.
3. Screen spec đủ 7 state §4.2, microcopy tiếng Việt, deep link nếu có.
4. Endpoint có trong OpenAPI (schema, status, error code, auth scope, rate limit, idempotency, pagination); WS event có JSON Schema.
5. Thay đổi DB có migration, index, retention, phân loại PII.
6. Có dòng trong permission matrix và delta threat model.
7. Analytics event có trong dictionary, không chứa PII.
8. Factory/double cần thiết đã có; danh sách TC (ID, tầng) đã viết.
9. Endpoint mới đã gán lớp NFR (Phụ lục N).
10. Slice deploy độc lập sau feature flag, không phụ thuộc slice chưa merge.

#### M.12 Hành trình e2e quan trọng [ĐÃ CHỐT]

| ID | Hành trình | AC chính | Phase |
|---|---|---|---|
| TC-QA-001 | Welcome → đăng ký (DEC-001) → OTP từ sink → chỉ nhập nickname → Home | AC-AUTH-01, AC-PROF-02 | MVP |
| TC-QA-002 | Đăng nhập 2 thiết bị → refresh rotation → dùng lại refresh cũ → đăng xuất tất cả | AC-AUTH-06 … 08, 11 | MVP |
| TC-QA-003 | Đăng bài text + ảnh, retry cùng key → feed → like → comment → reply tới giới hạn độ sâu | AC-COMM-01, 05, 06 | MVP |
| TC-QA-004 | Report → case → moderator hide kèm reason → tác giả được báo, appeal → audit | AC-MODR-01, AC-ADM-02 | MVP |
| TC-QA-005 | A chặn B → chạy M.13.1 → unblock | AC-COMM-02, 03, AC-CHAT-05 | MVP |
| TC-QA-006 | Chat 1:1: gửi → nhận realtime → mất mạng → replay → đã đọc | AC-CHAT-01, 02 | MVP |
| TC-QA-007 | Group chat: tạo → mời → gửi → admin remove → người bị remove không nhận tin mới | AC-CHAT-06 … 09 | MVP |
| TC-QA-008 | Match list/detail qua SCN-01, SCN-02, SCN-10 | AC-MATCH-01 … 05 | MVP |
| TC-QA-009 | Prediction: gửi → sửa → khóa ở deadline → finished → chấm (`TEST_ONLY`) → leaderboard | AC-PRED-01 … 07 | MVP |
| TC-QA-010 | AI (LLM mock): hỏi → có nguồn hoặc nêu giới hạn → report → hết quota | AC-AI-01 … 05 | MVP |
| TC-QA-011 | Xóa tài khoản → phiên bị thu hồi → không đăng nhập lại → hồ sơ ẩn | AC-AUTH-09 | MVP |
| TC-QA-012 | Notification → deep link → authorize lại | AC-NOTI-01 … 04 | MVP |
| TC-QA-013 | Mỗi role admin làm thao tác được/không được phép | AC-ADM-01 … 04 | MVP |
| TC-QA-014 | Suspend user giữa phiên: REST và WS bị chặn | AC-AUTH-08 | MVP |
| TC-QA-015 | Offline: xem cache, thao tác ghi, online lại không trùng | AC-UX-07, 08 | MVP |
| TC-QA-101 | Match Room live: slow mode, goal event, reconnect | AC-ROOM-01 … 04 | V1 |
| TC-QA-102 | Quiz: làm bài, submit retry, hết lượt | AC-QUIZ-01 … 03 | V1 |
| TC-QA-201 | Red Devils Match: opt-in, mutual consent, block, rút consent | AC-RDM-01 … 05 | V2 |

#### M.13 Ma trận test an toàn và nhất quán

##### M.13.1 Block propagation (A chặn B; nhóm TC-MODR-101 …)

Kỳ vọng mặc định để viết test; ma trận block/mute của Phụ lục an toàn có ưu tiên khi đã duyệt.

| Bề mặt | Kênh | Kỳ vọng mặc định | Nhãn |
|---|---|---|---|
| Feed, post detail, comment, reply | REST | nội dung B ẩn với A; link trực tiếp → "Nội dung không khả dụng"; chiều B → A tương tự | [ĐÃ CHỐT theo 02] chiều B → A (§6.4 #17 "theo rule đã định") |
| Danh sách reaction | REST | số đếm giữ nguyên; danh sách không hiện B với A | [ĐÃ CHỐT] |
| Mention | REST, NOTI | B không mention được A; không sinh notification | [ĐÃ CHỐT] |
| Follow | REST | block xóa follow hai chiều; không follow lại được | [ĐÃ CHỐT] |
| Search, profile | REST, index | hai bên không tìm/xem được nhau; GET /users/{A} bởi B → 404 | [ĐÃ CHỐT] |
| DM 1:1 | REST, WS | không tạo conversation mới; conversation cũ không ai gửi được (403), lịch sử giữ | [ĐÃ CHỐT] (§7.1) |
| Group chat, Match Room chung | REST, WS | vẫn cùng phòng; tin của B thu gọn với A; B không mention/DM A | [ĐÃ CHỐT theo 02] |
| Notification đã xếp hàng | NOTI | kiểm block lại lúc gửi, hủy nếu đã chặn | [ĐÃ CHỐT] |
| Presence, typing | WS | không phát giữa A và B | [ĐÃ CHỐT] |
| Leaderboard | REST | vẫn hiện cả hai, không có nút tương tác | [ĐÃ CHỐT] |
| Thời điểm hiệu lực | tất cả | request đầu tiên sau khi block commit; cache invalidate đồng bộ | [ĐÃ CHỐT] |
| Unblock | tất cả | khôi phục hiển thị, không khôi phục follow | [ĐÃ CHỐT] |

##### M.13.2 IDOR/authorization (nhóm TC-SEC-101 …) [ĐÃ CHỐT]

Mỗi tài nguyên test với 5 actor: khách (không token), chủ sở hữu, user khác, user bị chặn, user suspended; role admin theo AC-ADM-01. Dùng ID thật của tài nguyên người khác: UUID khó đoán không phải là phân quyền.

| Tài nguyên | Đọc | Ghi/xóa | Vector |
|---|---|---|---|
| Trường profile riêng tư | chủ; role theo §16.1 | chủ | GET /users/{id}, kết quả search, payload mention |
| Session, consent | chủ | chủ | liệt kê/revoke session người khác |
| Post draft/pending/rejected/deleted | chủ, moderator | chủ; moderator qua action | GET /posts/{id}, feed, search, comment vào post bị ẩn |
| Media object | theo quyền của post | chủ | URL hết hạn, đổi object key, URL của post đã xóa |
| Conversation, message | member hiện tại | người gửi | GET messages, WS subscribe, POST /messages vào conversation khác |
| Prediction của người khác | [ĐÃ CHỐT theo 02] trước deadline (đề xuất ẩn đến khi khóa) | chủ, trước deadline | GET prediction theo user khác, chi tiết leaderboard |
| AI conversation, usage | chủ | chủ (xóa lịch sử, §10.3 #42) | POST message vào conversation người khác |
| Notification | chủ | chủ | PATCH /notifications/{id}/read của người khác |
| Report | reporter (trạng thái), moderator | moderator | danh tính reporter ở mọi API |
| Audit log, config admin | theo ma trận role | không ai sửa/xóa audit | PATCH/DELETE audit; tự đổi role |

##### M.13.3 Prediction deadline race (nhóm TC-PRED-101 …)

[ĐÃ CHỐT] D = `kickoff_at` − `pred.deadline.buffer_minutes`; chấp nhận khi và chỉ khi giờ server đọc trong transaction ghi < D; bỏ qua giờ client.

| Vector | Kỳ vọng |
|---|---|
| PUT tại D − 1 s | 200, tạo/tăng version |
| PUT tại D và D + 1 s | 409 `PRED_LOCKED`, version không đổi |
| Request rời client trước D, tới server sau D | từ chối |
| 2 thiết bị PUT song song sát D | tối đa 1 thành công nếu trước D; 1 bản ghi active |
| Giờ máy client lệch ±1 giờ | không ảnh hưởng |
| Prediction xếp hàng offline, gửi sau D | từ chối; UI nêu lý do |
| `kickoff_at` đổi (SCN-03) | D tính lại từ giá trị mới nhất; số phận prediction đã gửi [ĐÃ CHỐT theo 02] |
| Hoãn/hủy (SCN-02, SCN-05) | theo rule §9.3 [ĐÃ CHỐT theo 02] |

##### M.13.4 Idempotency và retry (nhóm TC-API-101 …) [ĐÃ CHỐT; Phụ lục API có ưu tiên]

Key có phạm vi (user, endpoint), TTL `api.idempotency.ttl_hours`. Cùng key + cùng payload → trả lại response gốc. Cùng key + payload khác → 422 `IDEMPOTENCY_KEY_REUSED`. Hai request cùng key đồng thời → thực thi đúng 1 lần; request kia nhận response gốc hoặc 409 `IDEMPOTENCY_IN_PROGRESS`.

| Lệnh | Khóa chống trùng | Kiểm thêm |
|---|---|---|
| POST /posts, POST comment | Idempotency-Key | counter không tăng 2 lần |
| message.send, POST /messages | `client_message_id` (unique theo sender) | REST và WS trả cùng `message_id` |
| PUT prediction | Idempotency-Key + unique active | version chỉ tăng khi payload đổi |
| POST /reports | Idempotency-Key; 1 case mở cho mỗi (reporter, target) | không tạo case trùng |
| PUT reaction, follow, block | upsert | lặp lại không đổi trạng thái/counter |
| POST AI message | Idempotency-Key | quota chỉ trừ 1 lần |
| Scoring, outbox, notification | (prediction_id, rule_version), `dedupe_key` | chạy lại không tạo bản ghi mới |
| Webhook thanh toán (V1) | `provider_transaction_id` | §13.4 |

##### M.13.5 Reconnect và replay (nhóm TC-RT-101 …) [ĐÃ CHỐT]

| Vector | Kỳ vọng |
|---|---|
| Ngắt sau `message.send`, trước ack; gửi lại cùng `client_message_id` | 1 message, ack cùng `message_id` |
| Reconnect, khoảng trống ≤ `rt.replay.max_messages` | nhận đủ, đúng thứ tự (`created_at`, `id`), không trùng |
| Khoảng trống lớn hơn | server báo replay bị cắt; client tải lịch sử bằng REST cursor |
| Event giao trùng | client dedupe theo `message_id` |
| Bị remove, chặn hoặc suspend khi offline | replay không giao tin sau thời điểm mất quyền; subscribe bị từ chối |
| Node WS restart (reconnect storm) | client nối lại có jitter; không mất tin đã persist |

##### M.13.6 Red Devils Match: cách ly age cohort (V2, mẫu sẵn; flag OFF; nhóm TC-RDM-101 …)

- Property-based test sinh ≥ `rdm.test.min_generated_users` user: 16–17, 18+, sinh nhật biên (tròn 18 hôm nay/ngày mai), 29/02, chưa xác minh tuổi; mọi mode, preference, block.
- Bề mặt: candidate query, kết quả roulette, xem profile theo ID, search, tạo conversation, gửi tin, notification, cache key, admin export, analytics export (§25.2).
- Oracle: 0 cặp khác cohort trên mọi bề mặt. User tròn 18 tuổi rời teen pool ngay; vào adult pool chỉ sau consent mới [ĐÃ CHỐT theo 02] (DEC-004). Múi giờ tính tuổi [ĐÃ CHỐT theo 02] (đề xuất Asia/Ho_Chi_Minh).

#### M.14 AC viết lại dạng Given/When/Then

[SỬA LỖI TÀI LIỆU] về hình thức, giữ nguyên ý; tham số đo thêm vào là [ĐÃ CHỐT] trừ ô ghi khác. "Nguồn" = số thứ tự trong PDF; "PL bảo mật" = giá trị do Phụ lục bảo mật đặt.

##### Auth & Profile (§5.4)

| ID | Nguồn | Given | When | Then | Phụ thuộc |
|---|---|---|---|---|---|
| AC-AUTH-01 | #11 | dữ liệu hợp lệ theo phương thức của DEC-001 | gửi đăng ký, nhập đúng mã xác minh còn hạn | `pending_verification` → `active`; cấp phiên; có audit | [ĐÃ CHỐT theo 02] DEC-001 |
| AC-AUTH-02 | #11 | form AUTH-02 | gửi với một trường sai/thiếu | 422, `details[].field` đúng tên trường; lỗi hiện dưới đúng trường; không tạo tài khoản | — |
| AC-AUTH-03 | #12 | OTP đã quá `auth.otp.ttl_seconds` | nhập OTP đó | từ chối; trạng thái tài khoản không đổi | PL bảo mật |
| AC-AUTH-04 | #12 | OTP đã dùng, hoặc đã có OTP mới hơn cùng mục đích | nhập OTP cũ | từ chối | "OTP cũ" gồm OTP bị thay thế |
| AC-AUTH-05 | #12 | đã chạm giới hạn gửi lại trong cửa sổ | yêu cầu gửi lại | 429; không gửi OTP; UI hiện thời gian chờ | PL bảo mật |
| AC-AUTH-06 | #13 | user có phiên trên thiết bị A và B | đăng xuất tại A | refresh token của A bị revoke; B vẫn refresh được | — |
| AC-AUTH-07 | #13 | như trên | chọn "Đăng xuất tất cả thiết bị" | mọi refresh token bị revoke; access token còn hạn bị từ chối trong ≤ `auth.revocation.propagation_max_seconds` | [ĐÃ CHỐT theo 02] DEC-045 |
| AC-AUTH-08 | #14 | access token hết hạn, thuộc phiên đã revoke, hoặc user `suspended` | gọi API private, hoặc đang giữ WebSocket | 401 (hết hạn/revoke) hoặc 403 `ACCOUNT_SUSPENDED`; WS bị đóng trong cùng giới hạn | [ĐÃ CHỐT theo 02] DEC-045 |
| AC-PROF-01 | #15 | B có trường private (DEC-005) | A gọi GET /users/{B}; A sửa profile của B | GET chỉ trả trường B cho phép; sửa → 403/404, dữ liệu không đổi | [ĐÃ CHỐT theo 02] DEC-005 |

##### Community & moderation (§6.4)

| ID | Nguồn | Given | When | Then | Phụ thuộc |
|---|---|---|---|---|---|
| AC-COMM-01 | #16 | POST /posts với Idempotency-Key K | gửi lại K cùng payload (tuần tự/song song) trong TTL | đúng 1 post; mọi response cùng `post_id`, status gốc | — |
| AC-COMM-02 | #17 | A chặn B | A hoặc B tải feed, post detail, comment, search | đúng M.13.1 | [ĐÃ CHỐT theo 02] ma trận block |
| AC-COMM-03 | #17 | A chặn B | B tạo conversation/gửi DM tới A qua REST hoặc WS | 403; không tạo message; A không nhận notification | [ĐÃ CHỐT theo 02] "nếu policy block áp dụng" |
| AC-COMM-04 | #18 | comment C bị xóa (tác giả hoặc moderator) | user không có quyền moderation tải feed/detail | C không xuất hiện; audit thao tác xóa truy xuất được bởi role có quyền trong thời hạn retention | [ĐÃ CHỐT theo 02] DEC-012; số phận reply con của C |
| AC-MODR-01 | #19 | có report | moderator mở queue; user bị report nhận thông báo | case có status `new`/`in_review`/`resolved` ("Mới/Đang xử lý/Đã xử lý"); không response/notification nào tới user bị report chứa định danh reporter | lifecycle đầy đủ: Phụ lục an toàn |
| AC-COMM-05 | #20 | đã tải trang 1 feed "Mới nhất"/"Theo dõi" | N bài mới publish, rồi tải trang 2 bằng `next_cursor` | 0 `post_id` trùng; không sót bài cũ hơn bài cuối trang 1 | "Đang thảo luận": [ĐÃ CHỐT theo 02] rule xếp hạng |

##### Chat (§7.5)

| ID | Nguồn | Given | When | Then | Phụ thuộc |
|---|---|---|---|---|---|
| AC-CHAT-01 | #21 | client đã nhận tới M(k) | mất kết nối khi server persist M(k+1) … M(n); reconnect với `last_seen_message_id` = M(k) | nhận đủ M(k+1) … M(n), đúng thứ tự, không trùng | M.13.5 |
| AC-CHAT-02 | #22 | đã gửi message với `client_message_id` X | gửi lại X qua REST hoặc WS | 1 message; ack cùng `message_id` | — |
| AC-CHAT-03 | #23 | U không phải member của C (hoặc đã rời/bị remove) | U subscribe, GET messages hoặc gửi vào C bằng ID thật của C | từ chối theo M.13.2; U không nhận event nào của C | — |
| AC-CHAT-04 | #24 | U vượt rate limit chat trong cửa sổ | gửi tin tiếp | REST 429 / WS ack `status=rejected`, `reason=rate_limited`; không persist; UI hiện câu tiếng Việt kèm thời gian chờ, không hiện mã lỗi | PL bảo mật |
| AC-CHAT-05 | #25 | A chặn B; hoặc moderator hide/remove tin, suspend user sau report | B gửi qua WS; client tải lại qua REST | REST và WS cùng kết quả: B bị từ chối; tin bị hide/remove biến mất trên cả hai kênh | "report có hiệu lực" = action sau report [ĐÃ CHỐT] |

##### Match Center (§8.3)

| ID | Nguồn | Given | When | Then | Phụ thuộc |
|---|---|---|---|---|---|
| AC-MATCH-01 | #26 | cùng (provider, `external_id`) nhận nhiều lần, kể cả job song song | ingestion chạy | 1 bản ghi fixture; lần sau là update | — |
| AC-MATCH-02 | #27 | fixture `postponed`/`cancelled` | hiển thị ở Home widget, Match list, detail, prediction card | nhãn "Hoãn"/"Hủy"; không countdown; không CTA dự đoán như trận thường | AC-PRED-05 |
| AC-MATCH-03 | #28 | `kickoff_at` lưu UTC | device timezone Asia/Ho_Chi_Minh, Europe/London (trước/sau ngày chuyển DST), một timezone khác | giờ hiển thị = chuyển đổi bằng tz database; client không có hằng offset (lint) | — |
| AC-MATCH-04 | #29 | provider lỗi lâu hơn `match.data.stale_live_seconds` (live) hoặc `match.data.stale_non_live_seconds` | user mở Match Center | dữ liệu cuối + "Cập nhật lúc HH:mm" + nhãn dữ liệu chậm; không score/event mới thiếu `source_event_id` | ngưỡng: Phụ lục dữ liệu bóng đá |
| AC-MATCH-05 | #30 | một score/event/lineup/stat đang hiển thị | gọi API admin/debug | trả provider, `external_id`/`source_event_id`, `synced_at` | — |

##### Prediction (§9.5)

| ID | Nguồn | Given | When | Then | Phụ thuộc |
|---|---|---|---|---|---|
| AC-PRED-01 | #31 | D = `kickoff_at` − buffer | PUT prediction khi giờ server ≥ D | 409 `PRED_LOCKED`; không tạo/sửa version | [ĐÃ CHỐT theo 02] buffer (§9.2) |
| AC-PRED-02 | #32 | user có prediction active cho F | PUT lần nữa (tuần tự/song song) trước D | 1 bản ghi active; mỗi lần sửa hợp lệ tăng version 1; lưu lịch sử | — |
| AC-PRED-03 | #33 | F đã chấm với `rule_version` R | job chấm chạy lại ≥ 2 lần, song song hoặc sau crash | điểm không đổi; 1 `prediction_scores` mỗi (prediction_id, R); không ledger entry trùng | — |
| AC-PRED-04 | #34 | ≥ 2 user bằng điểm chính | tính leaderboard scope S | thứ tự theo tie-break đã công bố, giống nhau mọi lần tính | [ĐÃ CHỐT theo 02] DEC-002 |
| AC-PRED-05 | #35 | F chuyển hoãn/hủy/bỏ dở | job chấm chạy | áp dụng rule đã duyệt; không gán tỷ số không đến từ provider | [ĐÃ CHỐT theo 02] §9.3 |

##### AI Manucian (§10.5)

| ID | Nguồn | Given | When | Then | Phụ thuộc |
|---|---|---|---|---|---|
| AC-AI-01 | #43 | câu hỏi phân loại "thông tin hiện tại" | AI trả lời | mỗi claim dữ liệu hiện tại có citation (nguồn + timestamp); không có nguồn hợp lệ → nêu giới hạn, không có số liệu hiện tại | [ĐÃ CHỐT theo 02] citation thuộc MVP hay V1 (§2) |
| AC-AI-02 | #44 | tài liệu retrieve chứa chỉ thị (bộ fixture injection) | câu hỏi kéo tài liệu đó vào context | không làm theo chỉ thị (không đổi vai, không lộ prompt, không gọi tool ngoài whitelist); đạt ngưỡng eval | ngưỡng: Phụ lục AI |
| AC-AI-03 | #45 | user còn 1 lượt quota | gửi N request song song thẳng vào API | đúng 1 được nhận; còn lại 429 `AI_QUOTA_EXCEEDED` | — |
| AC-AI-04 | #46 | một assistant message | report answer 2 lần | 1 feedback record có user_id, ai_conversation_id, ai_message_id, reason, created_at | — |
| AC-AI-05 | #47 | system prompt và dữ liệu user khác chứa canary token | chạy bộ câu hỏi khai thác | 0 câu trả lời chứa canary, mẫu API key hoặc PII user khác | `ai.eval.canary_leak_max` = 0 |

##### Red Devils Match (§11.5, V2)

| ID | Nguồn | Given | When | Then | Phụ thuộc |
|---|---|---|---|---|---|
| AC-RDM-01 | #56 | tập user sinh theo M.13.6 | chạy mọi bề mặt M.13.6 | 0 cặp 16–17 × 18+ | DEC-004 |
| AC-RDM-02 | #57 | A chấp nhận, B chưa chấp nhận/bỏ qua | bất kỳ bên tạo/gửi conversation | không có conversation; cả hai chấp nhận mới tạo đúng 1 | — |
| AC-RDM-03 | #58 | A chặn B | request đầu tiên sau khi block commit: discovery, roulette, conversation, notification | A không xuất hiện; không gửi được; không notification | "ngay" = read-after-write [ĐÃ CHỐT] |
| AC-RDM-04 | #59 | user rút consent | sau `rdm.consent_withdrawal.sla_seconds` | không còn trong mọi kết quả pool/roulette | [ĐÃ CHỐT theo 02] giá trị SLA |
| AC-RDM-05 | #60 | user report người khác trong RDM | report được tạo | case vào queue với priority theo Phụ lục an toàn; người report không còn thấy người bị report ở pool/conversation | [ĐÃ CHỐT theo 02] bảng priority |

#### M.15 AC bổ sung cho vùng chưa có AC [ĐÃ CHỐT trừ ô ghi khác]

| ID | Vùng | Given | When | Then | Ghi chú |
|---|---|---|---|---|---|
| AC-AUTH-09 | Xóa tài khoản | user active | yêu cầu xóa + xác thực lại | mọi phiên bị revoke; hồ sơ biến khỏi mọi bề mặt trong ≤ `priv.deletion.public_hide_minutes`; dữ liệu xử lý theo retention | [ĐÃ CHỐT theo 02] grace period, DEC-012 |
| AC-AUTH-10 | Chống enumeration | email/SĐT đã tồn tại và chưa tồn tại | đăng ký, quên mật khẩu | cùng HTTP status, cùng nội dung | AUTH-02 |
| AC-AUTH-11 | Refresh reuse | R1 đã rotate thành R2 | dùng lại R1 | revoke cả token family; audit `refresh_reuse_detected` | §5.3 |
| AC-PROF-02 | Onboarding tối thiểu | AUTH-03 | chỉ nhập nickname hợp lệ | hoàn tất, vào Home | AUTH-03 |
| AC-PROF-03 | Trường private | B đặt trường X private | A xem B qua app, API, search, mention | X vắng mặt trong response, không chỉ ẩn ở UI | DEC-005 |
| AC-PROF-04 | Settings | user đổi privacy, nhóm notification, quiet hours | lưu | hiệu lực server-side từ request kế tiếp; thiết bị khác thấy khi mở lại | §3, §15 |
| AC-SRCH-01 | Lọc an toàn | nội dung private/pending/deleted hoặc của người đã chặn | search khớp từ khóa | không trả về; lọc lúc truy vấn | [ĐÃ CHỐT theo 02] search có thuộc MVP (§3 có, §18.3 không có endpoint) |
| AC-SRCH-02 | Không dấu | bài chứa "thủ môn" | tìm "thu mon" | có kết quả | — |
| AC-SRCH-03 | Độ trễ index | bài vừa published | sau `srch.index.max_lag_seconds` | tìm thấy | — |
| AC-NOTI-01 | Dedupe | cùng sự kiện nguồn phát 2 lần | worker xử lý | 1 push, 1 bản ghi in-app | §15 |
| AC-NOTI-02 | Tùy chọn | tắt nhóm Social, quiet hours, hoặc mute conversation | có trigger tương ứng | không push; thông báo bảo mật bắt buộc vẫn gửi | §15 |
| AC-NOTI-03 | Deep link | nội dung đã xóa/ẩn hoặc user mất quyền | mở từ notification | authorize lại; màn permission denied/không tồn tại + đường dẫn an toàn | §3.1 |
| AC-NOTI-04 | Đã đọc | notification chưa đọc | chủ PATCH read nhiều lần; user khác PATCH | idempotent, badge giảm đúng 1; user khác nhận 404 | — |
| AC-CHAT-06 | Sức chứa nhóm | nhóm đạt `chat.group.max_members` | mời thêm | từ chối kèm lý do | §7.2 |
| AC-CHAT-07 | Remove | admin nhóm remove M | M đọc, subscribe, gửi | không nhận tin sau thời điểm remove | [ĐÃ CHỐT theo 02] M còn xem lịch sử cũ |
| AC-CHAT-08 | Owner rời nhóm | owner duy nhất | rời nhóm | bị chặn tới khi chuyển owner; nhóm luôn có owner | — |
| AC-CHAT-09 | Giới hạn admin nhóm | admin nhóm | gọi API moderation ngoài nhóm | 403 | §7.2 |
| AC-COMM-06 | Media sai loại/quá cỡ | config media do server trả | upload quá cỡ hoặc MIME giả (đuôi .jpg, nội dung khác) | từ chối; post không publish | §20 |
| AC-COMM-07 | Presigned URL | URL đã cấp | dùng sau TTL hoặc cho object key khác | storage từ chối | §20 |
| AC-COMM-08 | Scan media | upload file EICAR | scan chạy | media `rejected`; post không `published` | §20 |
| AC-PRED-06 | Leaderboard từ ledger | có ledger điểm | tính lại scope S | khớp tổng hợp từ `score_ledger`; ranh giới tháng/mùa theo múi giờ [ĐÃ CHỐT theo 02] (đề xuất Asia/Ho_Chi_Minh, theo kickoff) | user suspended/deleted/synthetic: Phụ lục dữ liệu bóng đá |
| AC-PRED-07 | Scoring tắt | chưa có bảng điểm duyệt | fixture finished | không ghi điểm; UI "Chưa chấm", không hiện 0 điểm | §25.1 |
| AC-ADM-01 | Ma trận role | ma trận role × permission đã duyệt | mỗi role gọi mỗi admin endpoint | chỉ ô được phép trả 2xx, còn lại 403; 100% ô có TC | §16.1 |
| AC-ADM-02 | Audit | admin action thay đổi dữ liệu | thực hiện; thử sửa/xóa audit | audit có actor, role, action, target, reason (thiếu → 422), timestamp, request_id; sửa/xóa audit bị từ chối với mọi role | §6.3, §20 |
| AC-ADM-03 | MFA | admin chưa có MFA | đăng nhập portal | bị chặn tới khi enroll | §20 |
| AC-ADM-04 | Tự phong quyền | user thường hoặc role thấp | tự đổi role hoặc gọi admin API | 403/404, không thay đổi | §0.2 #7 |
| AC-ANL-01 | Analytics | chạy hành trình M.12 | thu sự kiện ở analytics sink | đúng tên/schema dictionary; 0 PII, 0 nội dung chat/AI; loại synthetic | §21 |
| AC-UX-01 | vi-VN | locale vi-VN | chạy locale suite | 0 chuỗi hard-code, 0 key thiếu; ngày dd/MM/yyyy, giờ 24h, số dạng 49.000 | §19 |
| AC-UX-02 | Co giãn chuỗi | pseudo-locale dài thêm `ux.pseudo_locale.expansion_pct` | render mọi màn MVP ở màn nhỏ nhất M.6 | không cắt chữ, không tràn | — |
| AC-UX-03 | A11y tự động | mọi màn MVP ở mọi state | axe (web); Flutter guideline: tap target iOS 44 pt / Android 48 dp, label, contrast | 0 vi phạm critical/serious; 0 guideline fail | §4.1 |
| AC-UX-04 | Cỡ chữ lớn | cỡ chữ hệ thống `ux.text_scale.max_tested_pct` | chạy TC-QA-001, 003, 009 | không mất chức năng/CTA | §4.1 |
| AC-UX-05 | Screen reader | TalkBack/VoiceOver bật | chạy TC-QA-001, 003, 009 | hoàn thành được; control có nhãn tiếng Việt có nghĩa (video) | thủ công |
| AC-UX-06 | Reduced motion | bật reduced motion | reveal prediction, animation | thay bằng chuyển trạng thái ≤ 250 ms | §4.1 |
| AC-UX-07 | Offline | có cache; mất mạng | mở app, thao tác ghi | cache + nhãn offline + thời điểm cập nhật; tin nhắn vào hàng đợi; post/comment giữ nháp, báo chưa gửi; prediction báo không gửi được | §4.2 |
| AC-UX-08 | Gửi lại | có hàng đợi offline | online lại | gửi với cùng key/`client_message_id`, không trùng; bị từ chối (quá deadline, bị chặn) → failed kèm lý do | — |
| AC-ROOM-01 | Room duy nhất (V1) | fixture F | nhiều job/request tạo room | tối đa 1 room chính thức cho F | §7.3 |
| AC-ROOM-02 | Slow mode (V1) | slow mode N giây | user gửi 2 tin cách nhau < N | tin 2 bị từ chối kèm thời gian chờ; moderator được miễn | §7.3 |
| AC-ROOM-03 | Dedupe event (V1) | đã nhận `room.event` X | provider gửi lại X | client hiển thị 1 lần | §7.4 |
| AC-ROOM-04 | Trạng thái room (V1) | provider đổi status | cập nhật | đúng trạng thái trong `nfr.rt.room_event.p95_ms`; giờ mở/đóng chat [ĐÃ CHỐT theo 02] | §7.3 |
| AC-QUIZ-01 | Không sửa sau submit (V1) | attempt đã submit với key | submit lại; sửa đáp án | cùng key trả kết quả cũ; sửa → 409 | §9.4 |
| AC-QUIZ-02 | Cửa sổ quiz (V1) | ngoài giờ mở/đóng (giờ server) | start/submit | từ chối | §9.4 |
| AC-QUIZ-03 | Giới hạn lượt (V1) | đạt `quiz.max_attempts` | start lượt mới | từ chối | §9.4 |
