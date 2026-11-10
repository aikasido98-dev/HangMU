# P-N1 · Phụ lục N (phần 1) — NFR tạm tính, load profile, quan sát

> Phụ lục chi tiết P-N1 của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| N.2 | DEC-039 có 3 bậc | Chốt bậc Cân bằng | 03 |
| N.3 | "MAU mục tiêu do PO đưa ra, không có giá trị mặc định" | Theo DEC-010 và profile ở 3.12 | 03 |
| N.3 ghi chú sau bảng biến | Slow mode, kích thước, chia phòng "phải được quyết" | Slow mode 10 giây, trần 20 tin/giây/phòng; không chia phòng ở MVP (DEC-010) | 13 |
| §N.3 `push_goal` | Push cho người theo dõi trận | [V1]; tải push MVP lớn nhất là gửi hàng loạt `prediction.result` (TC-NOTI-029) | 17 |

---


Phụ lục N đặt mục tiêu NFR tạm thời để thiết kế và kiểm thử có ngưỡng pass/fail, kèm mẫu suy ra load profile và baseline quan sát; mọi con số là đề xuất [ĐÃ CHỐT theo 02] theo DEC-039 (chi tiết hóa DEC-010 và HM-NFR-005), không phải số đo hay cam kết.

#### N.1. Lớp NFR cho endpoint [ĐÃ CHỐT theo 02]

