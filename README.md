# Hang MU

Cộng đồng fan Manchester United tại Việt Nam, kiêm trò chơi dự đoán (G2). Không phải app chính thức của CLB.
Modular monolith: backend FastAPI + PostgreSQL, admin web Next.js, app Flutter (spec 03 §3.1, DEC-029).

## Nguồn sự thật

| Gì | Ở đâu |
| --- | --- |
| Đặc tả (chỉ đọc) | `docs/spec/v3/` — Master Spec v3.1. Thứ tự ưu tiên khi mâu thuẫn: spec 00 §0.5 |
| Luật làm việc của agent | `AGENTS.md` (bản chuẩn), `CLAUDE.md` chỉ trỏ tới nó |
| Tham số và feature flag | `docs/config/registry.yaml` (spec 40). Không hard-code giá trị đã có key |
| Quyết định | spec 02; mục mới ở `docs/decisions/` (từ APR-003 agent ghi DEC Decided, PO đảo được) |
| Requirement Register | `docs/requirements/register.yaml`, sinh từ spec (slice 00, PO duyệt ở gate G1) |

## Cấu trúc repo (spec 31 §31.1)

| Thư mục | Nội dung |
| --- | --- |
| `docs/` | spec, decisions, adr, assumptions, change-requests, runbooks, sessions, requirements, config, traceability |
| `contracts/` | `openapi/hangmu.v1.yaml`, `ws/<event>.schema.json` — nguồn sự thật của API |
| `backend/` | `app/{core,modules/<mod>,rt,workers}`, `migrations/`, `tests/` |
| `web/` | Next.js: admin và trang công khai |
| `mobile/` | Flutter |
| `packages/` | `api-client-ts/`, `api_client_dart/` — sinh tự động, cấm sửa tay |
| `tools/` | `mock_football/`, `mock_llm/`, `test_sinks/`, `seed/`, `trace/`, `eval/` |
| `perf/` | k6 |
| `infra/` | OpenTofu `modules/`, `envs/{staging,production}`, `argocd/` |

## Lệnh

Công cụ: `uv` (Python), `pnpm` (Node LTS), `just`, Docker Compose; Flutter qua FVM cho mobile (P-L ADR-001).
`just --list` liệt kê mọi recipe. Chạy backend trên máy:

```text
just setup                   # cài phụ thuộc Python theo uv.lock
cp .env.example .env         # chỉ hạ tầng và secret; tham số nghiệp vụ ở registry
just up                      # PostgreSQL 17 + pgvector, Redis 7.2 (docker compose)
just migrate                 # Alembic tới head
just api                     # http://localhost:8000/api/v1/config; thêm `just worker`, `just scheduler`
just check                   # mọi cổng PR: lint, mypy, unit, integration, trace
```

`just up-obs` thêm Grafana và OTel Collector (http://localhost:3000; đặt
`OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318`). `docker compose --profile app up --build` chạy
cả backend trong container. Còn bổ sung theo slice: `just seed demo`, `just gen`, `just eval-smoke`.

## Quy trình

- Slice 00 (nền tảng và Register) → gate G1 (PO duyệt Register) → slice 01–18 (spec 31 §31.6).
- Mỗi phiên theo spec 31 §31.3; handoff ở `docs/sessions/`.
- Conventional Commits; `feat`/`fix` bắt buộc footer `Refs: HM-…`; nhánh ngắn, squash merge vào `main`.
- Mỗi PR tối đa 400 dòng thay đổi, không tính file sinh tự động; PR theo `.github/PULL_REQUEST_TEMPLATE.md`.
- Merge cần CODEOWNER là người duyệt (DEC-030); tới khi có Tech Lead, agent merge theo APR-003 sau khi `just check` xanh. Agent không deploy production.
