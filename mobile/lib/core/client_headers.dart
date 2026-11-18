import 'package:dio/dio.dart';
import 'package:uuid/uuid.dart';

import 'config.dart';

/// What every call carries: platform and app version (P-F HM-API-207), the installation id
/// (10 §10.6), the language, and an `Idempotency-Key` on writes that bring none (P-F F.4).
/// A caller that retries a write passes the same key itself.
class ClientHeaders extends Interceptor {
  ClientHeaders(this.config, this.installationId);

  final AppConfig config;
  final String installationId;

  @override
  void onRequest(RequestOptions options, RequestInterceptorHandler handler) {
    options.headers.addAll({
      'X-Platform': config.platform,
      'X-App-Version': config.appVersion,
      'X-Installation-Id': installationId,
      'Accept-Language': 'vi',
    });
    if (options.method != 'GET' && !options.headers.containsKey('Idempotency-Key')) {
      options.headers['Idempotency-Key'] = const Uuid().v4();
    }
    handler.next(options);
  }
}