§19 yêu cầu "mục tiêu API p95 theo endpoint class, không áp một con số cho mọi API" nhưng không định nghĩa lớp nào. Đo ở ingress phía server, không gồm mạng client; 429 không tính vào latency. Mỗi endpoint mới phải được gán lớp (M.11 #9). Key: `nfr.api.<lớp>.p95_ms`, `nfr.api.<lớp>.p99_ms` (vd. `nfr.api.c1_read.p95_ms`).

| Lớp | Endpoint (§18.3) | p95 | p99 |
|---|---|---|---|
| c1_read — đọc nóng | GET feed, posts/{id}, comments, fixtures, conversations, messages, notifications, /me | 300 ms | 800 ms |
| c2_write — ghi tương tác | POST posts (không media), comments, reaction, PUT prediction, POST messages, reports, block | 500 ms | 1.200 ms |
| c3_auth — xác thực | register, login, refresh, xác minh OTP (không gồm thời gian gửi SMS/email) | 800 ms | 2.000 ms |
| c4_admin | Report queue, tra cứu, cấu hình | 1.000 ms | 3.000 ms |
| ai — phần trước LLM | Quota, safety, retrieval của POST /ai/conversations/{id}/messages | 500 ms | 1.500 ms |
| ai — trọn câu trả lời | Phản hồi đầu tiên (nếu streaming) / hoàn tất | 4 s / 15 s | — |

Lý do: đọc có cache nên chặt hơn ghi; c3 nới vì Argon2id cố ý tốn CPU (§5.3); lớp ai tách phần hệ thống kiểm soát khỏi LLM, Phụ lục AI được ghi đè số của LLM.

#### N.2. Realtime, nền, khả dụng, khôi phục, client [ĐÃ CHỐT theo 02]

| Chỉ số (key) | Mục tiêu | Cách đo |
|---|---|---|
| Tin nhắn (`nfr.rt.message.p95_ms`, `.p99_ms`) | 500 ms / 1.500 ms | Server nhận `message.send` → `message.created` tới socket người nhận đang online |
| Room event (`nfr.rt.room_event.p95_ms`, AC-ROOM-04) | 2.000 ms | Event đã persist → broadcast; độ trễ của provider đo riêng (freshness) |
| Replay (`nfr.rt.replay.p95_ms`) | 2.000 ms | Tối đa `rt.replay.max_messages` tin sau reconnect |
| Kết nối WS (`nfr.rt.connect_success_pct`) | ≥ 99,5% | Handshake tới được server |
| Queue lag (`nfr.queue.lag.p95_seconds`) | 10 s | Enqueue → bắt đầu chạy |
| Push (`nfr.noti.dispatch.p95_seconds`) | 30 s | Trigger → bàn giao FCM/APNs, không gồm phân phối của nền tảng |
| Chấm điểm (`nfr.job.scoring.p95_minutes`) | 5 phút | Fixture finished → điểm hiển thị (khi scoring bật) |
| Ingestion (`nfr.ingest.persist.p95_seconds`) | 5 s | Nhận payload provider → persist |
| Khả dụng core API: auth, feed, chat REST, prediction (`nfr.availability.core_api_pct`) | 99,5% trên cửa sổ `nfr.slo.window_days` = 28 ngày; ngân sách lỗi ≈ 201 phút | Request hợp lệ không 5xx, không timeout ÷ request hợp lệ (trừ 4xx do client, 429) |
| PostgreSQL (`nfr.dr.db.rpo_minutes`, `nfr.dr.db.rto_minutes`) | RPO 5 phút, RTO 4 giờ | PITR + HA multi-AZ; diễn tập restore hằng tháng (M.5) |
| Redis | Không chứa dữ liệu bền | Mất Redis: OTP, login fail-closed; đọc vẫn chạy; chat dựa vào replay (kiểm ở P-FAILOVER) |
| Crash-free sessions | Theo M.9 (DEC-041) | Sentry release health theo nền tảng và bản |
| Cold start bản release (`nfr.mobile.cold_start_mid.p90_ms`, `nfr.mobile.cold_start_low.p90_ms`) | p90 ≤ 2,5 s máy tầm trung; ≤ 4 s máy cấu hình thấp tham chiếu (M.6 T2) | Chạm icon → khung skeleton NAV-02 |
| Trang web công khai, nếu có (`nfr.web.lcp.p75_ms`) | LCP p75 ≤ 2,5 s | RUM |

DEC-039 — chọn một bậc:

| Bậc | Nội dung | Trade-off |
|---|---|---|
| Tiết kiệm | 99,0%; RPO 15 phút; RTO 8 giờ; DB một AZ | Rẻ; chỉ hợp closed beta |
| Cân bằng (khuyến nghị) | N.1 và bảng trên | HA multi-AZ cho DB; đủ cho beta và 3 tháng đầu sau launch, nâng bậc khi có số đo |
| Chặt | 99,9%; RPO 1 phút; RTO 1 giờ; standby nóng | Thêm instance standby, cần người trực 24/7 |

Ngân sách lỗi = 1 − SLO trên cửa sổ 28 ngày; tiêu hết (`nfr.error_budget.freeze_threshold_pct` = 100) thì chỉ deploy bản sửa lỗi và bảo mật cho tới khi ngân sách hồi.

#### N.3. Mẫu load profile [ĐÃ CHỐT cho phương pháp và tham số profile; biến đầu vào do PO]

Biến đầu vào không có giá trị mặc định (§0.2 #3, PROMPT 10). ASM-035: tham số hành vi (ρ, s, L, π, α, β, k, g, q) ghi dưới dạng khoảng thấp/cơ sở/cao; lý do: chưa có dữ liệu; tác động nếu sai: capacity lệch, phát hiện ở beta; người duyệt: PO; trạng thái: chờ duyệt; thay bằng số đo sau 4 tuần beta.

| Biến | Ý nghĩa | Nguồn hoặc công thức |
|---|---|---|
| MAU_m | MAU mục tiêu ở mốc m: beta, launch, +12 tháng | PO (DEC-010) |
| ρ, s, L | DAU/MAU; phiên mỗi DAU mỗi ngày; phút mỗi phiên | ASM → analytics beta |
| π | CCU giờ cao điểm ÷ CCU trung bình ngày thường | Analytics |
| CCU_peak | MAU_m·ρ·s·L/1.440·π | — |
| α, β | Tỷ lệ MAU online khi có trận; tỷ lệ vào Match Room | ASM → đo |
| CCU_match, N_room | MAU_m·α; CCU_match·β; matchday multiplier = CCU_match/CCU_peak | — |
| k | Tin mỗi người mỗi phút trong room (slow mode là trần) | Đo |
| λ, D | Tin/giây = N_room·k/60; lượt giao/giây D = λ·N_room = N_room²·k/60 | — |
| g, Δt | Hệ số đỉnh khi có bàn thắng; độ dài đỉnh | Đo |
| Feed RPS | DAU·v·p·π/86.400 (v lượt mở feed mỗi ngày, p trang mỗi lượt) | — |
| AI rpm | DAU·q·π/1.440 (q câu hỏi mỗi DAU mỗi ngày, ≤ quota) | — |
| push_goal | Người theo dõi trận có bật thông báo ÷ cửa sổ gửi | Đo |
| h | Hệ số dự phòng | `nfr.load.headroom_factor` = 2 |

§7.3 cho mỗi trận tối đa một room chính thức, nên D tăng theo bình phương N_room: slow mode, giới hạn kích thước room hoặc chia room là đòn bẩy chính và phải được quyết trước khi chạy P-MATCH (phụ lục realtime).

| Profile | Tải | Thời lượng | Đạt khi |
|---|---|---|---|
| P-BASE | h·CCU_peak, feed RPS | 60 phút (`nfr.load.base_minutes`) | N.1, N.2 đạt; lỗi ≤ 1% (`nfr.load.error_rate_max_pct`) |
| P-MATCH | h·CCU_match, h·N_room | 30 phút trước trận + 120 phút (`nfr.load.match_minutes` = 150) | Như P-BASE, thêm room event và queue lag |
| P-SPIKE | λ·g trong Δt, cộng push_goal | 3 đỉnh (`nfr.load.spike_count`) | Về SLO trong 120 s sau mỗi đỉnh (`nfr.load.spike_recovery_seconds`) |
| P-SOAK | P-BASE | 8 giờ (`nfr.load.soak_hours`) | Bộ nhớ, kết nối, queue không tăng dần |
| P-RECONNECT | 50% kết nối WS rớt trong 30 s (`nfr.load.reconnect.drop_pct`, `.window_seconds`) | — | 0 tin mất (AC-CHAT-01); 95% client đồng bộ lại trong 60 s (`.recovered_pct`, `.recovery_seconds`) |
| P-FAILOVER | P-MATCH + DB failover, mất Redis, provider timeout, worker crash (§19.1) | — | RPO, RTO và chế độ suy giảm đúng N.2 |

SEED-LOAD (M.3): h·MAU_m người dùng; số bài, tin, fixture suy từ cùng bộ tham số.

#### N.4. Baseline quan sát [ĐÃ CHỐT]

| Thành phần | Latency | Traffic | Errors | Saturation |
|---|---|---|---|---|
| API | p50/p95/p99 theo lớp | RPS theo route | 5xx; 4xx theo `code`; 429 | CPU, event loop lag, DB pool |
| rt | Fan-out, replay | Kết nối; tin vào/ra mỗi giây | Handshake lỗi, đóng bất thường | Hàng gửi mỗi kết nối, client bị đóng do chậm |
| Worker | Lag, thời gian job | Job/phút theo queue | Job lỗi, DLQ | Độ sâu queue |
| PostgreSQL | Query p95, slow log | TPS | Deadlock, lỗi kết nối | Kết nối, pool, storage, WAL archive |
| Redis | Latency lệnh | ops/s, kênh Pub/Sub | Lỗi lệnh | Bộ nhớ, eviction |
| Ingestion | Freshness theo fixture | Payload/phút | Lỗi provider, schema lạ | Backlog |
| AI | Trước LLM, phản hồi đầu, hoàn tất | Câu hỏi/phút | Lỗi LLM, từ chối, thiếu citation | Token, chi phí mỗi ngày |
| Push | Dispatch | Gửi/phút | Lỗi FCM/APNs | Hàng đợi |
| Mobile, web | Cold start, latency phía client | Phiên | Crash-free, ANR | — |

Bộ đếm phải bằng 0: ghi audit thất bại (HM-GOV-010), chấm điểm trùng (AC-PRED-03), lệch ledger, lộ chéo cohort RDM (AC-RDM-01, V2).

Ngưỡng là config `nfr.alert.*`:

| Cảnh báo | Điều kiện | Mức |
|---|---|---|
| Đốt ngân sách lỗi nhanh | Burn rate 14,4 trên 1 giờ và 5 phút; 6 trên 6 giờ và 30 phút | Page |
| Đốt ngân sách lỗi chậm | Burn rate 1 trên 3 ngày và 6 giờ | Ticket |
| Realtime | Fan-out p95 > 2 × `nfr.rt.message.p95_ms` trong 10 phút | Page |
| DB pool | ≥ 80% trong 10 phút / ≥ 95% trong 5 phút | Ticket / page |
| Queue | Lag p95 > 60 s trong 5 phút | Page |
| DLQ ingestion, scoring, webhook | > 0 | Ticket; page khi có trận live |
| Ingestion | Freshness vượt `match.stale.live_threshold_seconds` khi trận live | Ticket |
| Bộ đếm phải bằng 0 | > 0 | Page; lộ cohort thì tự tắt `feature.rdm.enabled` |
| Chi phí AI | 80% / 100% `ops.ai.daily_cost_cap_vnd` | Ticket / page và tắt `ops.ai.llm_calls.enabled` |
| Crash-free | Dưới ngưỡng M.9 ở bản đang rollout | Dừng staged rollout |

Mỗi cảnh báo trỏ tới một runbook (PROMPT 12); người nhận page là người theo DEC-030, agent chỉ phân tích log đã che PII.
