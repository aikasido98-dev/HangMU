import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/core/client_headers.dart';
import 'package:hangmu/core/config.dart';

class _Capture extends RequestInterceptorHandler {
  RequestOptions? passed;

  @override
  void next(RequestOptions requestOptions) => passed = requestOptions;
}

RequestOptions send(String method, {Map<String, dynamic>? headers}) {
  const config = AppConfig(apiOrigin: 'http://api', appVersion: '1.4.0');
  final handler = _Capture();
  ClientHeaders(config, 'install-1').onRequest(
    RequestOptions(path: '/x', method: method, headers: headers),
    handler,
  );
  return handler.passed!;
}

void main() {
  test('HM-API-207: every call says which app, version and installation', () {
    final headers = send('GET').headers;
    expect(headers['X-App-Version'], '1.4.0');
    expect(headers['X-Installation-Id'], 'install-1');
    expect(headers['X-Platform'], anyOf('ios', 'android'));
    expect(headers.containsKey('Idempotency-Key'), isFalse);
  });

  test('a write gets an Idempotency-Key unless it brings its own', () {
    expect(send('POST').headers['Idempotency-Key'], isNotEmpty);
    final retry = send('POST', headers: {'Idempotency-Key': 'same'});
    expect(retry.headers['Idempotency-Key'], 'same');
  });
}
