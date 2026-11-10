# 3. Kiến trúc, contract chung, hạ tầng và vận hành

Chương này quy định những gì mọi module dùng chung: cấu trúc ứng dụng, quy ước API, lỗi, xác thực, WebSocket, sự kiện, dữ liệu dùng chung, cấu hình, hạ tầng, bảo mật nền, quan sát, NFR và chi phí. Bản đầy đủ của từng bảng nằm ở P-F, P-G, P-L, P-N1. Chương này thắng khi có chỗ lệch.

## 3.1. Kiến trúc tổng thể (DEC-029)

**Modular monolith.** Một codebase backend, một image, bốn entrypoint:

| Entrypoint | Vai trò | Scale |
| --- | --- | --- |
| `api` | REST `/api/v1`, SSE cho AI | Theo CPU và độ trễ |
| `rt` | WebSocket: chat, Match Room, fixture live, thông báo realtime | Theo số kết nối |
| `worker` | Job Procrastinate: media, chấm điểm, đồng bộ dữ liệu trận, push, xóa dữ liệu, export, embedding | Theo độ dài hàng đợi |
| `scheduler` | Lịch định kỳ (một instance, có leader lock) | 1 |

Cấu trúc thư mục `backend/app/modules/<mod>/{api, service, domain, repo}`. Import-linter cấm module này import tầng `repo` hoặc `domain` của module khác; module chỉ gọi nhau qua `service` công khai hoặc qua sự kiện miền.

| Module | Chương |
| --- | --- |
| `auth`, `profiles`, `community` (gồm `media`, `search`), `chat` (gồm `rooms`), `football`, `prediction`, `ai`, `notifications`, `moderation`, `admin`, `privacy`, `analytics` | 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21 |
| `core` (config, flag, idempotency, audit, outbox, rate limit, authz, i18n, clock) | 03 |

**Thành phần khác:**

| Thành phần | Công nghệ |
| --- | --- |
| Mobile | Flutter: Riverpod, go_router với StatefulShellRoute cho 5 tab, dio, client sinh từ OpenAPI, freezed, flutter_secure_storage, firebase_messaging, drift (cache và hàng ghi offline), gen-l10n, sentry_flutter; flavor dev/staging/prod |
| Admin web | Next.js App Router, TypeScript strict, TanStack Query, Orval (client, hook, Zod sinh từ OpenAPI; cấm `fetch` tay tới `/api`), react-hook-form |
| Trang công khai | Next.js static export |
| Dịch vụ tự host trong cluster | Text Embeddings Inference (2 container CPU: `bge-m3`, `bge-reranker-v2-m3`); ClamAV; dịch vụ NSFW (2 model ONNX trên CPU); Meta Hasher-Matcher-Actioner; Metabase; Argo CD; bộ quan sát (3.11) |

**Không dùng:** microservices, Kafka, NATS, Elasticsearch/OpenSearch, Socket.IO, Celery (HM-GOV-009).

## 3.2. Quy ước API

| Chủ đề | Quy tắc |
| --- | --- |
| Base path, version | `/api/v1`. Breaking change lên `/api/v2` chạy song song; bản cũ gửi header `Deprecation` và `Sunset`, tối thiểu 90 ngày. App dưới phiên bản tối thiểu nhận `426 APP_VERSION_UNSUPPORTED` |
| Hợp đồng | OpenAPI 3.1 ở `contracts/openapi/hangmu.v1.yaml` là nguồn sự thật. Client TS và Dart sinh tự động. Mỗi operation có `x-requirements: [HM-…]` và `x-nfr-class` |
| Tên trường | JSON `snake_case`, enum `lower_snake_case`. Client phải chịu được giá trị enum mới |
| Null | Trường trong schema luôn có mặt; `null` nghĩa là không có giá trị. Ngoại lệ: trường bị ẩn theo quyền riêng tư bị bỏ hẳn (11_PROF). PATCH dùng JSON Merge Patch (RFC 7396) |
| Thời gian | RFC 3339 UTC có `Z` và mili giây, hậu tố `_at`. Thời điểm client không bao giờ là nguồn chuẩn. Hiển thị theo `Asia/Ho_Chi_Minh` |
| Số | Điểm, số lượng là số nguyên. Cấm float cho điểm và tiền |
| ID | UUIDv7 cho mọi khóa chính (HM-API-208). Tin nhắn có thêm `seq` tăng theo hội thoại (HM-CHAT-205) |
| Danh sách | `{"data", "next_cursor", "has_more"}`. Mặc định `api.page.default_limit = 20`, tối đa `api.page.max_size = 50` (lịch sử tin nhắn và admin: 100). Vượt thì cắt, không lỗi |
| Cursor | Opaque, ký HMAC, gắn với user và bộ lọc, hết hạn sau 24 giờ; sai thì `400 CURSOR_INVALID`. Thứ tự keyset cố định theo endpoint (HM-API-209, 210) |
| Truy vết | Mọi response có `X-Request-Id`; propagate `traceparent` (OpenTelemetry) |
| Ngôn ngữ thông điệp | `message` trong lỗi chỉ dành cho log. Client ánh xạ `code` sang chuỗi tiếng Việt |

