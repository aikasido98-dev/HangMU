# ADR-008 — Mobile

- Trạng thái: Proposed (agent soạn 12/11/2026; Tech Lead duyệt ở gate G4, spec 31 §31.5)
- Bối cảnh: spec 03 §3.1, P-L ADR-008
- Quyết định: Flutter; Riverpod, go_router (StatefulShellRoute 5 tab), dio + client openapi-generator dart-dio, freezed, flutter_secure_storage, firebase_messaging, drift, gen-l10n, sentry_flutter; flavor dev/staging/prod. Dựng khung khi máy có Flutter hoặc trên CI.
- Phương án bị loại và lý do: Bloc, Provider, GetX.
- Hệ quả: —
- Điều kiện xem xét lại: —
