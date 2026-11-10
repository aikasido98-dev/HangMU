# P-L · Phụ lục L — Baseline kỹ thuật, môi trường dev, CI/CD, feature flag

> Phụ lục chi tiết P-L của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| L.1, L.3 | Bảng phương án stack và cloud | Stack theo DEC-029; FPT Cloud theo DEC-023 | 03 |
| L.6 | "CI lấy secret bằng OIDC" | Cloud trong nước không có OIDC cho GitHub Actions: robot account cho registry, Argo CD kéo về, OpenTofu chạy trên runner tự host | 03 |
| L.7 | Bảng flag có Red Devils Match, MU Coin, subscription; dự đoán OFF chờ DEC | V1/V2 không có flag; bảng flag ở 3.7 | 03 |
| L.8 | Fail-safe cho "miền chưa quyết" | Mọi miền đã quyết (02); giữ fail-safe khi mất nguồn cấu hình | 03 |
| L.6 `feature.comm.media_image.enabled` | Loại release, điều kiện "quét upload pass" | Loại gate; điều kiện X-08 (nguồn hash đã xác thực + luật sư duyệt S0) và kiểm tra runtime R20 | 12 |
| Bảng flag `feature.chat.{read_receipts,typing,presence,media}.enabled` | Flag V1 | Bỏ | 13 |
| §L.4 (bảng công cụ, biến môi trường) | `FOOTBALL_PROVIDER`, `FOOTBALL_API_BASE_URL`, `FOOTBALL_API_KEY`; mock-football SCN-01…12 | `FOOTBALL_DATA_TOKEN`, `API_FOOTBALL_KEY`; không Sportmonks; mock-football theo 14.3.12 kèm payload ghi sẵn | 14 |
| L.6 dòng `feature.pred.entry.enabled`, `feature.pred.scoring.enabled`, `feature.pred.leaderboard.enabled` | Flag gate với bảng TEST_ONLY | Theo dòng P-B ở trên; staging dùng luật v1 thật, không cần TEST_ONLY | 15 |
| L.7 ví dụ registry và bảng fail-safe dòng "Deadline, scoring, tie-break (DEC-002)" | Giá trị production `null`, fail-safe "không nhận prediction" | DEC-002, DEC-026 đã chốt; giá trị production theo 15.9; fail-safe pháp lý là `feature.pred.enabled = false` (X-03) | 15 |
| Bảng flag (`feature.ai.enabled`, `ops.ai.llm_calls.enabled`) | Điều kiện bật chung; kill switch chỉ tắt | Gate 5 điều kiện ở 16.10; kill switch tự bật lại 00:00 khi tắt do trần ngày, tắt tay chỉ bật tay; thêm `minr.ai.enabled_for_minors = false` tới khi đủ gate M10 (22) | 16 |
| L.6 bảng phương án feature flag A/B/C | Ba phương án | Tự xây trong PostgreSQL, sửa qua ADM-08 với approval và audit của 19_ADM | 19 |
| L.7 registry mẫu | `label: CẦN PHÊ DUYỆT`, `default.production: null` (chưa quyết), `change_approval: dual` cho mọi key cần duyệt | Không còn giá trị `null` hay nhãn chờ duyệt; `change_approval` và `group` theo C2–C3 | 19 |

---


Phụ lục L chốt nền kỹ thuật để AI agent dựng Hang MU nhất quán: trạng thái stack, ADR nền, quy ước repo, môi trường local, CI/CD, feature flag và cách đưa quyết định chưa chốt vào code mà không chốt thay PO.

#### L.1. Trạng thái stack — [ĐÃ CHỐT theo 02] DEC-029