### 3.2.1. Envelope lỗi và mã lỗi chung

```json
{"error": {"code": "VALIDATION_FAILED", "message": "…", "details": {"fields": [{"field": "nickname", "code": "TOO_SHORT"}]}, "request_id": "…"}}
```

Mã lỗi là contract: chỉ thêm, không đổi tên. Mã chung (chương này sở hữu):

| HTTP | Mã | Khi nào |
| --- | --- | --- |
| 400 | `BAD_REQUEST`, `CURSOR_INVALID`, `IDEMPOTENCY_KEY_REQUIRED` | JSON hỏng; cursor sai; thiếu Idempotency-Key |
| 401 | `AUTH_REQUIRED`, `AUTH_TOKEN_EXPIRED`, `AUTH_SESSION_REVOKED`, `AUTH_REFRESH_REUSED`, `AUTH_REFRESH_INVALID` | Thông điệp chung cho người dùng |
| 403 | `FORBIDDEN`, `ACCOUNT_SUSPENDED`, `ACCOUNT_RESTRICTED`, `FEATURE_DISABLED`, `CONSENT_REQUIRED`, `SCOPE_INSUFFICIENT` | Chỉ khi người gọi đã biết tài nguyên tồn tại; không bao giờ nói là bị chặn |
| 404 | `NOT_FOUND` | Không tồn tại, đã xóa, bị ẩn, bị chặn, hoặc không có quyền biết. Không dùng 410 |
| 409 | `STATE_TRANSITION_INVALID`, `IDEMPOTENCY_IN_PROGRESS` | Xung đột trạng thái |
| 412, 428 | `PRECONDITION_FAILED`, `PRECONDITION_REQUIRED` | `If-Match` lệch hoặc thiếu |
| 413 | `PAYLOAD_TOO_LARGE` | Vượt giới hạn kích thước |
| 422 | `VALIDATION_FAILED`, `IDEMPOTENCY_KEY_REUSED`, `CONTENT_BLOCKED` | Dữ liệu sai; cùng key khác nội dung; nội dung khớp từ khóa chặn |
| 426 | `APP_VERSION_UNSUPPORTED` | App quá cũ |
| 429 | `RATE_LIMITED` | Kèm `Retry-After` |
| 5xx | `INTERNAL_ERROR`, `SERVICE_UNAVAILABLE`, `UPSTREAM_UNAVAILABLE`, `UPSTREAM_TIMEOUT`, `MAINTENANCE` | Provider dữ liệu, LLM, SMS lỗi dùng `UPSTREAM_*` |

Mã riêng của module có tiền tố module (`AUTH_`, `PROF_`/`NICKNAME_`, `COMM_`, `MEDIA_`, `CHAT_`, `ROOM_`, `MATCH_`, `PRED_`, `AI_`, `NOTI_`, `MODR_`, `PRIV_`) và được định nghĩa ở chương module. Registry đầy đủ được sinh tự động từ OpenAPI và kiểm trong CI: không trùng mã, mã nào cũng có chuỗi tiếng Việt.

### 3.2.2. Idempotency và concurrency

- **Idempotency-Key bắt buộc** cho POST tạo tài nguyên hoặc gây tác dụng ngoài (bài, bình luận, báo cáo, kháng nghị, hội thoại, câu hỏi AI, xuất dữ liệu, yêu cầu xóa, OTP) và cho `PUT /fixtures/{id}/prediction`. Tin nhắn dùng `client_message_id`, chung cho REST và WebSocket.
- **Vòng đời key:**
  - client sinh một lần cho mỗi ý định và giữ qua mọi lần retry;
  - phạm vi theo người gọi và route; giữ `api.idempotency.ttl_hours = 24` giờ;
  - lặp lại thì trả đúng response cũ kèm `Idempotent-Replayed: true`;
  - cùng key khác nội dung thì trả `422 IDEMPOTENCY_KEY_REUSED`;
  - không lưu response 401, 403, 409, 412, 429 hay 5xx, để lần retry được đánh giá lại.
- **Concurrency:** aggregate sửa được (bài, bình luận, nhóm chat, hồ sơ, cấu hình admin) trả `version` và `ETag`. PATCH bắt buộc có `If-Match`.

### 3.2.3. Rate limit

- Đếm ở Redis theo user. Chưa đăng nhập thì đếm theo IP cộng `installation_id`, không chỉ theo IP. REST và WebSocket dùng chung bucket.
- Response có header `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`.

| Lớp | Giới hạn |
| --- | --- |
| `auth` (verify OTP, refresh) | 10 lần/giờ mỗi số; 30 lần/giờ mỗi IP + thiết bị |
| `otp` (gửi) | Theo 10_AUTH |
| `write` (tạo, sửa bài và bình luận) | 10 lần/phút |
| `soc` (Like, follow, chặn, mute, membership) | `ratelimit.social_toggle.per_minute = 60` |
| `chat` (gửi tin) | 10 tin/10 giây trên mọi hội thoại; tài khoản mới (< 72 giờ) 10 tin/phút. Slow mode của Match Room tính riêng |
| `read` | 300 lần/phút |
| `search` | 30 lần/phút |
| `ai` | 5 câu/phút (ngoài quota ngày) |
| `upload` | 30 lần/giờ |
| `rep` (báo cáo, kháng nghị, export, yêu cầu xóa) | 20 lần/giờ |
| Xem hồ sơ | `sec.abuse.profile_views_per_hour = 300` |

