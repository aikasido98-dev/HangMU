# P-A1 · Phụ lục A (phần 1) — ID, mapping, ma trận phạm vi, glossary, quản trị quyết định

> Phụ lục chi tiết P-A1 của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| A.5 dòng 8 | "MVP ảnh, video V1 [CẦN PHÊ DUYỆT]" | Ảnh tĩnh MVP sau gate `feature.comm.media_image.enabled` (X-08); video V1 (DEC-017) | 12 |
| A.5 dòng 13 | Search "nhóm và phòng khi tính năng bật" | Chỉ `posts`, `users`; nhóm chat và Match Room không bao giờ tìm được (HM-SRCH-001) | 12 |
| A.3, A.4 | AC 17 gắn chương COMM | AC-COMM-02 giữ ID, do 18_MODR sở hữu; 12 chỉ có TC bề mặt feed, bình luận, tìm kiếm | 12 |
| A.5 dòng 19 | Match Room "V1" / "MVP cơ bản sau feature flag [CẦN PHÊ DUYỆT]" | MVP sau `feature.room.enabled`, mở khi admin bật cho trận và có moderator trực (HM-ROOM-203) | 13 |
| A.5 dòng 18 | Read receipt, typing, presence "không bật ở MVP" | [V1]: không code, flag, frame, cột dữ liệu (DEC-013) | 13 |
| A.4 dòng HM-PRED-001; A.5 hàng 22, 23; ASM-004 | "Blocked" chờ DEC-026; "Scoring tắt tới khi có bảng điểm"; bạn bè chờ duyệt | Hết block; scoring 5/3/2/0 thuộc MVP; bạn bè là [V1] (DEC-035) | 15 |
| A.3 HM-AI-002 | Bước phân loại intent riêng | Intent nằm trong structured output của lượt gọi duy nhất | 16 |
| §A.5 dòng 42, 43 | MVP "push cho chat, reply/mention, prediction, an toàn và bảo mật"; V1 gồm "gom thông báo" | MVP theo catalog 17.3.1, có gom cơ bản (17.3.3); V1 chỉ gồm sự kiện trận và giờ yên lặng (DEC-054) | 17 |
| A.3 dòng 17 | AC 17 gắn chương COMM | AC-COMM-02 giữ ID, do 18_MODR sở hữu | 18 |

---


Phụ lục này biến v2.0 thành bộ yêu cầu truy vết được: mỗi yêu cầu có ID ổn định, nhãn rõ ràng, đúng một phase và đường nối tới màn hình, API, DB, test; kèm mẫu quản trị quyết định và thay đổi để PO và các AI agent dùng chung một nguồn.

#### A.1. Quy ước định danh [ĐÃ CHỐT]

| Loại | Định dạng | Ví dụ | Quy tắc |
|---|---|---|---|
| Requirement | `HM-<MOD>-NNN` | HM-PRED-001 | 001–099: trích từ v2.0; từ 101: bổ sung của v2.1 và mọi CR sau. Cấp tuần tự, không tái sử dụng |
| Luật bất biến | `HM-GOV-001…010` | HM-GOV-006 | Số cuối trùng số mục §0.2 |
| Acceptance criterion | `AC-<MOD>-NN` | AC-PRED-01 | 01–10: từ v2.0 (bảng A.3); từ 11: bổ sung. Viết lại dạng Given/When/Then vẫn giữ ID |
| Test case | `TC-<MOD>-NNN` | TC-PRED-001 | Mỗi TC trỏ tới ít nhất một AC hoặc HM |
| Màn hình | `<MOD>-NN` | AUTH-01 | Giữ AUTH-01..03, COMM-01..03 |
| Quyết định | `DEC-NNN` | DEC-013 | Giữ DEC-001..012; quyết định mới từ DEC-013 |
| Giả định, Change Request, biên bản duyệt | `ASM-NNN`, `CR-NNN`, `APR-NNN` | CR-001 | Mẫu ở A.7 |
| Config, feature flag | lower.snake.dotted | `feature.rdm.enabled` | Flag dạng `feature.<mod>.<khả_năng>.enabled` |

Mã module và phần nguồn trong v2.0:

