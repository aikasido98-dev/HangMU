# ADR-007 — Web admin và trang công khai

- Trạng thái: Proposed (agent soạn 12/11/2026; Tech Lead duyệt ở gate G4, spec 31 §31.5)
- Bối cảnh: spec 03 §3.1, P-L ADR-007
- Quyết định: Next.js App Router, TypeScript strict + noUncheckedIndexedAccess, TanStack Query, Orval sinh client/hook/Zod từ OpenAPI (cấm fetch tay tới /api), react-hook-form, next-intl. Dựng khung ở bước kế tiếp của slice 00.
- Phương án bị loại và lý do: —
- Hệ quả: —
- Điều kiện xem xét lại: Phạm vi web theo DEC-014.
- Sửa đổi 01/12/2026 (ADR-013, APR-004): web cho fan là dự án riêng `fan-web/`; trang công khai chuyển sang `fan-web/`. `web/` chỉ còn admin.