## 3.3. Xác thực, scope và phân quyền

- Token và scope theo 10_AUTH (10.3 mục 5).
- Access token chỉ chứa `sub`, `sid`, `scope`, `aud`, `exp`, `age_band`; không chứa role.
- Staff dùng audience `admin` riêng, đăng nhập qua portal có MFA (19_ADM); quyền tra từ DB mỗi request, cache tối đa 60 giây.
- Worker gọi nội bộ bằng scope `service`.
- **Phân quyền theo đối tượng** kiểm ở tầng `service` của module, không ở router: chủ sở hữu, thành viên, quan hệ chặn, mức hiển thị, trạng thái tài khoản.
- Mọi lệnh ghi đi qua middleware chung: xác thực → scope → rate limit → idempotency → kiểm tra flag → service (authz đối tượng) → audit/outbox trong cùng transaction (HM-GOV-010).

## 3.4. Giao thức WebSocket

| Chủ đề | Quy tắc |
| --- | --- |
| Endpoint | `wss://rt.<domain>/v1` |
| Xác thực | Không đặt token trong URL. Frame đầu tiên là `auth {access_token}` trong 10 giây, nếu không thì đóng `4401`. Server gửi `auth.expiring` 60 giây trước khi token hết hạn; client gửi lại `auth` với token mới. Phiên bị thu hồi thì đóng ngay. Token `limited.*` và `pending` không mở được WebSocket |
| Envelope | `{type, v, event_id, ts, channel, seq, data}`. Server nhận version hiện tại và `v-1` |
| Heartbeat | Client ping mỗi 25 giây; im lặng quá 60 giây thì đóng `4408`. Reconnect theo backoff lũy thừa có jitter, từ 1 tới 30 giây |
| Giới hạn | Frame tối đa 16 KB; 5 kết nối mỗi user (vượt thì đóng `4409`); 50 subscription mỗi kết nối |
| Kênh | `user:{id}`, `conv:{id}`, `room:{conversation_id}` (phòng trận là một hội thoại, 13_CHAT), `fixture:{id}`. Kiểm quyền khi subscribe và khi quyền thay đổi. Mất quyền thì gửi `subscription.revoked {channel, code, reason}` (ví dụ `code = 4403`, `reason = playtime_exceeded` hoặc `guardian_disabled`, 22) và ngừng giao kênh đó |
| Replay | Subscribe kèm `last_seq` thì replay tối đa 200 tin; nhiều hơn thì client tải qua REST. Thứ tự chỉ bảo đảm trong một hội thoại hoặc phòng, theo `seq` |
| Fan-out | Mỗi node `rt` subscribe Redis Pub/Sub `rt:{channel}` cho kênh có client cục bộ; node `api`/`worker` publish sau commit. Mất gói thì client phục hồi bằng `seq`. Redis lỗi thì client poll REST mỗi 15 giây |
| Phòng trận | Tin trong `room:*` gom thành batch mỗi `rt.room.batch_interval_ms = 300` ms (một frame `room.messages` chứa nhiều tin). Số người trong phòng gửi mỗi `rt.room.presence_interval_seconds = 10` giây (chỉ số đếm) |
| Backpressure | Hàng đợi 500 frame mỗi kết nối. Phòng trận tràn thì bỏ tin cũ nhất và gửi `replay.truncated`. Kênh hội thoại tràn thì đóng kết nối để client reconnect và replay |
| Mã đóng | `4401` chưa xác thực hoặc phiên bị thu hồi; `4403` không được phép hoặc bị suspend; `4408` heartbeat; `4409` vượt số kết nối; `4429` lạm dụng rate limit; `1012` server khởi động lại (`server.draining` gửi trước 30 giây) |

Sự kiện chung từ server: `notification.created`, `counters.updated`, `account.status_changed`, `moderation.notice`, `subscription.revoked`, `replay.done`, `replay.truncated`, `server.draining`, `error`. Sự kiện riêng của chat, phòng trận và fixture định nghĩa ở 13_CHAT và 14_MATCH. Schema JSON của từng sự kiện nằm ở `contracts/ws/`.

## 3.5. Sự kiện miền, outbox, job

- **Outbox:**
  - sự kiện ghi vào `outbox_events` trong cùng transaction nghiệp vụ;
  - relay đọc bằng `FOR UPDATE SKIP LOCKED`, giao at-least-once;
  - consumer idempotent nhờ `consumer_inbox(consumer, event_id)`;
  - quá 10 lần thử thì chuyển `dead` và cảnh báo;
  - payload chỉ chứa ID và enum, không nội dung, không PII.
