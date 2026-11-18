import 'package:flutter/foundation.dart';

/// Build-time settings, one file per flavor passed with `--dart-define-from-file` (ADR-008).
class AppConfig {
  const AppConfig({required this.apiOrigin, required this.appVersion});

  static const fromEnvironment = AppConfig(
    apiOrigin: String.fromEnvironment('API_ORIGIN', defaultValue: 'http://10.0.2.2:8000'),
    appVersion: String.fromEnvironment('APP_VERSION', defaultValue: '0.1.0'),
  );

  /// Scheme, host and port of the API; the generated client adds `/api/v1`.
  final String apiOrigin;

  /// Sent as `X-App-Version` and compared with the minimum of DEC-062.
  final String appVersion;

  /// Sent as `X-Platform` (P-F HM-API-207).
  String get platform => defaultTargetPlatform == TargetPlatform.iOS ? 'ios' : 'android';
}
