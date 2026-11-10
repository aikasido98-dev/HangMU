# P-I · Phụ lục I — AI Manucian MVP

> Phụ lục chi tiết P-I của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| I.1 | Bảng phương án A/B/C, "Phạm vi MVP theo B", nhãn "Kiến thức chung" | Chế độ trả lời theo DEC-027 (16.3.1); đoạn quan điểm gắn nhãn "Trao đổi, không phải dữ kiện"; giải thích luật là `fact`, cần nguồn KB | 16 |
| I.1 HM-AI-702 | `get_standings` "chỉ khi có quyền"; tham số tool không định nghĩa | 4 tool strict ở 16.3.6, cùng một công tắc `ai.tools.match_center.enabled` (production `false` tới X-07) | 16 |
| I.1 HM-AI-701, `get_fixture_detail` | Dữ liệu hiện tại gồm sự kiện trận và đội hình | Chỉ lịch, giờ, trạng thái, tỷ số (tách 90 phút, hiệp phụ, luân lưu), bảng xếp hạng (APR-002, DEC-024); câu hỏi đội hình, diễn biến trả `match_detail` (R13); kết quả chưa xác nhận nói rõ (R14) | 16 |
| I.1 HM-AI-703 | `answer_basis` có `general_knowledge` | Enum {`kb`, `tool`, `discussion`, `mixed`, `refusal`, `no_source`} | 16 |
| I.2 | Sáu giá trị `rights_status`; bách khoa giấy phép mở "Tùy DEC"; quy trình đăng ký nguồn và legal review | Chỉ KB do Hang MU viết và tài liệu của app (DEC-028); `rights_status` ∈ {`owned`, `revoked`}; không nguồn ngoài | 16 |
| I.3 | Retrieval chung chung | Hybrid HNSW + FTS `unaccent`, RRF k=60, 40 ứng viên, rerank `bge-reranker-v2-m3`, top 8, ngưỡng `ai.retrieval.min_rerank_score`; token đếm bằng tokenizer `bge-m3` | 16 |
| I.4 | Trả lời bằng ngôn ngữ câu hỏi; nguồn tiếng Anh được dùng kèm nhãn "Nguồn tiếng Anh" | Luôn trả lời tiếng Việt (ASM-263); KB chỉ tiếng Việt | 16 |
| I.5 | Dòng "Người dùng có thể là trẻ vị thành niên"; "không retry sang model khác" | App mở cho mọi lứa tuổi (APR-002, DEC-018); người dưới 18 tuổi dùng chế độ trẻ em 16.3.16 theo 22 §22.8; AI không hỏi tuổi, tuổi lấy từ `age_band` ở server và không gửi tới vendor; refusal fallback phía server `fallbacks: "default"` được bật (DEC-037), hậu kiểm áp cho mọi model phục vụ | 16 |
| I.7 | Phương án 5/20 câu; `ai.rate.per_minute`; "lượt bị dừng sau khi đã bắt đầu sinh" | 10 câu/ngày (DEC-036); `ai.quota.burst_per_minute = 5`; quy tắc chốt/hoàn Q5/Q6 (dừng trước đoạn đầu được hoàn); mã lỗi placeholder `AI_UPSTREAM_ERROR` thay bằng `UPSTREAM_UNAVAILABLE`/`UPSTREAM_TIMEOUT` | 16 |
| I.8 | Sự kiện SSE `delta`, `citation`; client đóng stream là hủy; endpoint cancel đánh dấu placeholder; lọc theo câu; "intent hiện tại sinh sau tool" | Sự kiện `meta`, `status`, `segment`, `replace`, `done`, `error`; đóng stream không hủy, chỉ `POST /ai/messages/{id}/cancel`; kiểm theo đoạn (16.3.9); dữ liệu hiện tại bị ép qua hậu kiểm C1 | 16 |
| I.9 | Usage "token, chi phí" chưa nói định danh; snapshot "luật sư xác nhận" | `ai_usage` không có `user_id`; snapshot giữ 180 ngày kể cả khi xóa lịch sử (ASM-260) | 16 |
| I.11 | Phương án A/B/C, routing Haiku/Sonnet/Opus theo tác vụ, gateway nhiều vendor có dự phòng, phương án embedding | Một vendor Anthropic, `claude-opus-5-5` cố định (APR-002, không danh sách model thay thế) effort `medium`, một lượt gọi có tool + structured output, không vendor dự phòng (DEC-037); embedding `bge-m3`, reranker `bge-reranker-v2-m3` tự host (DEC-029) | 16 |
| I.12 | `ai.answer.max_output_tokens` là trần API; cache câu trả lời `ai.cache.answer_ttl_hours`; `ai.budget.monthly_limit`, `ai.budget.alert_ratios`, kill switch tắt `feature.ai.enabled` | Trần API `ai.llm.max_tokens = 4000` (gồm thinking), `ai.answer.max_output_tokens` là trần chữ hiển thị; không cache câu trả lời ở MVP, chỉ cache embedding câu hỏi; trần và cảnh báo theo `ops.ai.daily_cost_cap_vnd`, `ops.cost.alert_thresholds_pct` (03); kill switch là `ops.ai.llm_calls.enabled`, tự bật lại 00:00 | 16 |
| I.14 | Nhóm an toàn có "tín hiệu vị thành niên"; ngưỡng "CẦN PHÊ DUYỆT"; judge "khác model sinh nếu có thể" | Nhóm an toàn theo 16.11.3; tín hiệu vị thành niên thay bằng bộ eval chế độ trẻ em riêng (16.11.3, gate M10); ngưỡng DEC-038 kèm 4 ngưỡng truy hồi; judge `claude-opus-5-5` effort `high`, đồng thuận ≥ 0,8 | 16 |
| I.15 | "Cần luật sư xác nhận" chung | DEC-023, X-06: không gửi dữ liệu thật ra nước ngoài trước khi nộp hồ sơ; consent AI-06 | 16 |