- **Tên sự kiện:** `<aggregate>.<past_tense>` (ví dụ `post.published`, `fixture.result_finalized`). Catalog đầy đủ ở P-G; sự kiện mới khai ở chương sở hữu.
- **Job (Procrastinate trên PostgreSQL):**
  - retry lũy thừa, tối đa 5 lần trừ khi chương ghi khác;
  - job theo fixture dùng lock `fixture:{id}` để chấm điểm tuần tự;
  - job định kỳ khai trong `scheduler`.
  - Procrastinate cần LISTEN/NOTIFY và advisory lock: kết nối thẳng tới writer hoặc qua pooler ở chế độ session, không dùng chế độ transaction.
- **Đồng hồ:** mọi code nghiệp vụ lấy thời gian qua `Clock` inject được, để test điều khiển thời gian (30_QA).

## 3.6. Dữ liệu dùng chung

**Quy ước DDL:**
- Khóa chính UUIDv7. Thời điểm là `timestamptz` UTC; chỉ ngày sinh dùng `date`.
- Trạng thái và loại dùng `text` kèm CHECK, không dùng enum của PostgreSQL.
- Điểm và số lượng dùng `integer`/`bigint`.
- Khóa ngoại mặc định `ON DELETE RESTRICT`; không xóa cứng `users`. Bản ghi bằng chứng (kiểm duyệt, audit, ledger) tham chiếu đa hình, không có FK, có chủ đích.
- Aggregate sửa được có cột `version`. Bộ đếm cập nhật trong cùng transaction.
- "Một bản ghi đang hiệu lực" dùng partial unique index.
- Ledger và audit chỉ thêm: REVOKE UPDATE/DELETE và trigger từ chối sửa.

**Bảng dùng chung** (DDL ở P-G):

| Bảng | Mục đích |
| --- | --- |
| `outbox_events`, `consumer_inbox` | Sự kiện miền |
| `idempotency_keys` | `(scope_user_id, route, key)` → hash request, response, `expires_at` |
| `audit_logs`, `audit_seals` | Audit cho hành động đặc quyền, bảo mật, đổi quyền, điểm và chuyển trạng thái có tác dụng phụ. Mỗi dòng có `row_hash`; job niêm phong theo giờ ghi gốc băm vào object storage có Object Lock. Việc đọc audit cũng bị audit |
| `config_entries`, `config_changes`, `feature_flags`, `approvals` | Cấu hình và flag (3.7) |

**Schema:**

| Schema | Nội dung |
| --- | --- |
| `public` | Dữ liệu sản phẩm |
| `legal` | Kho pháp lý (20_PRIV), chỉ role compliance đọc được |
| `analytics` | 21_ANL |
| `kb` | Kho tri thức và vector của AI (16_AI). Có thể đặt trên PostgreSQL riêng khi managed DB không có pgvector (DEC-023) |

**Cache:**
- Không bao giờ cache: token, OTP, nội dung tin nhắn, kết quả phân quyền cá nhân trong CDN.
- Cache được phép (có TTL và invalidation theo sự kiện): phiên, quyền staff, quan hệ chặn, hồ sơ công khai, fixture, leaderboard, cấu hình.

**Migration expand-contract:**
- Migration tương thích với code đang chạy; backfill theo lô.
- `lock_timeout = 5s`; dùng `CREATE INDEX CONCURRENTLY`; ràng buộc mới tạo `NOT VALID` rồi `VALIDATE`.
- Có cả up và down. Bước phá hủy chỉ chạy sau backup. Production không chạy downgrade.

## 3.7. Cấu hình và feature flag

- **Registry:**
  - mọi tham số và flag khai một lần ở `docs/config/registry.yaml` (40_Phu_luc_Cau_hinh): key, kiểu, giá trị theo môi trường, khoảng cho phép, chương sở hữu, DEC, fail-safe;
  - bảng `config_entries` lưu giá trị đang chạy;
  - admin sửa qua ADM-08: có audit, và cần người thứ hai duyệt với key thuộc nhóm an toàn, pháp lý, chi phí, AI;
  - CI kiểm tra code không hard-code giá trị đã có key (semgrep).
- **Flag:**
  - server quyết định: API của tính năng đang tắt trả `403 FEATURE_DISABLED`; flag ở client chỉ ẩn UI;
  - client nhận cấu hình đã đánh giá qua `GET /config`;
  - mất nguồn cấu hình quá 5 phút thì flag về giá trị fail-safe.

| Flag | Production lúc khởi tạo | Staging | Điều kiện bật production |
| --- | --- | --- | --- |
| `feature.pred.enabled` (gồm dự đoán và leaderboard) | OFF | ON | Điều khoản API miễn phí (X-07); Giấy chứng nhận G2 và Giấy xác nhận thông báo phát hành (X-03); Match Center chạy ổn định |
| `match.settle.auto_enabled` (14_MATCH) | false | false | Cố định false ở MVP (APR-002): mọi kết quả cuối do admin xác nhận ở ADM-11 |
| `minr.ai.enabled_for_minors` (22) | false | true | X-17 (điều kiện của Anthropic cho người dùng dưới 18 tuổi) |
| `feature.ai.enabled` | OFF | ON, quota thấp | Đạt eval gate DEC-038; có trần chi phí; X-06 |
| `feature.room.enabled` | OFF | ON | Có lịch trực moderator (DEC-021); X-04 trước 1.0 |
| `feature.comm.media_image.enabled` | OFF | ON | X-08 (nguồn hash CSAM và quy trình S0) |
| `feature.srch.enabled` | ON | ON | — |
| `ai.tools.match_center.enabled` | OFF | ON | X-07 cho phép dùng dữ liệu trong AI |
| `legal.revenue_features.enabled` | OFF | OFF | Giấy phép mạng xã hội. Không có tính năng doanh thu ở MVP |
| `feature.chat.read_receipts.enabled`, `.typing.enabled`, `.presence.enabled` | OFF | OFF | [V1] |
| Kill switch: `ops.chat.send.enabled` (03), `ops.media.upload.enabled` (12), `ops.match.ingestion.enabled` (03), `ops.noti.push.enabled` (17), `ops.ai.llm_calls.enabled` (16) | true (đang chạy) | true | Đặt false khi có sự cố hoặc chạm trần chi phí; có audit |

