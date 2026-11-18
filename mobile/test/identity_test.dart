import 'dart:convert';
import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/app.dart';
import 'package:hangmu/core/providers.dart';
import 'package:hangmu/features/auth/application/session.dart';
import 'package:hangmu/features/onboarding/presentation/identity_screen.dart';
import 'package:hangmu/features/startup/version_gate.dart';
import 'package:hangmu_api/hangmu_api.dart';

/// POST /me/onboarding/identity: born before 2010 is an adult here, otherwise under 16.
class FakeIdentity implements HttpClientAdapter {
  final sent = <Map<String, dynamic>>[];

  @override
  Future<ResponseBody> fetch(
    RequestOptions options,
    Stream<Uint8List>? requestStream,
    Future<void>? cancelFuture,
  ) async {
    if (options.method == 'GET') {  // the consents screen that comes next
      return ResponseBody.fromString(
        jsonEncode({'data': <Object>[]}),
        200,
        headers: {Headers.contentTypeHeader: [Headers.jsonContentType]},
      );
    }
    final body = jsonDecode(options.data as String) as Map<String, dynamic>;
    sent.add(body);
    final adult = (body['birth_date'] as String).compareTo('2010') < 0;
    return ResponseBody.fromString(
      jsonEncode({'next_step': adult ? 'consents' : 'guardian'}),
      200,
      headers: {Headers.contentTypeHeader: [Headers.jsonContentType]},
    );
  }

  @override
  void close({bool force = false}) {}
}

Future<FakeIdentity> fillIdentity(WidgetTester tester, DateTime born) async {
  FlutterSecureStorage.setMockInitialValues({});
  final fake = FakeIdentity();
  final dio = Dio(BaseOptions(baseUrl: 'http://api/api/v1'))..httpClientAdapter = fake;
  final container = ProviderContainer(
    overrides: [
      mustUpdateProvider.overrideWith((ref) async => false),
      startupProvider.overrideWith((ref) async {}),
      apiProvider.overrideWith((ref) async => HangmuApi(dio: dio, interceptors: const [])),
      birthDatePickerProvider.overrideWithValue((context) async => born),
    ],
  );
  addTearDown(container.dispose);
  container.read(sessionProvider.notifier).moveTo('dob');
  await tester.pumpWidget(
    UncontrolledProviderScope(container: container, child: const HangMuApp()),
  );
  await tester.pumpAndSettle();
  await tester.tap(find.text('Tiếp tục'));
  await tester.pumpAndSettle();
  expect(find.text('Vui lòng nhập thông tin này'), findsNWidgets(2)); // both are required
  await tester.enterText(find.byKey(const Key('full_name')), 'Lê Văn Hư Cấu');
  await tester.tap(find.byKey(const Key('birth_date')));
  await tester.pumpAndSettle();
  await tester.tap(find.text('Tiếp tục'));
  await tester.pumpAndSettle();
  return fake;
}

void main() {
  testWidgets('AUTH-08 needs both fields; an adult then moves on to the consents', (
    tester,
  ) async {
    final fake = await fillIdentity(tester, DateTime(1996, 4, 2));
    expect(fake.sent.single['full_name'], 'Lê Văn Hư Cấu');
    expect(fake.sent.single['birth_date'], startsWith('1996-04-02'));
    expect(find.text('Điều khoản'), findsOneWidget); // AUTH-09
  });

  testWidgets('AUTH-08: under 16 the next step is the guardian (HM-AUTH-503)', (tester) async {
    await fillIdentity(tester, DateTime(2011, 6, 1));
    expect(find.text('guardian'), findsOneWidget);
  });
}
