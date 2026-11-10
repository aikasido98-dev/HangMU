@AGENTS.md

## Ghi chú riêng cho Claude Code

- `docs/spec/v3/**`, `AGENTS.md`, `docs/config/registry.yaml` được lưu đúng từng byte như PO giao. Không sửa, không format lại.
- Mở phiên: nạp tài liệu theo spec 00 §0.2 (chương 00, bảng tóm tắt chương 02, chương của slice), khai báo slice và HM/AC trong `docs/sessions/`.
- Lệnh chạy qua `just` (Windows, macOS, Linux — spec P-L §L.4). Phụ thuộc Python quản lý bằng `uv`, Node bằng `pnpm`.
