# ADR-012 — CI/CD

- Trạng thái: Proposed (agent soạn 12/11/2026; Tech Lead duyệt ở gate G4, spec 31 §31.5)
- Bối cảnh: spec 03 §3.9, P-L §L.5, ASM-032
- Quyết định: GitHub Actions: workflow PR chạy `just check` với PostgreSQL thật và `REQUIRE_INTEGRATION=1`, chặn sửa `docs/spec`, kiểm commit message, quét secret (gitleaks). Workflow main/nightly/release (ký image cosign, Argo CD) thêm khi có image và hạ tầng.
- Phương án bị loại và lý do: —
- Hệ quả: Merge cần CODEOWNER là người (DEC-030).
- Điều kiện xem xét lại: —
