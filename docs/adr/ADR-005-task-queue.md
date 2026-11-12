# ADR-005 — Hàng job và outbox

- Trạng thái: Proposed (agent soạn 12/11/2026; Tech Lead duyệt ở gate G4, spec 31 §31.5)
- Bối cảnh: spec 03 §3.5, P-L ADR-005
- Quyết định: Outbox relay riêng (đã có): `FOR UPDATE SKIP LOCKED` theo thứ tự UUIDv7, `consumer_inbox` cho consumer idempotent, backoff lũy thừa tối đa 10 phút, `dead` sau `outbox.max_attempts`. Scheduler một leader bằng advisory lock. Procrastinate (job trên PostgreSQL) thêm ở slice đầu tiên cần job (media, chấm điểm).
- Phương án bị loại và lý do: Celery, arq, Kafka (HM-GOV-009).
- Hệ quả: Không thêm hệ thống có trạng thái ngoài PostgreSQL.
- Điều kiện xem xét lại: Queue lag vượt mục tiêu ở P-MATCH.