| Mã | Nguồn | Mã | Nguồn | Mã | Nguồn |
|---|---|---|---|---|---|
| GOV | §0, §26, §30 | MATCH | §8 | DATA | §17 |
| NAV | §3 | PRED | §9.1–§9.3, §25.1 | API | §18 |
| UX | §1.4, §4 | QUIZ | §9.4 | RT | §7.4 |
| AUTH | §5 (trừ AUTH-03) | AI | §10, §25.5 | NFR | §17.2, §19 |
| PROF | AUTH-03, §12.1 | RDM | §11, §25.2 | SEC, PRIV | §20 |
| COMM | §6.1–§6.2 | BADGE | §12.2–§12.3 | LEGAL | §20 (pháp lý, nền tảng), §25.6, §27 |
| MODR | §6.3, report queue §16.2 | ECON | §13, §25.3 | ANL | §21 |
| CHAT | §7.1–§7.2 | CLUB | §14, §25.4 | QA | §22 |
| ROOM | §7.3 | NOTI | §15 | OPS | Prompt 12, runbook |
| SRCH | Search ở §3 | ADM | §16 | PROC | §23, §24, §28, §29 |

Vòng đời và tham chiếu:
- Trạng thái requirement: Draft → Approved → In progress → Implemented → Verified (có evidence, §0.3) → Released; nhánh phụ Deprecated hoặc Superseded-by <ID>. Không xóa dòng khỏi Register.
- Sửa câu chữ không đổi nghĩa: giữ ID, tăng cột `rev`. Đổi nghĩa: cấp ID mới, ID cũ chuyển Superseded-by.
- Chỉ Requirement Register (Prompt 00, HM-PROC-001) cấp ID. Agent khác dùng ID tạm `HM-<MOD>-NEW-n` trong CR; Register cấp ID thật khi CR được duyệt.

| Nơi dùng | Quy ước bắt buộc |
|---|---|
| Commit, branch | Footer `Refs: HM-PRED-001, AC-PRED-01`; branch `feat/HM-PRED-001-khoa-deadline` |
| Pull request | Mục "Requirements" (HM/AC/TC) và mục "Evidence"; thiếu một trong hai thì không merge |
| OpenAPI, schema WebSocket | `x-requirements: [HM-PRED-001]` trên từng operation hoặc event |
| Code, migration | Comment `HM-…` chỉ đặt tại điểm thực thi quy tắc nghiệp vụ và đầu file migration |
| Test | Tên hoặc tag chứa TC và AC, ví dụ `test_tc_pred_001_ac_pred_01_reject_after_deadline` |
| Bug | Trường "Requirement impacted" bắt buộc (Prompt 09) |

#### A.2. Nhãn cho nội dung v2.0 và thứ tự ưu tiên [ĐÃ CHỐT]

v2.0 chỉ gắn nhãn chính thức ở §9.3 và cột "Đã chốt" của §11.2. Register áp quy tắc dưới đây cho phần còn lại; nhãn do AI gán chỉ là đề xuất cho tới khi có APR, và AI không bao giờ tự gán ĐÃ CHỐT.

| Dấu hiệu trong v2.0 | Nhãn trong Register | Ví dụ |
|---|---|---|
| Thuộc §0.2 | BẤT BIẾN | HM-GOV-001…010 |
| Ghi rõ "đã chốt" hoặc "cố định" | ĐÃ CHỐT (giữ nguyên) | §1.2 ba trụ cột; §3.1 năm tab; §11.2 các hàng Mục đích, Cách ghép, Phạm vi, Hiển thị |
| Có chữ "đề xuất", "gợi ý", "minh họa", "cân nhắc", "tên mẫu" | ĐÃ CHỐT | Thứ tự phát hành §2, màu §4.1, §7.4, giá §13.3, §18.1, §18.3, §21, §23 |
| Có "cần duyệt", "phải được chốt", "nếu được duyệt/bật", hoặc thuộc chủ đề một DEC | ĐÃ CHỐT theo 02 | Phương thức đăng ký §5.2, buffer §9.2, hàng Tuổi §11.2, privacy mặc định §12.1 |
| Câu bắt buộc còn lại, không nhãn | BASELINE v2.0 (nhãn tạm) | Argon2id/bcrypt §5.3, cursor §18.2 |

Câu vừa có dấu hiệu đề xuất vừa có dấu hiệu cần duyệt (ví dụ §14.1) nhận ĐÃ CHỐT theo 02. BASELINE v2.0 được triển khai đúng như viết, không được nới lỏng, chỉ đổi qua CR; PO chuyển hàng loạt thành ĐÃ CHỐT bằng một APR khi duyệt Register ở gate G0 (DEC-031). Nội dung §25 có giá trị yêu cầu; §24 là hướng dẫn quy trình.

