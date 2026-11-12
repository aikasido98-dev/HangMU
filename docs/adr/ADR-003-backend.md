# ADR-003 — Backend modular monolith

- Trạng thái: Proposed (agent soạn 12/11/2026; Tech Lead duyệt ở gate G4, spec 31 §31.5)
- Bối cảnh: spec 03 §3.1, P-L ADR-003; HM-GOV-009
- Quyết định: FastAPI + Pydantic v2; `backend/app/{core,modules/<mod>/{api,service,domain,repo},rt,workers}`; một image, bốn entrypoint: `uvicorn app.main:create_app --factory` (api), rt (slice 11–12), `python -m app.workers worker|scheduler`. Import-linter cấm module gọi `repo`/`domain` của module khác (bật khi module đầu tiên vào ở slice 01).
- Phương án bị loại và lý do: Microservices, Celery, Socket.IO (HM-GOV-009).
- Hệ quả: Contract OpenAPI viết tay là nguồn sự thật; test đối chiếu route và mã lỗi của backend với contract.
- Điều kiện xem xét lại: Khi có số đo theo HM-NFR.
