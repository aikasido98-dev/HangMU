# Hang MU — mobile

Flutter app (P-L ADR-008): Riverpod, go_router, dio with the client generated in
`packages/api_client_dart`, gen-l10n (tiếng Việt). Flutter version in `.fvmrc` (ADR-001).

- Gate: `just check-mobile` from the repo root (build_runner, gen-l10n, `flutter analyze`, `flutter test`).
- Run against a local API (`just up`, `just migrate`, `just api`):
  `flutter run --dart-define-from-file=config/dev.json` (Android emulator reaches the host at 10.0.2.2).
- Generated files (`*.g.dart`, `lib/l10n/gen/`) are not committed; the gate makes them.