Thứ tự ưu tiên khi hai đoạn mâu thuẫn (trên thắng dưới):
1. BẤT BIẾN (§0.2).
2. Quyết định PO đã ghi (DEC ở trạng thái Decided kèm APR); quyết định mới hơn thắng.
3. ĐÃ CHỐT của v2.0.
4. [SỬA LỖI TÀI LIỆU] của v2.1, thay đoạn v2.0 tương ứng; nếu chạm mục ĐÃ CHỐT hoặc chạm an toàn, tiền, pháp lý thì chỉ có hiệu lực sau APR.
5. BASELINE v2.0 và §25.
6. [ĐÃ CHỐT] của v2.1, rồi đề xuất của v2.0 cùng chủ đề. Đề xuất chỉ lấp khoảng trống, không ghi đè mục 1–5.
7. Prompt §24: không tạo yêu cầu; nếu khác §0–§23 thì §0–§23 thắng.

Khi mâu thuẫn chưa có quyết định: an toàn, pháp lý, tiền áp cách hiểu hạn chế hơn; phạm vi theo §2 cho tới khi DEC-013 được duyệt, tính năng không có trong §2 là "chưa xếp phase" (không thiết kế chi tiết, không code); mâu thuẫn mới ghi vào CR hoặc DEC, không tự chọn.

#### A.3. Chuyển số thứ tự cũ sang ID ổn định [SỬA LỖI TÀI LIỆU]

v2.0 dùng một dãy số 1–82 chạy xuyên chương; từ v2.1 chỉ trích dẫn bằng ID dưới đây. Danh sách 1–6 của Prompt 00 và 1–10 của Prompt 03 là bước trong prompt, giữ nguyên số, không cấp ID.

| Số cũ | Vị trí | ID mới | Nội dung |
|---|---|---|---|
| 1–10 | §0.2 | HM-GOV-001…010 | Luật bất biến, giữ số |
| 11 | §5.4 | AC-AUTH-01 | Đăng ký, xác minh, lỗi cạnh trường |
| 12 | §5.4 | AC-AUTH-02 | OTP hết hạn, không tái sử dụng; resend bị rate limit |
| 13 | §5.4 | AC-AUTH-03 | Đăng xuất một hoặc tất cả thiết bị |
| 14 | §5.4 | AC-AUTH-04 | Chặn token hết hạn, bị revoke, user suspended |
| 15 | §5.4 | AC-PROF-01 | Không đọc/sửa profile người khác |
| 16 | §6.4 | AC-COMM-01 | Đăng bài idempotent |
| 17 | §6.4 | AC-COMM-02 | Block ẩn nội dung, tương tác, chặn DM |
| 18 | §6.4 | AC-COMM-03 | Comment đã xóa bị ẩn, audit được giữ |
| 19 | §6.4 | AC-MODR-01 | Trạng thái report queue; ẩn danh tính reporter |
| 20 | §6.4 | AC-COMM-04 | Cursor không trả trùng |
| 21–25 | §7.5 | AC-CHAT-01…05 | Reconnect; client_message_id; subscribe trái phép; rate limit; block/report trên REST và WS |
| 26–30 | §8.3 | AC-MATCH-01…05 | Dedupe fixture; postponed/cancelled; timezone; stale; truy vết provider |
| 31–35 | §9.5 | AC-PRED-01…05 | Khóa sau deadline; một bản active; không chấm hai lần; tie; hủy/hoãn |
| 36–42 | §10.3 | HM-AI-001…007 | 7 bước RAG pipeline, theo thứ tự |
| 43–47 | §10.5 | AC-AI-01…05 | Nguồn và timestamp; prompt injection; quota; report answer; không lộ secret |
| 48–55 | §11.3 | HM-RDM-001…008 | 8 bước luồng Red Devils Match |
| 56–60 | §11.5 | AC-RDM-01…05 | Cô lập cohort; mutual consent; block; rút consent; report |
| 61–65 | §17.2 | HM-NFR-001…005 | Bậc hạ tầng S1–S3, điều kiện sharding, SLO trước khi tuyên bố tải |
| 66–72 | §22.2 | HM-QA-001…007 | Definition of Done |
| 73–82 | §29 | HM-PROC-001…010 | Trình tự triển khai |

ID neo dùng ở A.4, Register giữ nguyên khi cấp tiếp: HM-PRED-001 (§9.2, khóa prediction sau deadline), HM-COMM-001 (§18.2 Idempotency-Key cho tạo bài), HM-CHAT-001 (§7.1, gửi lại bằng client_message_id cũ), HM-RDM-009 (§11.4 câu đầu). AC-COMM-02 và AC-CHAT-05 cùng kiểm tra block nên TC liên quan phải trỏ cả hai.

#### A.4. Traceability matrix [ĐÃ CHỐT]

Bắt buộc trước khi code (§0.3, HM-QA-001); mỗi HM một dòng; ô không áp dụng ghi "N/A – lý do". Cột: Req ID · Tóm tắt · Nguồn § · Nhãn · Phase · Màn hình · API REST/WS · DB (bảng.cột, ràng buộc) · Config/flag · Analytics event · AC · TC · DEC/ASM · Trạng thái · Evidence (link CI run, log, ảnh chụp).