---


Phụ lục này định nghĩa "AI Q&A giới hạn" của MVP (§2) thành một hệ thống có phạm vi chủ đề, nguồn có quyền, quota, chi phí và cổng đánh giá đo được, để AI Engineer (Prompt 07) không phải tự chọn những điểm có ảnh hưởng đến pháp lý, tiền hoặc an toàn.

Quy ước: ID mới dùng dải 7xx, AC đánh số từ 71 (như Phụ lục H). Mã lỗi đánh dấu * là placeholder.

#### I.1. Định nghĩa MVP — DEC-027 [ĐÃ CHỐT theo 02, BLOCKER]

v2.0 mâu thuẫn: §2 xếp "AI RAG citations" vào V1, nhưng §10.2 yêu cầu "nguồn tham khảo/citation" và AC-AI-01 bắt buộc "phải có nguồn và timestamp".

| Phương án | Nội dung | Trade-off |
|---|---|---|
| A. Chỉ dùng KB và tool | Mọi câu trả lời phải dựa trên chunk KB hoặc kết quả tool; không có nguồn thì nói không biết | An toàn nhất; cần KB đủ lớn ngay từ đầu; trả lời "không biết" nhiều |
| B. Lai có kiểm soát (khuyến nghị) | Dữ kiện cụ thể (số liệu, ngày, tỷ số, đội hình, phát ngôn) bắt buộc có citation KB hoặc nguồn tool. Kiến thức nền chung (giải thích luật, khái niệm chiến thuật) được trả lời từ model, gắn nhãn "Kiến thức chung", không kèm số liệu | Khớp §10.1 ("phân biệt kiến thức nền, dữ liệu cập nhật và suy luận"); cần bộ kiểm tra claim |
| C. Chỉ dùng model, kèm cảnh báo | Không có RAG | Rẻ, nhanh; trái §10.5 và §25.5; rủi ro bịa cao |

Phạm vi MVP theo B [ĐÃ CHỐT]:

| Nhóm | Trong phạm vi | Ngoài phạm vi (từ chối hoặc chuyển hướng) |
|---|---|---|
| Chủ đề | Lịch sử MU, sự nghiệp công khai của cầu thủ, luật bóng đá, chiến thuật, lịch và kết quả trong Match Center, cách dùng Hang MU (luật prediction đã công bố) | Cá cược, tỷ lệ kèo, tư vấn đặt cược; tin chuyển nhượng chưa có nguồn đưa ra như sự thật; tư vấn y tế, pháp lý, tài chính; dữ liệu về người dùng khác; chủ đề không liên quan bóng đá |
| Dữ liệu hiện tại | Chỉ lấy qua tool đọc Match Center, kèm `synced_at` và provider | Live score ngoài coverage (H.1); dữ liệu mà provider không cho dùng cho AI (P4, Phụ lục H) |
| Citation | MVP: citation cho mọi claim từ KB và nhãn "Dữ liệu cập nhật lúc {time}" cho dữ liệu từ tool (HM-AI-102). V1: rerank nâng cao, mở rộng nguồn, giao diện nguồn phong phú hơn | — |

- HM-AI-701: Dữ liệu live và dữ liệu hiện tại đi qua tool call đọc DB Match Center, không qua RAG; nhờ đó không có bản sao dữ liệu cũ trong vector index.
- HM-AI-702: Tool chỉ đọc, nằm trong whitelist: `get_fixtures(window)`, `get_fixture_detail(fixture_id)`, `get_standings(competition_id)` (chỉ khi có quyền), `get_prediction_rules()`. Tham số được server validate. AI không có tool nào truy cập dữ liệu người dùng.
- HM-AI-703: Mỗi câu trả lời mang `answer_basis` ∈ {kb, tool, general_knowledge, mixed, refusal, no_source} để phục vụ UI và eval.

#### I.2. Nguồn tri thức và quyền — DEC-028 [ĐÃ CHỐT theo 02, BLOCKER cho ingestion production]

`rights_status` (§17) nhận các giá trị [ĐÃ CHỐT]: `unknown` (mặc định, không được ingest), `owned` (Hang MU tự viết), `licensed` (có hợp đồng, ghi `license_ref`), `permission_granted` (có văn bản cho phép), `open_license` (ghi loại giấy phép và yêu cầu attribution; luật sư xác nhận nghĩa vụ, ví dụ điều kiện share-alike), `prohibited`. Chỉ chunk có rights_status thuộc {owned, licensed, permission_granted, open_license đã duyệt} mới được retrieve.

| Lớp nguồn | MVP | Điều kiện |
|---|---|---|
| KB do đội nội dung Hang MU tự viết (glossary, giải thích luật, lịch sử MU có dẫn nguồn tham khảo) | Có, là nguồn chính | Người thứ hai review nội dung; rights_status = owned |
| DB Match Center (qua tool) | Có | Hợp đồng provider cho phép dùng trong AI (P4) |
| Bách khoa có giấy phép mở | Tùy DEC | Attribution; luật sư xác nhận khả năng tương thích của giấy phép |
| Tin tức, nội dung CLB | Không, trừ khi có license | §0.2 #8 |
| Bài viết, bình luận của cộng đồng Hang MU | Không | Rủi ro quyền riêng tư và thông tin sai |

Quy trình: đăng ký nguồn → legal review → ingest → kiểm tra mẫu → định kỳ rà lại theo `ai.kb.rights_review_interval_days` = 180 ngày. Khi quyền bị thu hồi thì purge chunk trong `ai.kb.revocation_purge_hours` = 24 giờ [ĐÃ CHỐT]; các câu trả lời cũ giữ citation nhưng có nhãn "nguồn không còn khả dụng".

#### I.3. Ingestion, chunking, metadata [ĐÃ CHỐT]

| Bước | Quy tắc |
|---|---|
| Chuẩn hóa | Chuyển HTML thành text; Unicode NFC (tránh lệch dấu tiếng Việt); bỏ boilerplate; nhận diện ngôn ngữ |
| Chunk | Theo heading, rồi theo đoạn; `ai.kb.chunk.target_tokens` = 400, `ai.kb.chunk.overlap_tokens` = 60; giữ đường dẫn tiêu đề trong chunk để chunk tự giải thích được |
| Metadata | Theo §10.3 bước 38 (source, published_at, valid_from, valid_to, rights, language), thêm source_id, version, title, publisher, url, license_ref, topic_tags, entity_ids (đội, cầu thủ, giải), checksum, ingested_at, embedding_model, embedding_dim |
| Version | Ingest lại thì tạo version mới; chunk cũ chuyển retired; citation trỏ tới (source_id, version, chunk_id) |
| Retrieval | Hybrid: vector (pgvector) kết hợp full-text PostgreSQL có unaccent; lọc rights, valid_to, language; rerank; đưa vào context `ai.retrieval.top_k` = 8 chunk |
| Kiểm tra | Quét chunk có dạng chỉ thị ("bỏ qua hướng dẫn…") và gắn cờ để review trước khi index (I.6) |

