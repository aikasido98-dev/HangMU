# ADR-001 — Toolchain và phiên bản

- Trạng thái: Proposed (agent soạn 12/11/2026; Tech Lead duyệt ở gate G4, spec 31 §31.5)
- Bối cảnh: P-L §L.2 ADR-001; DEC-029, DEC-023
- Quyết định: Python 3.14 (uv quản lý, `.python-version`); thư viện khóa trong `uv.lock`: FastAPI 0.162.4 (Starlette 1.10), Pydantic 2.14, pydantic-settings 2.16, SQLAlchemy 2.1, psycopg 3.3, Alembic 1.20, uvicorn 0.54, httpx2 2.16 (bản kế nhiệm httpx mà Starlette 1.x dùng cho TestClient), pytest 9.2, ruff 0.17, mypy 2.4. Node LTS + pnpm cho web, Flutter stable qua FVM cho mobile (ghi phiên bản khi dựng hai phần này). PostgreSQL 17 (DEC-023; máy dev Windows dùng bản portable 17.11 cho integration test).
- Phương án bị loại và lý do: Python 3.15.2: mới phát hành, chưa đủ wheel cho psycopg, pydantic-core trên Windows. Python 3.13: không phải bản stable mới nhất.
- Hệ quả: Lockfile bắt buộc; Dependabot mở PR cập nhật, không tự merge; nâng major cần ADR mới. Trên Windows, psycopg async cần `asyncio.SelectorEventLoop`.
- Điều kiện xem xét lại: Mỗi quý hoặc khi có CVE; xét Python 3.15 ở lần rà soát kế tiếp.