| Req | Nguồn, nhãn | Màn hình · API · DB · config | AC → TC | DEC · Trạng thái |
|---|---|---|---|---|
| HM-PRED-001 Khóa prediction sau deadline ở server | §9.2, §25.1; BASELINE v2.0 | MATCH-02* · `PUT /api/v1/fixtures/{id}/prediction` → `PRED_LOCKED`* · predictions.locked_at, fixtures.kickoff_at · `pred.deadline.buffer_minutes` | AC-PRED-01 → TC-PRED-001 gửi sau deadline 1 giây: bị từ chối, không ghi bản ghi; TC-PRED-002 client giữ màn hình cũ sau deadline | Giá trị buffer chờ DEC-026 · Blocked |
| HM-COMM-001 Tạo bài idempotent | §18.2, §6.4; BASELINE v2.0 | COMM-02 · `POST /api/v1/posts` + header Idempotency-Key · posts; khóa idempotency unique(user_id, key)* · event post_created phát một lần | AC-COMM-01 → TC-COMM-001 gửi hai lần cùng key: một post, cùng response; TC-COMM-002 cùng key khác body: lỗi `IDEMPOTENCY_KEY_REUSED`* | — · Draft |
| HM-CHAT-001 Gửi lại không tạo tin trùng | §7.1, §7.4, §17; BASELINE v2.0 (§7.4 là ĐỀ XUẤT) | CHAT-02* · WS `message.send`/`message.ack`; `POST /api/v1/messages` · messages unique(sender_id, client_message_id) | AC-CHAT-02 → TC-CHAT-001 gửi lại qua WS: một bản ghi, ack cùng message_id; TC-CHAT-002 WS timeout rồi gửi REST cùng client_message_id: một bản ghi | — · Draft |
| HM-RDM-009 18+ không tìm, xem, roulette, nhắn tin với 16–17 | §11.4, §25.2, HM-GOV-006; BẤT BIẾN, cohort ĐÃ CHỐT theo 02 | RDM-* (V2) · mọi endpoint RDM, search, notification, admin export · match_profiles.age_cohort (đề xuất đổi tên rdm_profiles) · `feature.rdm.enabled=false` | AC-RDM-01 → TC-RDM-001 ma trận cohort × bề mặt (discovery, roulette, xem hồ sơ, chat, notification, cache, export): 0 kết quả chéo | DEC-004 · Blocked (V2) |
| HM-AI-001 Kiểm tra user, quota, safety trước khi gọi LLM | §10.3 bước 36, §10.5; BASELINE v2.0 | AI-01* · `POST /api/v1/ai/conversations/{id}/messages` → `AI_QUOTA_EXCEEDED`*; `GET /api/v1/ai/usage` · bộ đếm usage theo user và kỳ* | AC-AI-03 → TC-AI-001 gọi API trực tiếp khi hết quota: bị từ chối, LLM giả lập không được gọi; TC-AI-002 nhiều request song song tại ngưỡng: không vượt | Giá trị quota chờ DEC-036 · Blocked |

\* Tên tạm, chốt theo catalog màn hình và API của phụ lục tương ứng. TC ở đây chỉ minh họa; QA bổ sung đủ theo Prompt 09.

#### A.5. Ma trận phạm vi hợp nhất [ĐÃ CHỐT theo 02 – DEC-013]

Mỗi tính năng xuất hiện ở bất kỳ đâu trong v2.0 có đúng một dòng. Ô "Đề xuất" khác với §2 mang nhãn [ĐÃ CHỐT], trừ ô ghi [ĐÃ CHỐT theo 02]; "—" ở cột §2 nghĩa là §2 không nhắc tới. Tính năng chưa được duyệt phase thì feature flag OFF.