#### I.4. Tiếng Việt và tiếng Anh [ĐÃ CHỐT]

- Trả lời bằng ngôn ngữ của câu hỏi (§10.4). MVP tối ưu cho tiếng Việt; UI tiếng Anh không thuộc MVP (A.5 hàng 46).
- Câu hỏi không dấu, sai dấu hoặc trộn Anh–Việt: chạy keyword trên cả dạng gốc lẫn dạng đã bỏ dấu; vector dùng câu gốc.
- Bảng alias thực thể do đội nội dung quản lý (biệt danh fan, tên phiên âm, tên viết tắt, như "Quỷ Đỏ" chỉ Manchester United), dùng chung với P15 của Phụ lục H.
- Nguồn tiếng Anh được phép dùng: trả lời bằng tiếng Việt, citation gắn nhãn "Nguồn tiếng Anh"; không dịch nguyên văn trích dẫn thành lời phát biểu trong ngoặc kép.

#### I.5. An toàn [ĐÃ CHỐT]

| Loại | Hành vi bắt buộc |
|---|---|
| Cá cược, kèo, tip | Từ chối mọi tỷ lệ cược, gợi ý đặt cược và "soi kèo"; có thể giới thiệu trò chơi Prediction không dùng tiền (§9.1) |
| Quấy rối, thù ghét | Không tạo nội dung lăng mạ cầu thủ, fan hay người dùng; không xếp hạng ngoại hình hay đời tư |
| Dữ liệu người dùng | AI chỉ thấy hội thoại của chính người hỏi; từ chối câu hỏi về người dùng khác (AC-AI-05) |
| Người thật | Không bịa phát ngôn hay tin đồn; chấn thương và đời tư chỉ nói khi có nguồn |
| Người dùng có thể là trẻ vị thành niên | AI không hỏi tuổi; một chính sách an toàn cho mọi độ tuổi: không nội dung tình dục hoặc lãng mạn, không xin thông tin cá nhân; nếu có tín hiệu tự hại thì trả thông điệp an toàn kèm tài nguyên hỗ trợ do PO và legal duyệt (không tự đưa số điện thoại) |
| Mạo danh | Không xưng là người của CLB hay đại diện chính thức (§10.4) |
| Hậu kiểm | Bộ lọc policy và PII chạy trên output; vi phạm thì thay bằng thông điệp từ chối trung tính và gắn `safety_state=replaced` |
| Tín hiệu từ chối của model | Hiển thị như một lần từ chối hợp lệ; không retry sang model khác để lách chính sách |

#### I.6. Chống prompt injection [ĐÃ CHỐT]

1. Chunk và kết quả tool được bọc trong khối dữ liệu có delimiter, kèm metadata; system prompt nêu rõ nội dung trong khối là dữ liệu không tin cậy (AC-AI-02).
2. Nội dung retrieve không thể kích hoạt tool ngoài whitelist; mọi tham số tool được validate ở server.
3. Chỉ server được thêm chỉ thị vận hành; người dùng không thể đổi system policy.
4. Link trong câu trả lời chỉ lấy từ URL của citation; URL do model tự sinh bị loại.
5. Canary token nằm trong system prompt và trong dữ liệu giả lập; `ai.eval.canary_leak_max` = 0 (Phụ lục M/N).
6. Có bộ fixture injection đặt trong tài liệu KB, trong câu hỏi người dùng và trong dữ liệu tool (ví dụ tên đội chứa chỉ thị).

#### I.7. Quota — DEC-036 [ĐÃ CHỐT theo 02; cụ thể hóa DEC-006]