Tính năng V1/V2 không có flag và không có code (HM-LEGAL-013).

## 3.8. Upload

Giao thức chung cho mọi module:
1. `POST /media/uploads {purpose, mime, size}`. Server trả presigned PUT, ký cả `Content-Type` và `Content-Length`, hạn `upload.presign_ttl_seconds = 900`.
2. Client tải lên bucket cách ly. Key là `quarantine/{media_id}`, không chứa user hay nickname.
3. `POST /media/{id}/complete`.
4. Pipeline xử lý (12_COMM) chạy.
5. Gắn media vào bài hoặc avatar bằng `media_ids`.

Media mồ côi bị dọn sau 24 giờ. Nội dung bị gỡ thì purge CDN trong 15 phút.

## 3.9. Hạ tầng (DEC-023)

| Thành phần | Dịch vụ (FPT Cloud, region HAN) |
| --- | --- |
| Container | Kubernetes managed (M-FKE). Node pool `app` (api, rt, worker, scheduler), `svc` (TEI, ClamAV, NSFW, HMA, Metabase, quan sát) |
| PostgreSQL | PostgreSQL 17 HA (Patroni 3 node), PITR ≥ 7 ngày (mục tiêu `ops.backup.pitr_days = 14`); extension `vector` ≥ 0.8, `unaccent`, `pg_trgm`, `pgcrypto`, `pg_stat_statements` |
| Redis | Redis 7.2 HA (cache, rate limit, Pub/Sub) |
| Object storage | S3-compatible: bucket `quarantine` (không public, vòng đời 24 giờ), `media` (qua CDN), `exports` (mã hóa, hết hạn), `backups` (sao sang SGN, versioning hoặc Object Lock), `audit-seals` (Object Lock) |
| CDN | CDN có POP tại Việt Nam, chỉ phục vụ media đã duyệt, URL ký với nội dung bị giới hạn |
| Load balancer | LB L4 trỏ vào ingress-nginx trong cluster. Timeout kết nối ≥ 3.600 giây cho WebSocket |
| Secrets | FPT Key Vault. App đọc qua External Secrets |
| Registry | FPT Container Registry, robot account chỉ có quyền push, image được quét |
| DNS, domain | Tên miền `.vn` chính (DEC-022); `api.`, `rt.`, `admin.`, `media.`, trang công khai ở apex |

**PoC trước khi ký (X-10):** 7 tiêu chí ở DEC-023. Phương án dự phòng: CMC Cloud, rồi GreenNode. Code chỉ dùng giao thức chuẩn (PostgreSQL, S3 API, Kubernetes, Redis) để đổi nhà cung cấp không phải sửa code.

**Môi trường:**

| Môi trường | Dữ liệu | Ghi chú |
| --- | --- | --- |
| local | Seed tổng hợp | `docker compose`: postgres+pgvector, redis, minio, mock-football, mock-llm, test-sinks (SMS, push), clamav, tei (tùy chọn) |
| preview (theo PR) | Seed demo | Tự hủy sau 72 giờ |
| staging | Chỉ dữ liệu tổng hợp | Cấu hình giống production, flag bật để test. Không có dữ liệu người dùng thật |
| production | Dữ liệu thật | Chỉ deploy qua bước duyệt của Tech Lead |

**IaC:** OpenTofu, provider `fpt-corp/fptcloud`.
- Module: `network`, `k8s`, `postgres`, `redis`, `storage`, `cdn`, `registry`, `secrets`.
- State lưu ở bucket trong nước, có versioning.
- Policy chặn mọi zone hoặc region ngoài Việt Nam.
- Chạy trên runner tự host tại Việt Nam bằng service account riêng, giới hạn IP.

**CI/CD** (GitHub Actions; quy tắc người duyệt theo DEC-030):