| # | Tính năng | § | §2 | Vấn đề | Đề xuất | DEC |
|---|---|---|---|---|---|---|
| 1 | Đăng ký, đăng nhập, OTP, phiên | §5 | MVP | Phương thức mặc định còn mở | MVP | DEC-001 |
| 2 | Hồ sơ, Manucian Identity | §3, AUTH-03, §12.1 | MVP | §12.1 không ghi phase | MVP gồm trường §12.1; huy hiệu, cosmetic từ V1 | DEC-005 |
| 3 | Xóa tài khoản, xuất dữ liệu | §5.3, §19 | — | Không có API | MVP; nghĩa vụ cần luật sư xác nhận | DEC-012 |
| 4 | Age gate toàn app | §5.2 | — | Ngày sinh "chỉ khi cần age gate" | Theo DEC-018 [ĐÃ CHỐT theo 02] | DEC-018 |
| 5 | Feed Mới nhất, Theo dõi; post, comment, Like, follow | §6.1–§6.2 | MVP | Thiếu API follow | MVP | — |
| 6 | Filter "Đang thảo luận" | §6.1 | Không rõ | Cần rule xếp hạng | Ẩn ở MVP; bật khi PO duyệt rule | — |
| 7 | Sửa bài, nhãn edited | COMM-03 | Không rõ | Thiếu API và trạng thái | MVP | — |
| 8 | Media trong bài | COMM-01/02, §17 | — | "nếu media được bật" | MVP ảnh, video V1 [ĐÃ CHỐT theo 02] | DEC-017 |
| 9 | Draft | COMM-02 | — | Cục bộ hay server chưa chọn | Draft cục bộ trên thiết bị | — |
| 10 | Audience control, bài private | COMM-02, §6.2 | — | §6.2 nhắc "bài private" | Không thuộc MVP; một audience "cộng đồng" | DEC-005 |
| 11 | Share, ghim bài | §6.1 | — | Không định nghĩa | Share = copy link hoặc share sheet; chỉ Community Manager trở lên được ghim | — |
| 12 | Chủ đề | §3, §12.1, §14.1 | — | Không định nghĩa, không có bảng | Không làm ở MVP; nếu cần thì lập CR sau khi luật sư xác nhận K-VN-09 (NĐ 147 cấm sắp xếp nội dung người dùng theo chuyên mục cố định) | — |
| 13 | Search | §3, COMM-01 | — | Không có API | MVP: bài viết, người dùng; nhóm và phòng khi tính năng bật | DEC-054 |
| 14 | Report, block | §6.3 | MVP | — | MVP | — |
| 15 | Kháng nghị | §6.3, §15, §16.2 | — | Không có bảng, API | MVP một cấp | — |
| 16 | Admin console | §3, §16 | MVP | Payment operations, Finance Operator cần thanh toán (V1) | MVP trừ hai mục này | — |
| 17 | Chat 1:1, nhóm chat (text) | §7.1–§7.2 | MVP | §3 không có lối vào | MVP; lối vào do phụ lục UX, không thêm tab | — |
| 18 | Read receipt, typing, presence, chat media/voice | §7.1, §7.4 | — | — | Không bật ở MVP | DEC-009 |
| 19 | Match Room | §3, §7.3, §23 | V1 | §7.3 ghi "cho MVP" | MVP cơ bản sau feature flag [ĐÃ CHỐT theo 02] | DEC-015 |
| 20 | Poll | §7.3, §14 | — | Không có đặc tả | V1, cần CR đặc tả | — |
| 21 | Match Center, ingestion | §8 | MVP | — | MVP | DEC-003 |
| 22 | Prediction trận | §9.2–§9.3 | MVP | Scoring tắt tới khi có bảng điểm (§25.1) | MVP | DEC-002 |
| 23 | Leaderboard | §9.2 | MVP | Scope chưa chọn; "bạn bè" chưa định nghĩa | MVP: trận và mùa, toàn cộng đồng; bạn bè V1 | DEC-002 |
| 24 | Quiz, Fan Challenge | §9.4 | V1 | — | V1 | — |
| 25 | AI Manucian Q&A | §10 | MVP "giới hạn" | Citation vừa V1 vừa bắt buộc | RAG tối thiểu có citation [ĐÃ CHỐT theo 02] | DEC-027 |
| 26 | Quota AI premium | §10.2, §13.3 | V1 | — | MVP chỉ có quota free | DEC-006 |
| 27 | Red Devils Match | §11 | V2 | §11.2 "Cân nhắc MVP 18+" | V2, flag OFF | DEC-004 |
| 28 | Huy hiệu | §12.2 | V1 | Chưa có tiêu chí | V1; mỗi huy hiệu cần rule được duyệt | — |
| 29 | Hall of Fame | tiêu đề §12 | — | Không có đặc tả | V1 sau CR đặc tả | — |
| 30 | My Old Trafford | §12.3 | — | Phụ thuộc cosmetic | V1 | DEC-011 |
| 31 | Fan Point | §13.1 | — | Lẫn với điểm dự đoán | V1 [ĐÃ CHỐT theo 02] | DEC-055 |
| 32 | MU Coin | §13.1, §25.3 | — | — | Không trước V1, flag OFF | DEC-007 |
| 33 | Cosmetic | §12.3, §13.2 | V1 | Đơn vị giá mâu thuẫn | V1 | DEC-007 |
| 34 | Virtual gifts | §13.2 | — | Trái "không chuyển P2P" | Ngoài phạm vi tới khi có DEC [ĐÃ CHỐT theo 02] | DEC-007 |
| 35 | Subscription, VIP | §13.3 | V1 | §3 Profile hiện subscription | V1; MVP ẩn mục | DEC-006 |
| 36 | Gói ad-free, quảng cáo | §13.3 | — | Không có đặc tả quảng cáo | Ngoài phạm vi, cần CR | — |
| 37 | Battle Pass | §2, §13.3 | V2 | Không định nghĩa | V2 sau CR đặc tả | — |
| 38 | Fan Shop hàng thật | §13.3, §23 | V2 | §23 đặt ở P6 | V2 | — |
| 39 | Fan Squad | §14.1 | V1 | Chồng lấn "nhóm" ở §3 | V1 | — |
| 40 | Fan Club tiers | §13.3, §14.2 | V2 | Người trả phí chưa rõ | V2 | DEC-008 |
| 41 | Watch Party, Match Day Club | §14.3–§14.4 | Chỉ "Watch Party voice" ở V2 | Phần còn lại không có phase | V2 toàn bộ | — |
| 42 | Notifications cơ bản | §3, §15, §18.3 | — | API nằm trong "API inventory — MVP" | MVP: trung tâm in-app; push cho chat, reply/mention, prediction, an toàn và bảo mật | DEC-054 |
| 43 | Notifications nâng cao | §15 | V1 | "nâng cao" chưa định nghĩa | V1: sự kiện trận, gom thông báo, quiet hours | DEC-003 |
| 44 | Analytics | §21 | MVP | Event monetization thuộc V1 | Chỉ event của tính năng đã bật | DEC-012 |
| 45 | Web người dùng, public pages | §3.1, §18.1 | — | — | Mobile và admin web ở MVP [ĐÃ CHỐT theo 02] | DEC-014 |
| 46 | Giao diện tiếng Anh | §19 | — | — | Không thuộc MVP; kiến trúc sẵn i18n | — |
| 47 | Creator analytics | §1.3 | — | — | Ngoài phạm vi tới khi có CR | — |

