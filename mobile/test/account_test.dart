import 'dart:convert';
import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/app.dart';
import 'package:hangmu/core/limits.dart';
import 'package:hangmu/core/providers.dart';
import 'package:hangmu/features/auth/application/session.dart';
import 'package:hangmu/features/startup/version_gate.dart';
import 'package:hangmu_api/hangmu_api.dart';

import 'support/app_harness.dart' show me, memoryDatabase;
import 'support/limits.dart';

/// The account endpoints of a member signed in on this phone and one other.
class FakeAccount implements HttpClientAdapter {
  final calls = <String>[];

  ResponseBody reply(int status, [Object? body]) => ResponseBody.fromString(
    body == null ? '' : jsonEncode(body),
    status,
    headers: {
      Headers.contentTypeHeader: [Headers.jsonContentType],
    },
  );

  Map<String, Object> session(String id, {required bool current}) => {
    'id': id,
    'platform': 'android',
    'device_model': current ? 'Pixel 9' : 'Galaxy S30',
    'app_version': '1.0.0',
    'created_at': '2026-11-18T02:00:00.000Z',
    'last_seen_at': '2026-11-18T03:00:00.000Z',
    'current': current,
  };

  @override
  Future<ResponseBody> fetch(
    RequestOptions options,
    Stream<Uint8List>? requestStream,
    Future<void>? cancelFuture,
  ) async {
    final query = options.queryParameters.isEmpty
        ? ''
        : '?scope=${options.queryParameters['scope']}';
    calls.add('${options.method} ${options.path}$query');
    return switch ((options.method, options.path)) {
      ('GET', '/me') => reply(200, me()),
      ('GET', '/me/account') => reply(200, {
        'phone_masked': '+84 91* *** 678',
        'birth_date_masked': '**/**/1996',
        'status': 'active',
        'deletion_scheduled_for': null,
      }),
      ('GET', '/me/sessions') => reply(200, {
        'data': [session('s1', current: true), session('s2', current: false)],
      }),
      ('POST', '/me/phone-change') => reply(200, {
        'challenge_ids': {'new': 'c-new', 'old': 'c-old'},
        'resend_after_seconds': 60,
      }),
      ('POST', '/me/phone-change/verify')
          when (jsonDecode(options.data as String) as Map)['codes']['old'] == '000000' =>
        reply(422, {
          'error': {'code': 'AUTH_PHONE_INVALID', 'message': '', 'request_id': 'q', 'details': {}},
        }),
      _ => reply(204),
    };
  }

  @override
  void close({bool force = false}) {}
}

Future<FakeAccount> openAccount(WidgetTester tester) async {
  FlutterSecureStorage.setMockInitialValues({'refresh_token': 'r1'});
  final fake = FakeAccount();
  final dio = Dio(BaseOptions(baseUrl: 'http://api/api/v1'))..httpClientAdapter = fake;
  final container = ProviderContainer(
    overrides: [
      mustUpdateProvider.overrideWith((ref) async => false),
      startupProvider.overrideWith((ref) async {}),
      apiProvider.overrideWith((ref) async => HangmuApi(dio: dio, interceptors: const [])),
      limitsProvider.overrideWith((ref) async => testLimits),
      memoryDatabase(),
    ],
  );
  addTearDown(container.dispose);
  container.read(sessionProvider.notifier).moveTo('none');
  await tester.pumpWidget(
    UncontrolledProviderScope(container: container, child: const HangMuApp()),
  );
  await tester.pumpAndSettle();
  await tester.tap(find.text('Hồ sơ'));
  await tester.pumpAndSettle();
  await tester.tap(find.byKey(const Key('settings')));
  await tester.pumpAndSettle();
  await tester.tap(find.text('Tài khoản'));
  await tester.pumpAndSettle();
  return fake;
}

void main() {
  testWidgets('AUTH-10 shows the number and birth date half hidden', (tester) async {
    await openAccount(tester);
    expect(find.text('+84 91* *** 678'), findsOneWidget);
    expect(find.text('**/**/1996'), findsOneWidget);
  });

  testWidgets('AUTH-11 marks this phone and signs out the others after confirming', (tester) async {
    final fake = await openAccount(tester);
    await tester.tap(find.text('Phiên và thiết bị'));
    await tester.pumpAndSettle();
    expect(find.text('Thiết bị này'), findsOneWidget);
    expect(find.text('Galaxy S30'), findsOneWidget);
    await tester.tap(find.text('Đăng xuất các thiết bị khác'));
    await tester.pumpAndSettle();
    await tester.tap(find.widgetWithText(FilledButton, 'Đăng xuất'));
    await tester.pumpAndSettle();
    expect(fake.calls, contains('DELETE /me/sessions?scope=others'));
  });

  testWidgets('signing out ends this session and goes back to the welcome screen', (tester) async {
    final fake = await openAccount(tester);
    await tester.tap(find.text('Đăng xuất'));
    await tester.pumpAndSettle();
    expect(fake.calls, contains('POST /auth/logout'));
    expect(find.text('Bắt đầu'), findsOneWidget);
  });

  testWidgets('AUTH-14 asks for both codes; an unusable number gets the generic message', (
    tester,
  ) async {
    final fake = await openAccount(tester);
    await tester.tap(find.text('Đổi số điện thoại'));
    await tester.pumpAndSettle();
    await tester.enterText(find.byKey(const Key('new_phone')), '0912 000 999');
    await tester.tap(find.text('Nhận mã'));
    await tester.pumpAndSettle();
    expect(fake.calls, contains('POST /me/phone-change'));
    await tester.enterText(find.byKey(const Key('code_new')), '111111');
    await tester.enterText(find.byKey(const Key('code_old')), '000000');
    await tester.tap(find.text('Tiếp tục'));
    await tester.pumpAndSettle();
    expect(find.text('Không dùng được số này.'), findsOneWidget);
    await tester.enterText(find.byKey(const Key('code_old')), '222222');
    await tester.tap(find.text('Tiếp tục'));
    await tester.pumpAndSettle();
    expect(find.text('Đã đổi số điện thoại. Các thiết bị khác đã được đăng xuất.'), findsOneWidget);
    expect(find.text('Tài khoản'), findsOneWidget);
  });
}
