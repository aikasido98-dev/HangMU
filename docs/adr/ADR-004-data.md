# ADR-004 — Dữ liệu và migration

- Trạng thái: Proposed (agent soạn 12/11/2026; Tech Lead duyệt ở gate G4, spec 31 §31.5)
- Bối cảnh: spec 03 §3.6, P-G G.1, P-L ADR-004
- Quyết định: PostgreSQL + SQLAlchemy 2 async + psycopg 3 (LGPL-3.0, chấp nhận theo ADR này vì không sửa mã thư viện). Alembic với migration viết tay (autogenerate chỉ là nháp), expand/contract, `lock_timeout` lấy từ `migration.lock_timeout_seconds`. Phiên DB luôn ở múi giờ UTC. Bảng chỉ-thêm (audit) dùng trigger chặn UPDATE/DELETE/TRUNCATE và quyền tối thiểu cho role `hangmu_app`.
- Phương án bị loại và lý do: asyncpg (không dùng chung driver với Procrastinate); ORM sinh migration tự động (mất kiểm soát DDL).
- Hệ quả: Integration test chạy trên PostgreSQL thật (CI: service; máy dev: TEST_DATABASE_URL hoặc bản portable).
- Điều kiện xem xét lại: —
