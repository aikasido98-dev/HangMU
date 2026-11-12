# ADR-010 — Quan sát

- Trạng thái: Proposed (agent soạn 12/11/2026; Tech Lead duyệt ở gate G4, spec 31 §31.5)
- Bối cảnh: spec 03 §3.11, P-L ADR-010
- Quyết định: Log JSON có `request_id` và che PII (đã có); OpenTelemetry SDK → Collector → Prometheus, Loki, Tempo, Grafana tự host; Sentry có scrub PII, user ID dạng hash.
- Phương án bị loại và lý do: SaaS observability đặt ngoài Việt Nam cho log và trace.
- Hệ quả: Bộ đếm phải bằng 0: ghi audit thất bại, chấm điểm trùng, lệch ledger, analytics không có đồng ý.
- Triển khai (backend): `app/core/telemetry.py`. Span HTTP do `TelemetryMiddleware` tạo, chỉ ghi method, route template, status, `hangmu.request_id` và loại lỗi (không URL, query, header, body, message của exception); telemetry sẵn có của FastAPI 0.162 bị tắt vì ghi `url.path` và `url.query`. Metric `http.server.request.duration` theo route. Log JSON ra stdout có `trace_id`, `span_id`; Collector đọc log từ stdout. Không có `OTEL_EXPORTER_OTLP_ENDPOINT` thì không xuất gì; không có `SENTRY_DSN` thì không bật Sentry.
- Điều kiện xem xét lại: —