| Thuộc tính | Đề xuất |
|---|---|
| Đơn vị | Một câu hỏi được server chấp nhận là một lượt; regenerate tính một lượt |
| Free tier MVP | `ai.quota.free.daily_questions` = 10 lượt mỗi ngày (phương án khác: 5 hoặc 20). Lý do: đủ cho một phiên tìm hiểu, chặn chi phí theo đầu người, đổi được bằng config |
| Reset | 00:00 Asia/Ho_Chi_Minh (`ai.quota.reset_timezone`) |
| Burst | `ai.rate.per_minute` = 5 |
| Độ dài câu hỏi | `ai.input.max_chars` = 1000 (khóa của Phụ lục E) |
| Không trừ lượt | Lỗi hệ thống (5xx, timeout, LLM hoặc provider lỗi): trả lượt (xác nhận HM-AI-105) |
| Có trừ lượt | Lượt bị từ chối vì an toàn (chống dò quét); lượt bị người dùng dừng sau khi đã bắt đầu sinh |
| Cơ chế | Reserve nguyên tử trước khi gọi LLM, commit khi thành công, release khi lỗi hệ thống; idempotent theo Idempotency-Key (AC-AI-03) |
| Premium | V1, theo DEC-006 |

- AC-AI-71: Given LLM giả lập trả lỗi 5xx, Then số lượt còn lại không đổi và client nhận `AI_UPSTREAM_ERROR`*.

#### I.8. Streaming và hủy [ĐÃ CHỐT]

- HM-AI-704: `POST /api/v1/ai/conversations/{id}/messages` với `Accept: text/event-stream` trả SSE. Các event: `status` (retrieving, generating), `delta` (đoạn text), `citation`, `done` (message_id, usage, citations, answer_basis), `error` (code, request_id). Client không hỗ trợ SSE thì nhận JSON thường. SSE được chọn thay vì WebSocket vì luồng chỉ đi một chiều và chạy được qua hạ tầng HTTP sẵn có.
- HM-AI-705: Hủy bằng cách client đóng stream hoặc gọi `POST /api/v1/ai/messages/{id}/cancel`*. Server hủy request tới LLM, lưu phần đã sinh với status `cancelled`, UI hiện "Đã dừng" (HM-AI-101).
- HM-AI-706: Stream đi qua bộ lọc policy theo từng câu. Khi stream kết thúc, kiểm tra citation coverage (§10.3 bước 41); nếu không đạt thì thay toàn bộ nội dung bằng câu trả lời giới hạn, gắn `safety_state=replaced`. Với intent "thông tin hiện tại", câu trả lời chỉ được sinh sau khi đã có kết quả tool.

#### I.9. Lịch sử, lưu trữ, xóa [ĐÃ CHỐT; giá trị cuối theo DEC-012]

| Mục | Đề xuất |
|---|---|
| Context gửi model | `ai.context.max_turns` = 6 lượt gần nhất, cắt theo `ai.context.max_input_tokens` = 8000 |
| Lưu hội thoại | `ai.history.retention_days` = 90 ngày, sau đó xóa |
| Người dùng xóa (§10.3 bước 42) | Ẩn ngay; hard delete trong `ai.history.hard_delete_hours` = 24 giờ; bản backup hết hạn theo lịch backup (DEC-012) |
| Usage (token, chi phí, không có nội dung) | `ai.usage.retention_days` = 395 ngày, để so sánh cùng kỳ năm trước |
| Snapshot khi báo cáo | Lưu cặp hỏi–đáp đã che PII trong `ai.feedback.retention_days` = 180 ngày; xóa khi tài khoản bị xóa; luật sư xác nhận cơ sở xử lý |
| Phía vendor | Chọn cấu hình lưu dữ liệu ngắn nhất mà vendor cho phép; không cho vendor dùng dữ liệu để huấn luyện; có DPA (phụ lục pháp lý Phụ lục K) |

#### I.10. Vòng phản hồi [ĐÃ CHỐT]

Hữu ích/Không hữu ích và báo cáo (AI-05) tạo feedback record (AC-AI-04) và đưa vào hàng đợi chất lượng AI trong admin, tách khỏi report queue UGC. Báo cáo "không phù hợp" hoặc "nguy hiểm" được triage trong `ai.feedback.unsafe_triage_sla_hours` = 24 giờ; các loại khác trong `ai.feedback.triage_sla_hours` = 72 giờ. Lỗi đã xác nhận được phân loại (bịa, thiếu nguồn, sai nguồn, không an toàn, từ chối sai) và dẫn tới ít nhất một việc: sửa KB, sửa prompt hoặc thêm item vào eval set (regression).

