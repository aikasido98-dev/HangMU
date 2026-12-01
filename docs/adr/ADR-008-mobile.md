# ADR-008 — Mobile

- Trạng thái: Superseded-by ADR-013 (01/12/2026, APR-004): không còn app Flutter ở MVP. Bản cuối của app ở tag `archive/flutter-mobile`.
- Bối cảnh: spec 03 §3.1, P-L ADR-008
- Quyết định: Flutter; Riverpod, go_router (StatefulShellRoute 5 tab), dio + client openapi-generator dart-dio, freezed, flutter_secure_storage, firebase_messaging, drift, gen-l10n, sentry_flutter; flavor dev/staging/prod. Dựng khung khi máy có Flutter hoặc trên CI.
- Phương án bị loại và lý do: Bloc, Provider, GetX.
- Hệ quả: —
- Điều kiện xem xét lại: —