| Giai đoạn | Kiểm tra |
| --- | --- |
| PR | Lint, format, type (ruff, mypy strict; ESLint, tsc; dart format, flutter analyze); unit; integration; contract (client sinh lại không lệch, so OpenAPI với main); migration một head, chạy được trên DB rỗng và DB có seed; mọi `x-requirements` có trong Register; mọi key có trong registry; `docs/spec` không đổi; quét license (chặn AGPL, GPL, SSPL khi chưa có ADR); SBOM; gitleaks; eval AI smoke 50 câu khi PR chạm AI |
| main | Build một lần, ký image (cosign), đẩy registry bằng robot account. Argo CD đồng bộ staging, chạy smoke; smoke lỗi thì tự rollback |
| Nightly | Full e2e, DAST, k6 smoke, full eval AI, build mobile lane internal |
| Release | Promote cùng digest lên production qua Argo CD sau khi Tech Lead duyệt; smoke sau deploy |
| Mobile | Ba lane: internal (tự động), beta (TestFlight external, Play closed testing), production (staged rollout). Khóa ký và tài khoản developer đứng tên pháp nhân |

**Rollback:**
- tắt flag trước;
- backend và web deploy lại digest trước, trong vòng 15 phút;
- DB sửa bằng migration tiến;
- mobile dừng staged rollout hoặc ép cập nhật (`GET /app/version-policy`).

**Backup và DR (DEC-039):**
- PITR trên cluster chính.
- `pg_dump` logic hằng ngày sang bucket SGN có Object Lock, giữ `ops.backup.snapshot_retention_days = 35`.
- Diễn tập restore hằng tháng: RPO 5 phút, RTO 4 giờ.
- Restore phải phát lại `deletion_log` (20_PRIV) trước khi mở dịch vụ.

## 3.10. Bảo mật nền

| Chủ đề | Quy định |
| --- | --- |
| Chuẩn | OWASP ASVS 4.0 mức 2 cho API, admin web và mobile; MASVS-L1 cho mobile |
| Truyền tải | TLS 1.2+ (ưu tiên 1.3), HSTS. Mobile không pin chứng chỉ ở MVP (tránh khóa người dùng khi xoay chứng chỉ) |
| Lưu trữ | Mã hóa at rest ở DB và object storage. Mã hóa cấp trường cho họ tên, ngày sinh, số điện thoại trong kho pháp lý, bằng khóa trong Key Vault, xoay vòng hằng năm |
| Secret | Chỉ ở Key Vault. `.env.example` không chứa secret thật. Không log token, OTP, số điện thoại thô |
| UGC | Lưu thô, hiển thị dạng text (không HTML hay Markdown). Link và mention dựng từ entity tách ở server, chỉ `http`/`https`. Không WebView cho UGC. Admin web có CSP nonce, `object-src 'none'`, `frame-ancestors 'none'` |
| Admin | MFA bằng WebAuthn; RBAC; break-glass có giám sát; mọi thao tác có audit (19_ADM) |
| Phụ thuộc | Lockfile bắt buộc; Dependabot hoặc Renovate; chặn license copyleft khi chưa có ADR |
| Mobile (DEC-044) | Secure storage; obfuscate bản release; App Attest và Play Integrity chỉ làm tín hiệu rủi ro; không chặn cứng máy root hay jailbreak; không log dữ liệu cá nhân |
| Kiểm thử | SAST (semgrep, bandit), DAST nightly (ZAP), secret scanning, pentest bên thứ ba trước 1.0 |
| Threat model | Theo từng module ở P-J (chiếm tài khoản, dò tài khoản, IDOR, spam, scraping, tài khoản giả, gian lận dự đoán, prompt injection, lạm dụng media) |

## 3.11. Quan sát

- **Pipeline:** OpenTelemetry SDK → OTel Collector (scrub PII) → Prometheus (metric), Loki (log), Tempo (trace), Grafana. Toàn bộ tự host trong cluster tại Việt Nam.
- **Log:** JSON có `request_id` và `trace_id`.
- **Lỗi ứng dụng:** Sentry SaaS cho mobile, web và backend, có scrub PII; user ID gửi đi dạng hash (sổ nhà cung cấp, 20_PRIV).
- **Bốn tín hiệu cho mỗi thành phần:** latency, traffic, lỗi, bão hòa.
- **Bộ đếm luôn phải bằng 0:** ghi audit thất bại, chấm điểm trùng, lệch ledger, sự kiện analytics không có đồng ý.
- **Cảnh báo:**
  - burn rate ngân sách lỗi (page khi gấp `nfr.alert.burn_rate.page_fast = 14.4` lần trong 1 giờ);
  - realtime chậm gấp đôi mục tiêu;
  - DB pool ≥ `nfr.alert.db_pool.page_pct = 95`%;
  - queue lag > `nfr.alert.queue_lag.page_seconds = 60` giây;
  - DLQ > 0;
  - dữ liệu trận cũ quá ngưỡng (14_MATCH);
  - lưu lượng SMS bất thường (10_AUTH);
  - chi phí ở mốc 50/80/100% trần (3.13).
- **Runbook:** mỗi cảnh báo trỏ tới một runbook ở `docs/runbooks/`. Runbook bắt buộc trước beta: sự cố DB, mất Redis, provider dữ liệu lỗi, LLM lỗi hoặc vượt trần, SMS lỗi, S0/CSAM, yêu cầu khẩn của cơ quan có thẩm quyền (6 giờ/3 giờ), vi phạm dữ liệu cá nhân (72 giờ), restore từ backup.

## 3.12. NFR, tải và load test

**Lớp NFR cho endpoint** (đo ở ingress phía server). Mỗi operation khai `x-nfr-class`.

