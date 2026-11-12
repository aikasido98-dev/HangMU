@AGENTS.md

## Ghi chú riêng cho Claude Code

- `docs/spec/v3/**` và `AGENTS.md` được lưu đúng từng byte như PO giao. Không sửa, không format lại. `docs/config/registry.yaml` là bản làm việc đã sửa theo DEC-059; giá trị chỉ đổi qua DEC/CR hoặc ADM-08.
- Mở phiên: nạp tài liệu theo spec 00 §0.2 (chương 00, bảng tóm tắt chương 02, chương của slice), khai báo slice và HM/AC trong `docs/sessions/`.
- Lệnh chạy qua `just` (Windows, macOS, Linux — spec P-L §L.4). Phụ thuộc Python quản lý bằng `uv`, Node bằng `pnpm`.
- PO đã ủy quyền theo `docs/decisions/APR-003-uy-quyen-agent.md` (12/11/2026): agent tự quyết định, ghi DEC Decided theo APR-003, merge vào `main` sau khi `just check` xanh. Vẫn không deploy production, không kết luận pháp lý, không sửa `docs/spec/**`.
