# ADR-006 — Realtime

- Trạng thái: Proposed (agent soạn 12/11/2026; Tech Lead duyệt ở gate G4, spec 31 §31.5)
- Bối cảnh: spec 03 §3.4, P-L ADR-006
- Quyết định: WebSocket của Starlette trong tiến trình `rt`; Redis Pub/Sub fan-out theo kênh; client replay theo `seq`. Dựng ở slice 11–12.
- Phương án bị loại và lý do: Socket.IO, Centrifugo, pub/sub SaaS.
- Hệ quả: —
- Điều kiện xem xét lại: P-MATCH không đạt mục tiêu realtime.
