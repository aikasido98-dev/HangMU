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

import 'support/limits.dart';

/// Profile and AUTH-13 endpoints; "Quy.Do" belongs to someone else.
class FakeProfile implements HttpClientAdapter {
  final decisions = <String>[];
  final checked = <String>[];
  bool newAccount = false;

  ResponseBody reply(int status, Object body) => ResponseBody.fromString(
    jsonEncode(body),
    status,
    headers: {Headers.contentTypeHeader: [Headers.jsonContentType]},
  );

  Map<String, Object?> me({String? nickname, required String step, String status = 'active'}) => {
    'id': 'u1',
    'status': status,
    'nickname': nickname,
    'avatar_preset': nickname == null ? null : 'avatar-01',
    'version': nickname == null ? 0 : 1,
    'next_step': step,
  };

  @override
  Future<ResponseBody> fetch(
    RequestOptions options,
    Stream<Uint8List>? requestStream,
    Future<void>? cancelFuture,
  ) async {
    final sent = options.data is String ? jsonDecode(options.data as String) as Map : {};
    switch ((options.method, options.path)) {
      case ('GET', '/nicknames/availability'):
        checked.add(options.queryParameters['nickname'] as String);
        return reply(200, {'available': options.queryParameters['nickname'] != 'Quy.Do'});
      case ('PATCH', '/me') when sent['nickname'] == 'Quy.Do':
        return reply(409, {
          'error': {'code': 'NICKNAME_UNAVAILABLE', 'message': '', 'request_id': 'q', 'details': {}},
        });
      case ('PATCH', '/me'):
        return reply(200, me(nickname: sent['nickname'] as String, step: 'none'));
      case ('POST', '/auth/owner-confirmation'):
        decisions.add(sent['decision'] as String);
        newAccount = sent['decision'] == 'not_mine';
        return reply(200, {'next_step': newAccount ? 'dob' : 'none'});
      default: // GET /me
        return reply(
          200,
          newAccount
              ? me(step: 'dob', status: 'pending_verification')
              : me(nickname: 'Quy.Do', step: 'confirm_owner'),
        );
    }
  }

  @override
  void close({bool force = false}) {}
}

Future<FakeProfile> openAt(WidgetTester tester, String step) async {
  FlutterSecureStorage.setMockInitialValues({'refresh_token': 'r1'});
  final fake = FakeProfile();
  final dio = Dio(BaseOptions(baseUrl: 'http://api/api/v1'))..httpClientAdapter = fake;
  final container = ProviderContainer(
    overrides: [
      mustUpdateProvider.overrideWith((ref) async => false),
      startupProvider.overrideWith((ref) async {}),
      apiProvider.overrideWith((ref) async => HangmuApi(dio: dio, interceptors: const [])),
      refresherProvider.overrideWith((ref) async => (_) async => (access: 'a2', refresh: 'r2')),
      limitsProvider.overrideWith((ref) async => testLimits),
    ],
  );
  addTearDown(container.dispose);
  container.read(sessionProvider.notifier).moveTo(step);
  await tester.pumpWidget(
    UncontrolledProviderScope(container: container, child: const HangMuApp()),
  );
  await tester.pumpAndSettle();
  return fake;
}

void main() {
  testWidgets('AUTH-03: a taken nickname is flagged while typing and on save, three free '
      'ones are offered, and a free one ends onboarding', (tester) async {
    await openAt(tester, 'nickname');
    await tester.enterText(find.byKey(const Key('nickname')), 'Quy.Do');
    await tester.pump(const Duration(milliseconds: 500));
    await tester.pumpAndSettle();
    expect(find.text('Nickname này chưa dùng được. Bạn thử tên khác nhé.'), findsOneWidget);
    await tester.tap(find.text('Tiếp tục'));
    await tester.pumpAndSettle();
    final ideas = find.byType(ActionChip);
    expect(ideas, findsNWidgets(3));
    await tester.tap(ideas.first);
    await tester.pump(const Duration(milliseconds: 500));
    await tester.tap(find.text('Tiếp tục'));
    await tester.pumpAndSettle();
    expect(find.text('Mạng xã hội'), findsOneWidget); // the home header (HM-LEGAL-009)
  });

  testWidgets('AUTH-03 checks nothing while a letter is being composed or below the minimum', (
    tester,
  ) async {
    final fake = await openAt(tester, 'nickname');
    await tester.showKeyboard(find.byKey(const Key('nickname')));
    tester.testTextInput.updateEditingValue(
      const TextEditingValue(text: 'Quy.Do', composing: TextRange(start: 4, end: 6)),
    );
    await tester.pump(const Duration(milliseconds: 500));
    expect(fake.checked, isEmpty); // the keyboard is still composing "Do"
    tester.testTextInput.updateEditingValue(const TextEditingValue(text: 'Qu'));
    await tester.pump(const Duration(milliseconds: 500));
    expect(fake.checked, isEmpty); // below prof.nickname.min_chars
    tester.testTextInput.updateEditingValue(const TextEditingValue(text: 'Quy.Do'));
    await tester.pump(const Duration(milliseconds: 500));
    expect(fake.checked, ['Quy.Do']);
  });

  testWidgets('AUTH-13: "Không phải tôi" opens a new account at AUTH-08', (tester) async {
    final fake = await openAt(tester, 'confirm_owner');
    expect(find.text('Đây có phải tài khoản của bạn?'), findsOneWidget);
    expect(find.text('Quy.Do'), findsOneWidget);
    await tester.tap(find.text('Không phải tôi'));
    await tester.pumpAndSettle();
    expect(fake.decisions, ['not_mine']);
    expect(find.text('Họ tên và ngày sinh'), findsOneWidget);
  });
}