Ánh xạ pha §23 sang phạm vi [ĐÃ CHỐT]:

| Phạm vi | Pha §23 | Điều chỉnh |
|---|---|---|
| MVP | P0–P5 (closed beta chạy bản MVP) | P4 chỉ gồm chat 1:1/nhóm, AI theo DEC-027, room theo DEC-015 |
| V1 | P6 tách thành P6a Engagement (quiz, challenge, huy hiệu, Fan Squad, notifications nâng cao, Fan Point) và P6b Monetization (cosmetic, subscription, payment webhook) | Fan Shop hàng thật rời P6 |
| V2 | P7 cùng Fan Shop hàng thật, Fan Club tiers, Watch Party, Match Day Club, Battle Pass | Red Devils Match chỉ sau DEC-004 |

#### A.6. Glossary bổ sung [ĐÃ CHỐT]

| Thuật ngữ | Định nghĩa dùng từ v2.1 | Không nhầm với |
|---|---|---|
| Nhóm chat (§7.2) | Conversation nhiều người, vào bằng lời mời; owner/admin/member chỉ có quyền trong nhóm; không có feed, không khám phá công khai | Fan Squad |
| Fan Squad (§14.1) | Cộng đồng có feed nội bộ, chat, chủ đề; chế độ truy cập chờ chốt (§14.1) | Nhóm chat |
| Fan Club tier (§13.3, §14.2) | Gói trả phí Silver/Gold/Platinum nâng cấp một Fan Squad; người trả là chủ Squad (diễn giải, chờ DEC-008) | Subscription cá nhân |
| "nhóm" ở tab Community (§3) | MVP: không hiển thị khám phá nhóm; từ V1 là danh bạ Fan Squad | Nhóm chat |
| Chủ đề (§3, §12.1, §14.1) | Chưa định nghĩa ở MVP; mọi phương án cần luật sư xác nhận theo K-VN-09 trước khi lập CR | Hashtag tự do (không có) |
| Match Room (§7.3) | Phòng chat chính thức duy nhất của một fixture, do hệ thống tạo | Nhóm chat, Watch Party |
| Match Day Club (§14.4) | Không gian hoạt động theo trận do Fan Squad hoặc Fan Club tổ chức (lịch, poll, challenge, recap); sự kiện user tạo cần duyệt | Match Room |
| Watch Party (§14.3) | Phiên đồng bộ chat, voice, reaction, poll và trạng thái trận; không có video | Livestream (cấm, HM-GOV-005) |
| Poll | Câu hỏi lấy ý kiến, không chấm điểm, không thưởng | Prediction |
| Điểm dự đoán (§9, §17 score_ledger) | Chỉ sinh từ scoring; quyết định leaderboard prediction; không mua, đổi, chuyển | Fan Point |
| Fan Point (§13.1) | Điểm hoạt động miễn phí, ghi wallet_ledger; không ảnh hưởng xếp hạng prediction (chờ DEC-055) | Điểm dự đoán, MU Coin |
| MU Coin (§13.1) | Tiền ảo mua bằng tiền thật; flag OFF tới khi có DEC-007 | Fan Point |
| Huy hiệu thành tích (§12.2) | Cấp theo rule công bố, không bán; True Manucian, Prediction Champion, Community Contributor, Match Expert, Top Fan là tên huy hiệu, chưa có tiêu chí | Badge đếm thông báo (§3.1, §4.1); VIP supporter status trả phí |
| Hall of Fame (§12) | Trang chỉ đọc vinh danh người đạt huy hiệu theo mùa (chờ CR đặc tả) | Leaderboard |
| My Old Trafford (§12.3) | Trang trưng bày cosmetic và huy hiệu của user | Ảnh sân thật (cần quyền, DEC-011) |
| Manucian Identity (§12.1) | Tập trường nhận diện fan trên hồ sơ | AI Manucian (trợ lý), True Manucian (huy hiệu) |
| Theo dõi, bạn bè | Theo dõi là quan hệ một chiều (§6.2); bạn bè là hai user theo dõi lẫn nhau, dùng cho scope leaderboard (§9.2) | Friend mode của RDM (không tạo quan hệ bạn bè) |
| public, community-only, private (§12.1) | Khách chưa đăng nhập xem được (chỉ khi có public pages); mọi user đã đăng nhập; chỉ chủ tài khoản | (DEC-005) |
| Fan Challenge (§9.4) | Nhiệm vụ theo tuần hoặc mùa | Risk challenge, CAPTCHA (§5.3) |
| Fixture | Trận bóng; code dùng "fixture" | Cặp ghép RDM: tiền tố `rdm_` |
| Quản trị nhóm, quản trị hệ thống | owner/admin của nhóm (§7.2); vai trò ở §16.1 | — |
| Phạm vi phát hành, pha triển khai, bậc hạ tầng | MVP/V1/V2 (§2); P0–P7 (§23); S1–S3 (§17.2, đổi tên từ "Phase 1–3") | — |
| Fan Shop | Chỉ hàng hóa vật lý (V2) | Cửa hàng cosmetic (vật phẩm ảo) |
| Squad (persona §1.3) | Fan Squad (ASM-003) | Đội hình cầu thủ |

