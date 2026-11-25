import 'dart:convert';
import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/app.dart';
import 'package:hangmu/core/providers.dart';
import 'package:hangmu/features/startup/version_gate.dart';
import 'package:hangmu_api/hangmu_api.dart';

import 'support/app_harness.dart' show memoryDatabase;

/// The three OTP endpoints as the sign-in screens see them; "123456" is the right code.
class FakeAuth implements HttpClientAdapter {
  String? startError;
  final paths = <String>[];

  @override
  Future<ResponseBody> fetch(
    RequestOptions options,
    Stream<Uint8List>? requestStream,
    Future<void>? cancelFuture,
  ) async {
    paths.add(options.path);
    final sent = options.data is String ? jsonDecode(options.data as String) as Map : {};
    final (status, body) = switch (options.path) {
      '/auth/otp/start' when startError != null => (403, failure(startError!)),
      '/auth/otp/start' => (201, {'challenge_id': 'c1', 'resend_after_seconds': 60}),
      '/auth/otp/verify' when sent['code'] == '123456' => (200, {
        'access_token': 'a1',
        'refresh_token': 'r1',
        'expires_in': 900,
        'next_step': 'dob',
        'user': {'id': 'u1', 'status': 'pending_verification'},
      }),
      _ => (400, failure('AUTH_OTP_INVALID', {'attempts_left': 4})),
    };
    return ResponseBody.fromString(
      jsonEncode(body),
      status,
      headers: {Headers.contentTypeHeader: [Headers.jsonContentType]},
    );
  }

  static Map<String, Object> failure(String code, [Map<String, Object> details = const {}]) => {
    'error': {'code': code, 'message': code, 'request_id': 'q1', 'details': details},
  };

  @override
  void close({bool force = false}) {}
}

Future<FakeAuth> openApp(WidgetTester tester) async {
  FlutterSecureStorage.setMockInitialValues({});
  final fake = FakeAuth();
  final dio = Dio(BaseOptions(baseUrl: 'http://api/api/v1'))..httpClientAdapter = fake;
  await tester.pumpWidget(
    ProviderScope(
      overrides: [
        mustUpdateProvider.overrideWith((ref) async => false),
        startupProvider.overrideWith((ref) async {}),
        installationIdProvider.overrideWith((ref) async => 'install-1'),
        apiProvider.overrideWith((ref) async => HangmuApi(dio: dio, interceptors: const [])),
        memoryDatabase(),
      ],
      child: const HangMuApp(),
    ),
  );
  await tester.pumpAndSettle();
  await tester.tap(find.text('Bắt đầu'));
  await tester.pumpAndSettle();
  return fake;
}

void main() {
  testWidgets('AUTH-02 then AUTH-05: a wrong code says how many tries are left, the right '
      'one moves on to the next onboarding step', (tester) async {
    await openApp(tester);
    await tester.enterText(find.byKey(const Key('phone')), '0912 345 678');
    await tester.tap(find.text('Nhận mã'));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 500));
    expect(find.text('Mã 6 số đã gửi tới +84912345678'), findsOneWidget);
    expect(find.textContaining('Gửi lại mã sau'), findsOneWidget);  // 60-second countdown
    await tester.enterText(find.byKey(const Key('code')), '000000');
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 500));
    expect(find.text('Mã không đúng, bạn còn 4 lần'), findsOneWidget);
    await tester.enterText(find.byKey(const Key('code')), '123456');
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 500));
    expect(find.text('Họ tên và ngày sinh'), findsOneWidget);  // AUTH-08 comes next
  });

  testWidgets('AUTH-02 refuses a short number itself and shows the waitlist of a full beta', (
    tester,
  ) async {
    final fake = await openApp(tester);
    await tester.enterText(find.byKey(const Key('phone')), '0912');
    await tester.tap(find.text('Nhận mã'));
    await tester.pumpAndSettle();
    expect(find.text('Số di động Việt Nam chưa đúng'), findsOneWidget);
    expect(fake.paths, isEmpty);
    fake.startError = 'AUTH_BETA_FULL';
    await tester.enterText(find.byKey(const Key('phone')), '0912345678');
    await tester.tap(find.text('Nhận mã'));
    await tester.pumpAndSettle();
    expect(find.text('Bản thử nghiệm đã đủ người. Số của bạn đã vào danh sách chờ.'), findsOneWidget);
  });
}