| Lớp | Endpoint | p95 | p99 |
| --- | --- | --- | --- |
| c1 đọc nóng | Feed, bài, bình luận, fixture, hội thoại, tin nhắn, thông báo, `/me` | 300 ms | 800 ms |
| c2 ghi tương tác | Tạo bài (không media), bình luận, Like, dự đoán, tin nhắn, báo cáo, chặn | 500 ms | 1.200 ms |
| c3 xác thực | OTP verify, refresh (không gồm thời gian gửi SMS) | 800 ms | 2.000 ms |
| c4 admin | Hàng đợi, tra cứu, cấu hình | 1.000 ms | 3.000 ms |
| AI trước LLM | Quota, kiểm tra an toàn, truy hồi | 500 ms | 1.500 ms |
| AI trọn câu | Token đầu tiên / hoàn tất | 4 s / 15 s | — |

**Realtime và khả dụng (DEC-039):**

| Chỉ số | Mục tiêu |
| --- | --- |
| Tin nhắn từ lúc server nhận tới socket người nhận đang online | p95 500 ms, p99 1,5 s |
| Tin phòng trận đã lưu tới lúc broadcast; replay sau reconnect | p95 2 s; p95 2 s |
| Kết nối WebSocket thành công | ≥ 99,5% |
| Queue lag; push tới FCM/APNs; chấm điểm sau khi kết quả được chốt | p95 10 s; p95 30 s; p95 5 phút |
| Khả dụng API lõi | 99,5% trên cửa sổ 28 ngày. Hết ngân sách lỗi thì chỉ deploy bản sửa lỗi và bảo mật |
| PostgreSQL | RPO 5 phút, RTO 4 giờ |
| Mobile cold start bản release | p90 ≤ 2,5 s máy tầm trung; ≤ 4 s máy cấu hình thấp tham chiếu |

**Load test (k6, ở mức 2× mục tiêu bản 1.0 của DEC-010):**

| Profile | Tải | Đạt khi |
| --- | --- | --- |
| P-BASE | 8.000 CCU trong 60 phút, hành vi trộn: đọc feed 60%, ghi 10%, chat 20%, AI 2%, khác 8% | Lớp c1–c3 đạt; lỗi ≤ 1% |
| P-MATCH | 8.000 CCU, trong đó 6.000 trong một phòng trận, 150 phút, phòng ở mức trần 20 tin/giây | Thêm: broadcast phòng p95 ≤ 2 s; queue lag đạt |
| P-SPIKE | Bàn thắng: 3 đỉnh, mỗi đỉnh 3× lượng đọc fixture và 5.000 push trong 60 giây | Về lại mục tiêu trong 120 giây |
| P-SOAK | P-BASE trong 8 giờ | Bộ nhớ, số kết nối, hàng đợi không tăng dần |
| P-RECONNECT | 50% kết nối rớt trong 30 giây | Không mất tin; 95% client đồng bộ lại trong 60 giây |
| P-FAILOVER | P-MATCH cộng DB failover, mất Redis, provider timeout, worker crash | RPO/RTO đúng; chế độ suy giảm hoạt động |

Phép tính phòng trận:
- 6.000 người, mỗi frame batch 300 ms, nên khoảng 20.000 frame/giây gửi đi (6.000 × 3,3).
- Năng lực `rt` cần đạt: ≥ 10.000 kết nối và ≥ 25.000 frame/giây trên 3 pod.
- Vượt quá thì chia phòng: CR ở V1.

## 3.13. Chi phí và trần (DEC-040)

Ước tính hằng tháng (giá tham khảo 11/2026, chưa VAT):

| Hạng mục | Closed beta | Bản 1.0 |
| --- | --- | --- |
| Cloud (cluster 3–5 node, PostgreSQL HA, Redis, storage, CDN, LB, backup) | 15–27 triệu VND | 30–50 triệu VND |
| LLM (`claude-opus-5-5` mặc định; xem 2.5) | ≈ 580 USD | ≈ 11.600 USD |
| SMS OTP | 0,7–3,7 triệu VND | 14–58 triệu VND |
| Dữ liệu bóng đá (gói miễn phí football-data.org và API-Football, APR-002) | 0 | 0 |
| Sentry, domain, khác | ≈ 2 triệu VND | ≈ 5 triệu VND |

**Trần khởi tạo:**

| Key | Closed beta | Ghi chú |
| --- | --- | --- |
| `ops.cost.monthly_budget_vnd` | 40.000.000 | Chạm 100%: cảnh báo PO và Tech Lead; không tự tắt dịch vụ lõi |
| `ops.ai.daily_cost_cap_vnd` | 780.000 (≈ 30 USD) | Chạm 100%: `ops.ai.llm_calls.enabled = false`, AI hiện thông báo bảo trì tới 00:00 (16 §16.3.15) |
| `ops.ai.monthly_cost_cap_vnd` (mới) | 23.400.000 (≈ 900 USD) | Như trên, tới đầu tháng sau |
| `ops.sms.monthly_cost_cap_vnd` (mới) | 5.000.000 | Chạm 100%: chỉ còn đăng nhập cho tài khoản đã có; đăng ký mới tạm dừng |
| `ops.cost.alert_thresholds_pct` | 50, 80, 100 | — |
| `ops.cost.usd_vnd_rate` (mới) | 26.000 | Tỷ giá quy đổi chi phí vendor tính bằng USD; Finance cập nhật hằng tháng |

