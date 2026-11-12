# ADR-002 — Monorepo

- Trạng thái: Proposed (agent soạn 12/11/2026; Tech Lead duyệt ở gate G4, spec 31 §31.5)
- Bối cảnh: spec 31 §31.1, P-L §L.3
- Quyết định: Một repo theo cây §31.1; workspace uv ảo ở gốc (`backend`, `tools/trace`), một `.venv`, một `uv.lock`. Mỗi PR tối đa 400 dòng (không tính tệp sinh), xếp chồng nhánh `feat/…`, kiểm `just check` độc lập trên từng nhánh.
- Phương án bị loại và lý do: Nhiều repo: không đổi contract, server và client trong cùng một PR được.
- Hệ quả: CI và CODEOWNERS theo đường dẫn.
- Điều kiện xem xét lại: —