#### A.7. Quản trị tài liệu và quyết định [ĐÃ CHỐT]

**A.7.1. Decision log.** Cột bắt buộc: ID · Câu hỏi · Bối cảnh § · Phương án (2–3) và trade-off · Khuyến nghị mặc định · BLOCKER/NON-BLOCKER · Chặn gì (HM, phase, gate) · Owner · Hạn (gate) · Trạng thái (Open, Proposed, Decided, Superseded, Withdrawn) · Quyết định · Ngày · Người quyết định · APR.

Phân loại DEC hiện có:

| DEC | BLOCKER cho | Hạn | Owner |
|---|---|---|---|
| 001 Phương thức đăng nhập | MVP (AUTH-02) | G0 | PO, Security |
| 002 Scoring, tie-break (chi tiết hóa ở DEC-025, DEC-026, DEC-034, DEC-035) | MVP scoring và leaderboard (§25.1) | Trước P3 | PO |
| 003 Data provider, quyền redistribution | MVP Match Center và deadline prediction; dev dùng mock | G0 | PO, Tech Lead, luật sư |
| 004 Tuổi Red Devils Match | V2; không chặn MVP | Trước P7 | PO, luật sư, Safety Lead |
| 005 Privacy mặc định | MVP hồ sơ, feed, search | G0 | PO, Privacy |
| 006 Giá, entitlement | V1 monetization | Trước P6 | PO, tài chính, luật sư |
| 007 MU Coin | V1 economy | Trước P6 | PO, luật sư |
| 008 Fan Club tier | V2 | Trước P7 | PO |
| 009 Chat media, voice, read receipt, presence | Không chặn (mặc định §7.1: text, tắt) | Trước P4 | PO |
| 010 DAU/MAU, SLO | Gate beta (load test) | Trước P4 | PO, Tech Lead |
| 011 Trademark, hình ảnh | Beta công khai, nộp store | Trước P5 | PO, luật sư |
| 012 Retention, xóa dữ liệu, analytics consent | Phát hành MVP | G0 | PO, Privacy, luật sư |