PO cập nhật trần trước bản 1.0. Đổi trần cần duyệt hai người (3.7).

## 3.14. Acceptance criteria và test case của nền tảng

| AC | Given / When / Then |
| --- | --- |
| AC-API-11 | Given một POST có Idempotency-Key gửi 3 lần (lần 2 khi lần 1 chưa xong), Then lần 2 nhận `409 IDEMPOTENCY_IN_PROGRESS`; lần 3 nhận đúng response lần 1 kèm `Idempotent-Replayed: true`; chỉ có một tài nguyên được tạo |
| AC-API-12 | Given hai PATCH cùng `If-Match`, Then một thành công, một nhận `412 PRECONDITION_FAILED` |
| AC-API-13 | Given feed có bài mới chèn vào giữa lúc cuộn, Then trang sau không trả trùng và không sót bài (keyset) |
| AC-RT-11 | Given client mất kết nối khi đang ở seq 120 và trong lúc đó có 150 tin mới, When reconnect và subscribe với `last_seq = 120`, Then nhận đủ 150 tin theo thứ tự rồi `replay.done` |
| AC-RT-12 | Given user bị xóa khỏi nhóm khi đang subscribe `conv:{id}`, Then nhận `subscription.revoked` và không còn nhận tin của nhóm trong ≤ 1 giây |
| AC-RT-13 | Given phiên bị thu hồi, Then mọi kết nối WebSocket của phiên đóng mã 4401 trong ≤ 60 giây |
| AC-OPS-11 | Given mất nguồn cấu hình quá 5 phút, Then mọi flag về fail-safe; API của tính năng tắt trả `FEATURE_DISABLED` |
| AC-OPS-12 | Given chi phí LLM trong ngày chạm `ops.ai.daily_cost_cap_vnd`, Then AI tự tắt; người dùng thấy thông báo bảo trì; có audit và cảnh báo |
| AC-OPS-13 | Diễn tập restore: khôi phục về T−5 phút trong ≤ 4 giờ; `deletion_log` được phát lại |
| AC-NFR-11 | P-BASE và P-MATCH đạt mọi ngưỡng ở 3.12 trên staging cấu hình như production |

| TC | Kiểm tra |
| --- | --- |
| TC-API-001 | Mọi operation trong OpenAPI có `x-requirements` và `x-nfr-class` (CI) |
| TC-API-002 | Mọi mã lỗi trong OpenAPI có chuỗi tiếng Việt trong bảng chuỗi (CI) |
| TC-API-003 | Cursor bị sửa một byte → `CURSOR_INVALID` |
| TC-RT-001 | Frame 17 KB → đóng kết nối; kết nối thứ 6 của cùng user → đóng `4409` |
| TC-RT-002 | Token trong query string bị từ chối |
| TC-OPS-001 | OpenTofu plan với region JPN01 → policy fail |
| TC-OPS-002 | Image không ký → Argo CD từ chối đồng bộ |
| TC-SEC-001 | Log mẫu sau e2e không chứa số điện thoại, OTP, token (scanner) |

## 3.15. Ghi đè phụ lục

| Phụ lục | Mục | Bị thay thế | Quy định v3.0 |
| --- | --- | --- | --- |
| P-L | L.1, L.3 | Bảng phương án stack và cloud | Stack theo DEC-029; FPT Cloud theo DEC-023 |
| P-L | L.6 | "CI lấy secret bằng OIDC" | Cloud trong nước không có OIDC cho GitHub Actions: robot account cho registry, Argo CD kéo về, OpenTofu chạy trên runner tự host |
| P-L | L.7 | Bảng flag có Red Devils Match, MU Coin, subscription; dự đoán OFF chờ DEC | V1/V2 không có flag; bảng flag ở 3.7 |
| P-L | L.8 | Fail-safe cho "miền chưa quyết" | Mọi miền đã quyết (02); giữ fail-safe khi mất nguồn cấu hình |
| P-F | F.3 | `AUTH_OTP_INVALID` dùng chung cho mọi lỗi OTP | Thêm `AUTH_OTP_LOCKED`, `AUTH_OTP_RESEND_TOO_SOON` (10_AUTH) |
| P-F | F.5 | Token không chứa tuổi | Token chứa `age_band` (chỉ `18_plus`) |
| P-F | F.8 | Không có batch cho phòng trận | Batch `rt.room.batch_interval_ms = 300` |
| P-N1 | N.2 | DEC-039 có 3 bậc | Chốt bậc Cân bằng |
| P-N1 | N.3 | "MAU mục tiêu do PO đưa ra, không có giá trị mặc định" | Theo DEC-010 và profile ở 3.12 |
| P-G | G.6 | Không cache dữ liệu Red Devils Match | Không áp dụng ở MVP |
| §18.1 (v2.0) | | "Stack đề xuất" | Đã chốt (DEC-029) |
