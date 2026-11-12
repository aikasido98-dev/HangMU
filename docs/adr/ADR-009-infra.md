# ADR-009 — Hạ tầng

- Trạng thái: Proposed (agent soạn 12/11/2026; Tech Lead duyệt ở gate G4, spec 31 §31.5)
- Bối cảnh: spec 03 §3.9, DEC-023, P-L ADR-009
- Quyết định: Docker multi-stage non-root, deploy theo digest; OpenTofu (MPL) trên FPT Cloud HAN; chỉ dùng giao thức chuẩn (PostgreSQL, S3, Redis, OCI, OTLP).
- Phương án bị loại và lý do: Kubernetes tự vận hành ở bậc S1.
- Hệ quả: Đổi nhà cung cấp không phải sửa code.
- Điều kiện xem xét lại: Theo kết quả PoC X-10.