Mục "cần duyệt" trong v2.0 chưa có DEC: buffer deadline §9.2 → DEC-026; scope leaderboard §9.2 → DEC-034, DEC-035; audience control, draft (COMM-02) → DEC-005 và A.5; phương thức đăng ký §5.2 → DEC-001; privacy mặc định §12.1 → DEC-005; ngưỡng dual approval §13.4 → DEC-006; SLA rút consent (AC-RDM-04) → DEC-004; capacity, invite, retention nhóm §7.2 → config và DEC-012; rule xóa khẩn cấp §6.3 → DEC mới ở phụ lục an toàn; truy cập Fan Squad §14.1 → DEC mới trước V1; reaction ngoài Like §6.2 → CR khi cần.

**A.7.2. Assumption log** (trường theo §0.3, thêm "Liên quan" và "Hạn xác minh"):

| ID | Nội dung | Lý do | Tác động nếu sai | Người duyệt | Trạng thái |
|---|---|---|---|---|---|
| ASM-001 | Câu bắt buộc không nhãn của v2.0 là ý định của PO (BASELINE v2.0) | §0.1 nói mọi yêu cầu đã được phân loại | Gỡ phần đã làm | PO | Chờ duyệt ở G0 |
| ASM-002 | P0–P5 của §23 là MVP; closed beta chạy bản MVP | §23 đặt beta ở P5 | Lệch lịch V1 | PO | Chờ duyệt |
| ASM-003 | "squad" ở §1.3 là Fan Squad | Ngữ cảnh persona | Thiếu màn đội hình cầu thủ | PO | Chờ duyệt |
| ASM-004 | "bạn bè" ở §9.2 là theo dõi lẫn nhau | §17 không có quan hệ bạn bè | Đổi logic leaderboard | PO | Chờ duyệt |

**A.7.3. Change Request (CR)** thay cho cả "Change Proposal" (HM-GOV-001), "Change Request" (HM-PROC-010) và "Optional proposal — not approved" (Prompt 02). Trường: CR-ID · Người/agent đề xuất · Ngày · Loại (thêm tính năng, đổi yêu cầu, đổi phase, sửa lỗi tài liệu) · Mô tả và lý do · HM/§ bị ảnh hưởng · Tác động (UX, tiền, pháp lý, an toàn, kiến trúc, chi phí, lịch) · Phương án và khuyến nghị · Trạng thái (Đề xuất – chưa duyệt, Đang xem xét, Đã duyệt, Từ chối, Hoãn) · Người duyệt, APR · Phiên bản nhận thay đổi. CR chưa duyệt không được code, không vào backlog.

**A.7.4. Biên bản phê duyệt (APR).** Trường: APR-ID · Đối tượng (DEC, CR, Register, gate, release) · Phiên bản tài liệu · Người duyệt, vai trò · Ngày · Kết quả (Duyệt, Duyệt có điều kiện, Từ chối) · Điều kiện · Link bằng chứng · Ngày kiểm tra chính sách pháp lý và nền tảng (§27).

**A.7.5. Changelog.** MAJOR khi đổi phạm vi hoặc mục ĐÃ CHỐT/BẤT BIẾN; MINOR khi thêm phụ lục, requirement hoặc DEC được quyết; sửa lỗi không đổi nghĩa thêm số bản sửa (2.1.1).

| Phiên bản | Ngày | Thay đổi | CR/DEC/APR | Người duyệt |
|---|---|---|---|---|
| 2.0 | 05/11/2026 | Bản gốc | — | PO |
| 2.1 | (dự thảo) | Phụ lục bổ sung A–N | DEC-013 trở đi | Chờ APR |

**A.7.6. Người phê duyệt.** AI agent không phê duyệt bất kỳ mục nào; một người có thể giữ nhiều vai; tên cụ thể do PO điền (DEC-031).

| Loại phê duyệt | Quyết định (A) | Tham vấn bắt buộc (C) |
|---|---|---|
| Phạm vi, phase, CR tính năng, Register | PO | Tech Lead |
| Kiến trúc, ADR, stack | Tech Lead; PO đồng ký nếu đổi chi phí | Security |
| Pháp lý, IP, thanh toán, chính sách nền tảng | PO | Luật sư (ý kiến bằng văn bản) |
| An toàn trẻ vị thành niên, Red Devils Match, moderation | PO | Luật sư, Safety Lead |
| Requirement Done | QA Lead ký evidence; PO chấp nhận | — |
| Go/No-Go | PO | Release Manager, QA Lead, Security |
