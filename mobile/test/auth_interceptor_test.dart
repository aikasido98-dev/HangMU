import 'dart:convert';
import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/features/auth/data/auth_interceptor.dart';
import 'package:hangmu/features/auth/data/token_store.dart';

/// The API: "new" is the only access token it still takes.
class FakeApi implements HttpClientAdapter {
  @override
  Future<ResponseBody> fetch(
    RequestOptions options,
    Stream<Uint8List>? requestStream,
    Future<void>? cancelFuture,
  ) async {
    final token = options.headers['Authorization'];
    final (status, body) = switch (token) {
      'Bearer new' when options.path == '/broken' => (500, {'error': {'code': 'INTERNAL'}}),
      'Bearer new' => (200, {'ok': true}),
      'Bearer revoked' => (401, {'error': {'code': 'AUTH_SESSION_REVOKED'}}),
      _ => (401, {'error': {'code': 'AUTH_TOKEN_EXPIRED'}}),
    };
    return ResponseBody.fromString(
      jsonEncode(body),
      status,
      headers: {Headers.contentTypeHeader: [Headers.jsonContentType]},
    );
  }

  @override
  void close({bool force = false}) {}
}

Future<(Dio, List<String>, List<bool>)> client(String access, {bool refreshWorks = true}) async {
  FlutterSecureStorage.setMockInitialValues({'refresh_token': 'r1'});
  final tokens = TokenStore(const FlutterSecureStorage())..access = access;
  final refreshes = <String>[];
  final signedOut = <bool>[];
  final dio = Dio()..httpClientAdapter = FakeApi();
  dio.interceptors.add(
    AuthInterceptor(
      tokens,
      (token) async {
        refreshes.add(token);
        return refreshWorks ? (access: 'new', refresh: 'r2') : null;
      },
      Dio()..httpClientAdapter = FakeApi(),
      onSignedOut: () async => signedOut.add(true),
    ),
  );
  return (dio, refreshes, signedOut);
}

void main() {
  test('an expired token is refreshed once for every call waiting on it', () async {
    final (dio, refreshes, signedOut) = await client('old');
    final answers = await Future.wait([for (var i = 0; i < 3; i++) dio.get<dynamic>('/me')]);
    expect(answers.map((r) => r.statusCode), [200, 200, 200]);
    expect(refreshes, ['r1']);
    expect(signedOut, isEmpty);
  });

  test('a refused refresh signs out and the call fails', () async {
    final (dio, refreshes, signedOut) = await client('old', refreshWorks: false);
    await expectLater(dio.get<dynamic>('/me'), throwsA(isA<DioException>()));
    expect(refreshes, ['r1']);
    expect(signedOut, [true]);
  });

  test('a revoked session signs out without trying to refresh', () async {
    final (dio, refreshes, signedOut) = await client('revoked');
    await expectLater(dio.get<dynamic>('/me'), throwsA(isA<DioException>()));
    expect(refreshes, isEmpty);
    expect(signedOut, [true]);
  });

  test('a repeat that fails again fails the call instead of hanging', () async {
    final (dio, refreshes, _) = await client('old');
    await expectLater(
      dio.get<dynamic>('/broken').timeout(const Duration(seconds: 5)),
      throwsA(isA<DioException>()),
    );
    expect(refreshes, ['r1']);
  });
}