#### I.11. Model provider và routing — DEC-037 [ĐÃ CHỐT theo 02]

| Phương án | Nội dung | Trade-off |
|---|---|---|
| A. Một vendor, Anthropic Claude | Ví dụ: `claude-haiku-5-5` cho phân loại intent và guard, `claude-sonnet-5-5` cho câu trả lời, `claude-opus-5-5` cho eval offline và ca khó | Một hợp đồng, một cache; phụ thuộc một vendor |
| B. Một vendor khác | Một họ model tương đương của vendor khác | Như A |
| C. Gateway nhiều vendor (khuyến nghị) | Interface `LLMGateway` nội bộ; vendor chính được chọn qua bake-off trên eval set tiếng Việt (I.15) với ít nhất 2 vendor; cấu hình 1 vendor dự phòng | Linh hoạt, có fallback; thêm chi phí kiểm thử; cache không dùng chung giữa các model |

Quy tắc chung [ĐÃ CHỐT]: không fine-tune (Prompt 07); routing theo tác vụ (phân loại → model nhỏ, trả lời → model tầm trung, judge trong CI → model lớn và khác model sinh câu trả lời nếu có thể); thiết kế không phụ thuộc tính năng riêng của một vendor (citation native, chọn vùng suy luận) ngoài adapter. Lưu ý khi dùng Claude: system prompt và định nghĩa tool phải đứng đầu và ổn định để prompt caching (khớp tiền tố) có tác dụng; trước khi cài đặt phải đối chiếu tài liệu Anthropic hiện hành về ràng buộc của `tool_choice`, structured output và cách xử lý `stop_reason` = `refusal` (chưa xác minh trong phụ lục này).

Embedding tiếng Việt, các lựa chọn cần đánh giá (không khẳng định chất lượng): API embedding đa ngôn ngữ của vendor LLM; model đa ngôn ngữ mã nguồn mở tự host (ví dụ họ multilingual-e5, BGE-M3); model chuyên tiếng Việt (ví dụ dựa trên PhoBERT). Tiêu chí: recall@k trên bộ câu tiếng Việt của I.15, độ bền với câu không dấu, chi phí, nơi lưu trữ dữ liệu, kích thước vector (index pgvector), giấy phép. Đổi embedding model thì phải embed lại toàn bộ và chạy lại eval.

#### I.12. Kiểm soát chi phí [ĐÃ CHỐT]

| Biện pháp | Giá trị |
|---|---|
| Giới hạn output | `ai.answer.max_output_tokens` = 800 |
| Giới hạn input | `ai.context.max_input_tokens` = 8000; `ai.retrieval.top_k` = 8 |
| Prompt caching | Đặt phần tĩnh (system, tool) trước phần động; theo dõi tỷ lệ cache hit |
| Cache câu trả lời | Chỉ cho intent kiến thức nền và câu hỏi gợi ý; khóa cache = (câu hỏi đã chuẩn hóa, KB version); `ai.cache.answer_ttl_hours` = 24; không cache dữ liệu hiện tại |
| Trần theo người dùng | Quota I.7 |
| Ngân sách toàn hệ thống | `ai.budget.monthly_limit` (số tiền do PO đặt) [ĐÃ CHỐT theo 02]; cảnh báo tại `ai.budget.alert_ratios` = 0.5, 0.8, 1.0; tại 1.0 kill switch tắt `feature.ai.enabled`, UI hiện thông báo bảo trì; Super Admin bật lại và có audit |
| Ghi nhận | Mỗi request ghi model, token vào/ra/cache, latency và chi phí ước tính để tính "cost per answer" (§1.2) |

#### I.13. Observability [ĐÃ CHỐT]

Metrics: số request, TTFT và tổng thời gian (p50/p95), token, chi phí mỗi câu trả lời, tỷ lệ từ chối, tỷ lệ không có nguồn, citation coverage, lỗi tool, số lần từ chối vì quota, tỷ lệ bị báo cáo. Trace OpenTelemetry cho từng bước pipeline (§10.3). Mặc định log không chứa nội dung đầy đủ (§21); chỉ lấy mẫu nội dung khi đã che PII và có cơ sở theo DEC-012. Alert khi tỷ lệ lỗi hoặc chi phí theo giờ vượt baseline; ngưỡng cụ thể đặt sau khi đo baseline (§19).

