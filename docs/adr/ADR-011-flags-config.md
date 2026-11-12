# ADR-011 — Cấu hình và feature flag

- Trạng thái: Proposed (agent soạn 12/11/2026; Tech Lead duyệt ở gate G4, spec 31 §31.5)
- Bối cảnh: spec 03 §3.7, 19 §19.3.4, P-L ADR-011; DEC-058 (Proposed)
- Quyết định: Tự xây trong PostgreSQL: `registry.yaml` (giá trị) + `registry.meta.yaml` (kiểu, giá trị theo môi trường, loại flag; kiểm khớp chuỗi gốc khi nạp). `config_entries` giữ giá trị đang chạy; cache theo tiến trình, làm mới theo `config.refresh_interval_seconds`; mất nguồn quá `config.cache.max_stale_seconds` thì gate và release về false (AC-OPS-11, ASM-386). Sửa qua ADM-08 có duyệt hai người ở slice 03.
- Phương án bị loại và lý do: Unleash/Flagsmith (thêm dịch vụ), SaaS (dữ liệu ra nước ngoài).
- Hệ quả: Không có A/B testing ở MVP.
- Điều kiện xem xét lại: Khi cần thử nghiệm A/B (DEC-012).