§18.1 ghi "Stack đề xuất" (ĐÃ CHỐT theo A.2), nhưng PROMPT 03 ("trên Python FastAPI + PostgreSQL + Redis theo modular monolith"), PROMPT 05 (Next.js + TypeScript) và PROMPT 06 (Flutter) viết như đã chốt (Phụ lục A (danh sách sửa lỗi) #10). Hàng queue chỉ ghi "Redis; worker queue phù hợp", còn PROMPT 06 để mỗi phiên "state management chọn một phương án", nên hai agent có thể chọn hai thư viện khác nhau.

| Phương án | Trade-off |
|---|---|
| A (khuyến nghị): chốt §18.1 kèm các ADR ở L.2 | Khớp 15 prompt; Python mạnh cho RAG và eval (PROMPT 07); ba ngôn ngữ Python, TypeScript, Dart |
| B: TypeScript toàn bộ (backend Node, mobile React Native) | Một ngôn ngữ, chung type; viết lại PROMPT 03, 05, 06; công cụ AI/eval kém Python |
| C: giữ backend và web, mobile React Native | Chung React với web; mất lý do "UI nhất quán" của §18.1; viết lại PROMPT 06 |

NON-BLOCKER: agent dùng A làm baseline (§0.1) nhưng chỉ scaffold repo sau APR ở G0, vì đổi stack sau đó phải viết lại.

#### L.2. ADR nền [ĐÃ CHỐT; Tech Lead duyệt theo A.7.6]

ADR ở `docs/adr/ADR-NNN-<slug>.md`: Bối cảnh (§, HM, DEC) · Quyết định · Phương án loại và lý do · Hệ quả · Điều kiện xem xét lại · Trạng thái (Proposed → Accepted kèm APR → Superseded-by). Phiên bản: pin bản stable mới nhất tại kickoff P1, ghi trong ADR-001; lockfile bắt buộc (`uv.lock`, `pnpm-lock.yaml`, `pubspec.lock`); nâng major bằng ADR mới; Renovate mở PR cập nhật, không tự merge. Mốc tối thiểu chắc chắn: Pydantic v2, SQLAlchemy 2.x, Dart 3.

| ADR | Quyết định | Lý do; phương án loại | Xem xét lại khi |
|---|---|---|---|
| 001 Toolchain | Python, Node LTS, Flutter stable qua FVM, PostgreSQL major mà dịch vụ managed (DEC-023) hỗ trợ kèm pgvector; uv, pnpm | Build tái lập; agent không dùng API lỗi thời | Mỗi quý hoặc có CVE |
| 002 Repo | Monorepo (L.3) | Một PR đổi được contract, server, client | — |
| 003 Backend | FastAPI + Pydantic v2; modular monolith `app/modules/<mod>/{api,service,domain,repo}`, import-linter chặn import chéo ngoài `service`; một image, bốn entrypoint `api`, `rt`, `worker`, `scheduler` | HM-GOV-009, HM-NFR-001: scale từng vai mà không tách service | Có số đo theo HM-NFR-003 |
| 004 Dữ liệu | PostgreSQL + pgvector; SQLAlchemy 2 async, driver psycopg 3; Alembic, autogenerate chỉ là nháp; pooler managed hoặc PgBouncer | Một nguồn sự thật (§17), typed, migration có version | — |
| 005 Task queue | Procrastinate (queue trên PostgreSQL) + outbox relay đọc `outbox_events` bằng `FOR UPDATE SKIP LOCKED` | Job bền trong DB đã có PITR; retry exponential backoff; periodic task cho ingestion; lock theo khóa để chấm điểm tuần tự từng fixture; job lỗi truy vấn bằng SQL làm DLQ (§8.2); asyncio native; không thêm hệ thống có trạng thái. Loại Celery (sync-first, phải bắc cầu sang async), arq/Taskiq (độ bền phụ thuộc Redis đang làm cache), Kafka/NATS (HM-NFR-003) | Queue lag vượt N.2 ở P-MATCH vì tải DB: tách queue push sang Redis bằng ADR mới |
| 006 Realtime | WebSocket của FastAPI/Starlette trong tiến trình `rt`; persist rồi publish (§7.4) lên Redis Pub/Sub theo kênh conversation/room; instance chỉ subscribe kênh của kết nối nó giữ; hàng gửi mỗi kết nối có giới hạn, client chậm bị đóng để reconnect | Pub/Sub có thể rơi tin nhưng không mất dữ liệu vì client replay theo `seq` (F.2, AC-CHAT-01); không cần sticky session. Loại cho MVP: Socket.IO (giao thức riêng), Centrifugo (thêm thành phần), pub/sub SaaS (dữ liệu ra nước ngoài) | P-MATCH hoặc P-SPIKE không đạt `nfr.rt.message.p95_ms`: đánh giá Centrifugo |
| 007 Web | Next.js App Router; TypeScript `strict` + `noUncheckedIndexedAccess`; Server Components cho trang công khai, pháp lý; admin dùng TanStack Query (cursor `useInfiniteQuery`, optimistic có rollback, §4.2); Orval sinh client, hook, Zod schema từ OpenAPI, cấm fetch tay tới `/api`; react-hook-form; next-intl; token không lưu localStorage (chi tiết ở Phụ lục bảo mật) | §18.2 "frontend sinh client từ schema đã duyệt"; validation một nguồn | Phạm vi web theo DEC-014 |
| 008 Mobile | Flutter; feature-first `lib/features/<mod>/{presentation,domain,data}`; Riverpod (riverpod_generator, riverpod_lint); go_router (`StatefulShellRoute` cho 5 tab §3.1, redirect guard, deep link); dio + client sinh bằng openapi-generator `dart-dio`, interceptor refresh single-flight, `Idempotency-Key`, `traceparent`; freezed + json_serializable qua build_runner; flutter_secure_storage giữ refresh token, access token chỉ trong bộ nhớ; firebase_messaging; drift cho cache và hàng ghi offline (E.9.8); cached_network_image; gen-l10n; sentry_flutter; flavor dev/staging/prod qua `--dart-define-from-file`; test theo M.5 | Riverpod gộp DI và state, override provider trong test, `AsyncValue` khớp loading/error/data của §4.2, ít boilerplate phải review. Loại Bloc (dài, tăng lượng code AI sinh), Provider (cũ), GetX (state toàn cục, khó test); lint cấm `StateNotifierProvider`, `ChangeNotifierProvider` để agent không trộn cú pháp cũ | — |
| 009 Hạ tầng | Docker multi-stage, non-root, deploy theo digest; OpenTofu (HCL tương thích Terraform, giấy phép MPL); managed PostgreSQL (PITR, HA theo N.2), Redis hoặc Valkey managed, object storage S3 API + CDN, URL ký có hạn (§20); secrets manager và KMS của cloud (thiếu thì Vault hoặc Infisical); dịch vụ container managed hỗ trợ WebSocket dài; không tự vận hành Kubernetes ở bậc S1 | HM-NFR-001, HM-GOV-009; chỉ dùng giao thức chuẩn (Postgres wire, S3, Redis, OCI, OTLP) để đổi cloud ít tốn | DEC-023 |
| 010 Observability | OTel SDK → Collector → Prometheus, Tempo, Loki, Grafana; Sentry cho backend, web, mobile; log JSON có `request_id` (§18.2), `trace_id`; scrub PII, token ở SDK và Collector (§20) | §18.1; tín hiệu theo N.4 | SaaS hay self-host theo DEC-023 |
| 011 Flag, config | Tự xây tối giản (L.6, L.7) | Approval, audit dùng chung ADM (§16.2) | Cần A/B testing |
| 012 CI/CD | GitHub Actions (ASM-032), L.5 | — | — |

ADR thuộc phụ lục khác: LLM gateway và provider (Phụ lục AI); token, khóa ký (Phụ lục bảo mật); adapter provider bóng đá (DEC-003); analytics (DEC-012); search MVP bằng PostgreSQL FTS + `unaccent` + `pg_trgm`, không thêm OpenSearch khi chưa có số đo (A.5 #13, HM-GOV-009).

##### L.2.1. Cloud và region — [ĐÃ CHỐT theo 02] DEC-023, BLOCKER

Spec không nêu cloud hay vùng lưu trữ, chỉ ghi "PostgreSQL managed" (§17.2). K-VN-03 dẫn NĐ 147 về lưu dữ liệu "tại hệ thống máy chủ có địa chỉ IP ở Việt Nam"; nghĩa vụ này có áp dụng cho Hang MU hay không cần luật sư xác nhận.

| Phương án | Trade-off |
|---|---|
| A: hyperscaler, region gần Việt Nam | Dịch vụ managed đầy đủ (PITR, HA, pgvector, CDN, secrets, KMS), IaC tốt; dữ liệu ở ngoài Việt Nam, rủi ro với K-VN-03; độ trễ phải đo |
| B: cloud trong nước, region tại Việt Nam | Dữ liệu trong nước; phải thẩm định từng dịch vụ (PITR, HA, pgvector, Redis managed, IaC provider, SLA) |
| C (khuyến nghị): lai — PostgreSQL, object storage, backup tại Việt Nam; CDN, LLM, push qua nhà cung cấp quốc tế, tối thiểu hóa dữ liệu gửi đi | Đáp ứng cách hiểu chặt của K-VN-03 mà vẫn dùng được LLM, CDN; nhiều nhà cung cấp; cần đánh giá chuyển dữ liệu ra nước ngoài |

Trong lúc chờ: staging chỉ chứa dữ liệu tổng hợp (M.3), chưa nhận dữ liệu người dùng thật. Tiêu chí chấm: ý kiến luật sư; dịch vụ managed có PITR, HA, pgvector; độ trễ đo từ các mạng di động lớn tại Việt Nam; hỗ trợ IaC; chi phí trong trần DEC-040.

##### L.2.2. Trần chi phí — [ĐÃ CHỐT theo 02] DEC-040

| Phương án | Trade-off |
|---|---|
| A (khuyến nghị): ngân sách tháng `ops.cost.monthly_budget_vnd`, cảnh báo ở `ops.cost.alert_thresholds_pct`; trần LLM theo ngày `ops.ai.daily_cost_cap_vnd`, chạm trần thì tắt `ops.ai.llm_calls.enabled` | Chi phí dự đoán được; AI có thể ngừng trong ngày cao điểm |
| B: chỉ cảnh báo | Không gián đoạn; có thể vượt chi |
| C: không đặt trần | Không khuyến nghị |

Khi PO chưa nhập số: `feature.ai.enabled` giữ OFF ở production; tài nguyên cloud mới cần PO duyệt.

#### L.3. Repo và quy ước [ĐÃ CHỐT] (ADR-002)

```text
hangmu/
├── AGENTS.md  CLAUDE.md                 # AIP.2
├── docs/      spec/ (chỉ đọc) constitution.md decisions/ adr/ requirements/
│              prd/ ux/ config/registry.yaml assumptions.md change-requests/
│              runbooks/ sessions/ traceability/ (sinh tự động)
├── contracts/ openapi/hangmu.v1.yaml  ws/<event>.schema.json
├── backend/   app/{core,modules/<mod>,rt,workers}  migrations/  tests/
├── web/       Next.js: admin + trang công khai
├── mobile/    Flutter
├── packages/  api-client-ts/  api_client_dart/   # sinh từ contracts, cấm sửa tay
├── tools/     mock_football/ mock_llm/ test_sinks/ seed/ trace/
├── perf/      k6 (Phụ lục N)
├── infra/     modules/ envs/{staging,production}
└── .github/   workflows/ CODEOWNERS PULL_REQUEST_TEMPLATE.md
```

| Mục | Quy ước |
|---|---|
| Lint, format, type | ruff (lint + format), mypy strict + plugin pydantic; ESLint + Prettier, `tsc --noEmit`; `dart format`, `flutter analyze` |
| pre-commit | Các tool trên, gitleaks, commitlint, check-added-large-files; chặn sửa `docs/spec/**` và `packages/**` |
| Commit | Conventional Commits; `feat`, `fix` bắt buộc footer `Refs: HM-…` (A.1); commit do agent thêm `Agent: <agent>/<session>` |
| Nhánh | Trunk-based; nhánh ngắn `feat/HM-PRED-001-…`; squash merge vào `main` được bảo vệ; tag `vX.Y.Z`; `release/x.y` chỉ cho hotfix mobile |
| PR | Template dưới; tối đa `proc.pr.max_changed_lines` dòng thay đổi (không tính file sinh), lớn hơn phải tách |
| Duyệt | Bật "Require review from Code Owners" và yêu cầu duyệt lần push mới nhất; tài khoản agent không nằm trong CODEOWNERS, không có quyền bypass |

```markdown
## Tóm tắt
## Requirements        HM-… · AC-… · TC-…            (bắt buộc)
## Quyết định           DEC/ASM liên quan, trạng thái; config key đã dùng
## Evidence             link CI, báo cáo trace, ảnh chụp (bắt buộc)
## Feature flag         key, giá trị từng môi trường
## Migration            có/không; expand hay contract; chạy được với bản N-1
## Bảo mật, riêng tư    authz server-side, audit, idempotency (HM-GOV-010); PII mới
## Rollback
## Tác giả              người hoặc agent + session
```

| CODEOWNERS (người, tên theo DEC-030) | Đường dẫn |
|---|---|
| PO | `docs/spec/**`, `docs/constitution.md`, `docs/decisions/**`, `AGENTS.md` |
| Tech Lead | `contracts/**`, `backend/migrations/**`, `infra/**`, `.github/**`, `docs/adr/**`, `docs/config/registry.yaml` |
| Tech Lead + Security | `backend/app/modules/{auth,modr,econ,rdm}/**`, mã authz, audit, ledger |
| QA Lead | Test gắn AC của module trọng yếu (M.7) |

#### L.4. Môi trường local [ĐÃ CHỐT]

| Service compose | Nguồn | Vai trò |
|---|---|---|
| postgres | Image `pgvector/pgvector`, tag theo ADR-001 | DB; extension vector, `unaccent`, `pg_trgm` |
| redis | Redis hoặc Valkey | Cache, rate limit, presence, Pub/Sub |
| s3 | MinIO (M.4); kiểm giấy phép AGPL và kênh phát hành image tại P1 | Media, presigned URL |
| mailpit | Mailpit | Email sink |
| test-sinks | `tools/test_sinks` | SMS/OTP sink, push sink, API test-support (M.4) |
| mock-football | `tools/mock_football` | Đúng contract adapter; kịch bản SCN-01…12 (M.4) |
| mock-llm | `tools/mock_llm` | Fixture theo prompt_version, câu hỏi chuẩn hóa, chunk_ids |
| otel (profile `obs`) | OTel Collector + `grafana/otel-lgtm` | Trace, metric, log |
| clamav (profile `media`) | ClamAV | Quét upload, file EICAR |
| api, rt, worker, scheduler, web (profile `app`) | Build từ repo hoặc chạy native | — |

- Seed: `just seed min|demo|load` tạo SEED-MIN/DEMO/LOAD (M.3): dữ liệu tổng hợp `is_synthetic=true`, tên đội và cầu thủ hư cấu, idempotent, từ chối chạy khi `app.env=production`.
- `just` (chạy trên Windows, macOS, Linux): `setup`, `up`, `down`, `reset`, `migrate`, `seed`, `gen` (OpenAPI → client TS và Dart), `lint`, `typecheck`, `test-unit`, `test-int`, `test-contract`, `e2e-smoke`, `check` (mọi gate PR), `trace` (báo cáo M.10), `decisions` (DEC/ASM mở mà code tham chiếu).
- `.env.example` chỉ chứa hạ tầng và secret; tham số nghiệp vụ nằm ở registry (L.7). Giá trị mẫu trỏ tới service compose; pydantic-settings dừng app khi thiếu khóa; secret staging/production chỉ ở secrets manager, CI lấy bằng OIDC.

| Nhóm | Khóa |
|---|---|
| Lõi | `APP_ENV`, `LOG_LEVEL`, `API_BASE_URL`, `WS_BASE_URL` |
| Dữ liệu | `DATABASE_URL`, `REDIS_URL`, `S3_ENDPOINT`, `S3_BUCKET_MEDIA`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY` (chỉ local), `CDN_BASE_URL` |
| Bảo mật (định dạng token theo Phụ lục bảo mật) | `AUTH_SIGNING_KEY_FILE`, `AUTH_SIGNING_KEY_ID`, `OTP_HASH_PEPPER` |
| Nhà cung cấp | `SMS_PROVIDER`, `SMS_API_KEY`, `SMTP_URL`, `FOOTBALL_PROVIDER`, `FOOTBALL_API_BASE_URL`, `FOOTBALL_API_KEY`, `LLM_PROVIDER`, `LLM_BASE_URL`, `LLM_API_KEY`, `FCM_CREDENTIALS_FILE` |
| Quan sát | `OTEL_EXPORTER_OTLP_ENDPOINT`, `OTEL_SERVICE_NAME`, `SENTRY_DSN` |
| Web | `NEXT_PUBLIC_API_BASE_URL`, `NEXT_PUBLIC_SENTRY_DSN` |
| Mobile | `mobile/env/<flavor>.json`: `API_BASE_URL`, `WS_BASE_URL`, `SENTRY_DSN`, `FLAVOR` |

#### L.5. CI/CD [ĐÃ CHỐT] (ADR-012)

Công cụ test và ngưỡng theo M.5, M.7; bảng chỉ thêm phần M chưa có.

| Giai đoạn | Job bổ sung | Chặn |
|---|---|---|
| PR | `just gen` rồi `git diff --exit-code`; oasdiff so với `main`: breaking change cần nhãn `api-breaking`, CR/DEC và kế hoạch deprecation (§18.2); migration: một head Alembic, upgrade trên DB rỗng và DB có SEED-MIN, downgrade một bước (chỉ CI), `alembic check` không lệch model, squawk chặn thao tác khóa bảng; kiểm ID: mọi `x-requirements` có trong Register, mọi key có trong registry (L.7); `docs/spec/**` không đổi; licence scan theo allowlist (chặn AGPL, GPL, SSPL trong bundle web/mobile và phụ thuộc backend khi chưa có ADR); SBOM (syft), quét image (Trivy) | có |
| Preview | Nhãn `preview`: web/admin + backend namespace riêng, SEED-DEMO, tự hủy sau `ci.preview_env.ttl_hours` giờ không hoạt động | không |
| main | Build một lần, ký image (cosign), migration expand, deploy staging, smoke + synthetic; smoke fail thì tự rollback | có |
| Nightly | Full e2e, DAST, k6 smoke (M.5); build mobile lane `internal` | ticket |
| Release | Tag; promote cùng digest lên production qua GitHub Environment có người duyệt (G6, AIP.4); smoke sau deploy | có |

- Migration theo expand/contract: code bản N chạy được trên schema trước và sau bước expand; bước contract (xóa cột, đổi kiểu) để ở release sau khi không còn code dùng; production không chạy downgrade, sửa bằng migration tiến.
- Mobile lanes (Fastlane): `internal` → Google Play internal testing, TestFlight nội bộ (CI tự động); `beta` → closed testing, TestFlight external qua Beta App Review (Release Manager kích hoạt); `production` → staged rollout, phased release (sau G7). Khóa ký và tài khoản developer đứng tên pháp nhân (K-PF-09) chỉ người giữ. Store build loại ở compile time code của tính năng chưa được duyệt (`const bool.fromEnvironment`, bị tree-shake ở bản release) theo HM-LEGAL-013.
- Versioning: SemVer cho backend, web, mobile; build number mobile = số lần chạy CI, tăng đơn điệu; API giữ `/api/v1`, `info.version` của OpenAPI tăng theo contract; changelog sinh bằng release-please.

| Rollback | Cách | Mục tiêu |
|---|---|---|
| Tính năng | Tắt flag hoặc kill switch trước khi rollback code | Hiệu lực sau ≤ `config.refresh_interval_seconds` |
| Backend, web | Deploy lại digest trước | ≤ `ops.deploy.rollback_target_minutes` |
| DB | Forward-fix; PITR chỉ khi thảm họa | RPO, RTO ở N.2 |
| Mobile | Dừng staged rollout; tắt flag server; ép cập nhật bằng `app.min_supported_version` (NAV-03) | — |

#### L.6. Feature flag [ĐÃ CHỐT] (ADR-011)

| Phương án | Trade-off |
|---|---|
| A (khuyến nghị): tự xây tối giản — bảng flag/config trong PostgreSQL, cache trong tiến trình + Redis, màn Configuration của admin (§16.2) có approval và audit, client nhận qua `GET /api/v1/app/config`; giao diện kiểu OpenFeature ở backend, web để đổi provider sau | Dữ liệu ở hạ tầng của mình; dùng chung approval/audit của ADM; không có A/B testing |
| B: self-host mã nguồn mở (Unleash, Flagsmith, GrowthBook) | Nhiều tính năng; thêm service phải vận hành; approval nâng cao có thể thuộc bản trả phí, kiểm tại P1 |
| C: SaaS | Nhanh; tốn phí; định danh người dùng ra nước ngoài (DEC-023) |

- Loại: release (tạm thời; mỗi VS một flag theo M.11 #10; xóa trong `feature.release_toggle.max_age_days` ngày sau khi bật 100%); gate (an toàn, pháp lý, tiền: đổi ở production cần APR và dual approval, fail-closed); kill switch `ops.*`; experiment (không có ở MVP, cần DEC-012).
- Server quyết định: API của tính năng đang tắt trả 403 `FEATURE_DISABLED` (HM-LEGAL-001); flag ở client chỉ ẩn UI.
- Cache làm mới mỗi `config.refresh_interval_seconds`; mất nguồn quá `config.cache.max_stale_seconds` thì gate về fail-safe; khởi động không đọc được config thì dùng mặc định biên dịch sẵn (gate OFF).
- Tên `feature.<mod>.<khả_năng>.enabled` (A.1), phần khả năng dùng từ trung tính (HM-LEGAL-011). A.1 dùng `feature.rdm.enabled`, HM-LEGAL-011 gợi ý `fan_match`: key chỉ khai báo ở registry nên đổi tên là một migration cấu hình; PO chọn khi duyệt HM-LEGAL-011.

| Key | Loại | Prod | Staging | Điều kiện bật production (G8) |
|---|---|---|---|---|
| `feature.rdm.enabled`, `feature.rdm.date_mode.enabled` | gate | OFF | OFF; chỉ bật ở môi trường test RDM riêng | DEC-004, APR luật sư + Safety Lead, HM-LEGAL-013 |
| `legal.revenue_features.enabled` | gate cha | OFF | OFF | HM-LEGAL-001 |
| `feature.econ.premium_currency.enabled` (MU Coin) | gate | OFF | OFF | DEC-007, APR billing, flag cha bật |
| `feature.econ.subscription.enabled`, `feature.econ.cosmetics.enabled` | gate | OFF | OFF | DEC-006, DEC-007, flag cha bật |
| `feature.econ.fan_point.enabled` | gate | OFF | OFF | DEC-055 |
| `feature.pred.entry.enabled` | gate | OFF | ON, bảng `TEST_ONLY` (M.5) | DEC-002 và rule version đã công bố (§9.2) |
| `feature.pred.scoring.enabled`, `feature.pred.leaderboard.enabled` | gate | OFF | ON, `TEST_ONLY` | DEC-002 (§25.1, AC-PRED-04) |
| `feature.ai.enabled` | gate | OFF | ON, quota thấp | DEC-027, eval gate Phụ lục AI, quota và trần chi phí đã nhập (quota chưa cấu hình ⇒ 0) |
| `feature.room.enabled` | gate | OFF | ON | DEC-015 |
| `feature.comm.media_image.enabled` | release | OFF | ON | DEC-017, quét upload pass |
| `feature.chat.{read_receipts,typing,presence,media}.enabled` | gate | OFF | OFF | DEC-009 |
| `feature.srch.enabled` | release | OFF | ON | A.5 #13, DEC-005 |
| `feature.web.public.enabled` | gate | OFF | OFF | DEC-014 |
| `ops.chat.send.enabled`, `ops.media.upload.enabled`, `ops.ingestion.enabled`, `ops.noti.push.enabled`, `ops.ai.llm_calls.enabled` | kill | ON | ON | Tắt khi sự cố, có audit; `ops.ai.llm_calls.enabled` tự tắt khi chạm trần L.2.2 |

Tính năng V1/V2 (quiz, huy hiệu, Fan Squad, Watch Party, Fan Shop): không tạo flag, không có code cho tới khi PRD được duyệt (A.5).

#### L.7. Quyết định còn mở trong code [ĐÃ CHỐT]

`docs/config/registry.yaml` là nơi duy nhất khai báo key và flag:

```yaml
- key: pred.deadline.buffer_minutes
  type: int
  unit: minute
  label: ĐÃ CHỐT theo 02
  dec: DEC-026
  hm: [HM-PRED-001]
  owner: PO
  default: {local: TEST_ONLY, staging: TEST_ONLY, production: null}   # null = chưa quyết
  fail_safe: "feature.pred.entry.enabled=false"
  change_approval: dual
```

Kiểm tra CI: (1) key dùng trong code khớp hai chiều với registry; (2) key ĐÃ CHỐT theo 02 có DEC chưa Decided thì giá trị production phải là `null`; (3) semgrep cấm hằng số cho khái niệm đã có key (deadline, quota, giá, điểm, TTL, rate limit) trong `domain/`; (4) `just decisions` liệt kê DEC/ASM mở mà code tham chiếu, đính vào PR và báo cáo release. Tại điểm thực thi ghi `# DEC-026 (Open): pred.deadline.buffer_minutes`.

| Miền chưa quyết | Fail-safe |
|---|---|
| Deadline, scoring, tie-break (DEC-002) | Không nhận prediction; scoring tắt |
| Quota AI | 0 lượt |
| Giá, entitlement (DEC-006, DEC-007) | Không bán; API mua trả `FEATURE_DISABLED` |
| Tuổi, cohort (DEC-004) | Loại khỏi pool; RDM OFF |
| Privacy mặc định (DEC-005) | Mức hiển thị hạn chế nhất |
| Rate limit chưa đặt | Mức chặt nhất trong registry |
| Consent version chưa có | Tính năng cần consent tắt |

Agent gặp quy tắc chưa quyết: (1) dừng phần việc đó, không chọn giá trị "tạm"; (2) tìm trong decision log, Phụ lục v2.1, registry — DEC đã Decided có APR thì làm theo; (3) chưa có thì ghi ASM (A.7.2) hoặc DEC mới (Proposed) (A.7.1) với 2–3 phương án và BLOCKER/NON-BLOCKER; (4) NON-BLOCKER: code sau flag hoặc key có fail-safe, test tham số hóa theo các phương án, ghi vào mục "Quyết định" của PR; (5) BLOCKER hoặc chạm an toàn, tiền, pháp lý, tuổi: dừng slice, báo PO, không merge placeholder bật được ở production.

#### L.8. Tham số và giả định

| Key | Giá trị | Nhãn | Lý do |
|---|---|---|---|
| `proc.pr.max_changed_lines` | 400 dòng | [ĐÃ CHỐT] | Người review đọc hết được một PR do agent sinh |
| `proc.agent.max_fix_attempts` | 3 lần | [ĐÃ CHỐT] | Chặn agent sửa vòng quanh và che lỗi gốc |
| `ci.preview_env.ttl_hours` | 72 giờ | [ĐÃ CHỐT] | Đủ một vòng review; tránh môi trường bị bỏ quên tốn phí |
| `ops.deploy.rollback_target_minutes` | 15 phút | [ĐÃ CHỐT] | Deploy lại digest có sẵn, không build lại |
| `config.refresh_interval_seconds` | 30 giây | [ĐÃ CHỐT] | Kill switch có hiệu lực nhanh, tải DB thấp |
| `config.cache.max_stale_seconds` | 300 giây | [ĐÃ CHỐT] | Mười lần làm mới thất bại liên tiếp thì coi như mất nguồn |
| `feature.release_toggle.max_age_days` | 30 ngày | [ĐÃ CHỐT] | Hạn chế nợ kỹ thuật từ flag tạm |
| `ops.cost.alert_thresholds_pct` | 50, 80, 100 | [ĐÃ CHỐT] | Báo sớm trước khi chạm trần |
| `ops.cost.monthly_budget_vnd`, `ops.ai.daily_cost_cap_vnd` | PO nhập | [ĐÃ CHỐT theo 02] | Tiền (DEC-040); chưa nhập thì AI OFF ở production |

| ID | Nội dung | Lý do | Tác động nếu sai | Người duyệt | Trạng thái |
|---|---|---|---|---|---|
| ASM-032 | Repo trên GitHub (Actions, CODEOWNERS, Environments, OIDC) | Phổ biến, đủ tính năng cho L.3, L.5 | Ánh xạ L.3, L.5 sang công cụ tương đương | Tech Lead | Chờ duyệt |
| ASM-033 | Agent dùng tài khoản bot riêng: ghi nhánh, mở PR; không approve, bypass, deploy; không giữ secret staging/production | Quyền tối thiểu, A.7.6 | Thiết kế lại quyền (DEC-030) | PO, Tech Lead | Chờ duyệt |
| ASM-034 | Web MVP gồm admin và trang pháp lý (khuyến nghị DEC-014) | A.5 #45 | Thêm SSR công khai, SEO, mục tiêu LCP (N.2) | PO | Chờ duyệt |
| ASM-036 | LLM, FCM/APNs, Sentry SaaS (nếu dùng) xử lý dữ liệu ngoài Việt Nam | Nhà cung cấp quốc tế | Thuộc DEC-023; cần luật sư xác nhận | PO, luật sư | Chờ duyệt |

ASM-035 (tham số load profile) ở N.3.