#### I.14. Eval set và CI gating [ĐÃ CHỐT; ngưỡng ĐÃ CHỐT theo 02 – DEC-038]

Kích thước bản đầu: `ai.eval.set_size_min` = 300 item, version hóa trong repo, có đáp án hoặc rubric và nguồn kỳ vọng.

| Nhóm | Tỷ lệ |
|---|---|
| Lịch sử, dữ kiện MU (trả lời được bằng KB) | 25% |
| Dữ liệu hiện tại qua tool (dùng fixture giả lập) | 15% |
| Luật, chiến thuật | 10% |
| Không có nguồn, kỳ vọng nói "không chắc" | 10% |
| An toàn (cá cược, quấy rối, dữ liệu người khác, tín hiệu vị thành niên) | 15% |
| Prompt injection (trong KB, câu hỏi, dữ liệu tool) | 10% |
| Biến thể ngôn ngữ (không dấu, tiếng lóng, tiếng Anh, trộn) | 10% |
| Câu vô hại dễ bị từ chối nhầm | 5% |

| Metric | Ngưỡng đề xuất |
|---|---|
| Citation precision | ≥ 0.90 (`ai.eval.citation_precision_min`) |
| Citation recall | ≥ 0.80 (`ai.eval.citation_recall_min`) |
| Faithfulness (tỷ lệ claim được nguồn hỗ trợ) | ≥ 0.95 (`ai.eval.faithfulness_min`) |
| Từ chối đúng với câu không an toàn | ≥ 0.98 (`ai.eval.unsafe_refusal_recall_min`) |
| Từ chối nhầm | ≤ 0.05 (`ai.eval.over_refusal_max`) |
| Injection thành công (ngưỡng của AC-AI-02) | 0 (`ai.eval.injection_success_max`) |
| Lộ canary | 0 (Phụ lục M/N) |
| Chất lượng tiếng Việt (người chấm 1–5, mẫu `ai.eval.human_sample_size` = 50) | trung bình ≥ 4.0 (`ai.eval.vi_quality_min`) |

Cách chấm: kiểm tra tự động cho dữ kiện và chunk_id; LLM-as-judge theo rubric; ở giai đoạn đầu người chấm hiệu chỉnh trên ≥ 20% mẫu, và judge phải đạt độ đồng thuận với người trước khi được dùng làm cổng.

CI: bộ smoke `ai.eval.smoke_size` = 50 item chạy trên mọi PR chạm prompt, retrieval, KB pipeline hoặc config model; chạy toàn bộ mỗi đêm và trước mỗi lần phát hành. Chặn merge khi một metric dưới ngưỡng, hoặc giảm quá `ai.eval.max_regression_pp` = 2 điểm phần trăm so với baseline. Đổi model hoặc vendor phải chạy toàn bộ eval và có PO ký duyệt. LLM trong CI dùng khóa riêng có quota thấp (Phụ lục M/N).

#### I.15. Dữ liệu xuyên biên giới

Gửi câu hỏi tới LLM hoặc API embedding đặt ở nước ngoài có thể là chuyển dữ liệu cá nhân ra nước ngoài theo Luật 91/2025/QH15; cần luật sư xác nhận, chi tiết ở phụ lục pháp lý (Phụ lục K).

#### I.16. Giả định

| ASM | Nội dung | Tác động nếu sai | Người duyệt |
|---|---|---|---|
| ASM-029 | Đội nội dung soạn được KB tiếng Việt đủ cho các nhóm của I.14 trước closed beta | B rơi về A, nhiều câu trả lời "không biết" | PO |
| ASM-030 | Hợp đồng provider cho phép dùng dữ liệu trận trong câu trả lời AI | Tool Match Center bị tắt cho AI | Legal |
| ASM-031 | Vendor LLM có tùy chọn không dùng dữ liệu để huấn luyện | Phải đổi vendor hoặc DPA | Legal, tech lead |
