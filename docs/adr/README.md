# Architecture Decision Records

ADR ở `docs/adr/ADR-NNN-<slug>.md` (P-L §L.2). Tech Lead duyệt ở gate G4; PO đồng ký khi đổi chi phí (spec 31 §31.5). Agent chỉ tạo ADR ở trạng thái Proposed.

## Mẫu

```markdown
# ADR-NNN — <tiêu đề>

- Trạng thái: Proposed | Accepted (APR-…) | Superseded-by ADR-…
- Bối cảnh: § spec, HM, DEC liên quan
- Quyết định:
- Phương án bị loại và lý do:
- Hệ quả:
- Điều kiện xem xét lại:
```

Phiên bản thư viện: pin bản stable mới nhất tại kickoff, ghi trong ADR-001; lockfile bắt buộc (`uv.lock`, `pnpm-lock.yaml`, `pubspec.lock`); nâng major bằng ADR mới.
