import 'dart:convert';

import 'package:dio/dio.dart';
import 'package:drift/drift.dart' show Value;
import 'package:drift/native.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/core/claims.dart';
import 'package:hangmu/core/local_database.dart';
import 'package:hangmu/core/providers.dart';
import 'package:hangmu/features/auth/application/session.dart';
import 'package:hangmu_api/hangmu_api.dart';

import 'support/app_harness.dart';

String token(Map<String, Object?> claims) {
  String part(Object value) => base64Url.encode(utf8.encode(jsonEncode(value))).replaceAll('=', '');
  return '${part({'alg': 'ES256'})}.${part(claims)}.signature';
}

Future<void> keepDraft(LocalDatabase db, String user) => db.keep(
  DraftsCompanion.insert(userId: user, slot: 'post', body: 'Nháp', updatedAt: DateTime.utc(2026)),
);

ProviderContainer phone() {
  final container = ProviderContainer(overrides: [memoryDatabase()]);
  addTearDown(container.dispose);
  return container;
}

void main() {
  test('a draft is kept per member and slot, and every draft goes at sign-out', () async {
    final db = LocalDatabase(NativeDatabase.memory());
    addTearDown(db.close);
    final at = DateTime.utc(2026, 11, 24);
    await db.keep(DraftsCompanion.insert(userId: 'a', slot: 'post', body: 'Nháp', updatedAt: at));
    await db.keep(
      DraftsCompanion.insert(
        userId: 'a',
        slot: 'post',
        body: 'Nháp sửa',
        updatedAt: at,
        sentKey: const Value('k1'),
      ),
    );
    final kept = await db.draftOf('a', 'post');
    expect((kept?.body, kept?.sentKey), ('Nháp sửa', 'k1'));
    expect(await db.draftOf('b', 'post'), isNull);
    await db.drop('a', 'post');
    expect(await db.draftOf('a', 'post'), isNull);
    await db.keep(DraftsCompanion.insert(userId: 'b', slot: 'post', body: 'Khác', updatedAt: at));
    await db.forgetAll();
    expect(await db.draftOf('b', 'post'), isNull);
  });

  test('the claims of the access token shape screens, nothing else', () {
    final member = Claims.fromToken(token({'sub': 'u1', 'age_band': '13_15'}));
    expect((member?.userId, member?.premoderated, member?.readsOnly), ('u1', true, false));
    expect(Claims.fromToken(token({'sub': 'u2', 'age_band': 'under_13'}))?.readsOnly, isTrue);
    expect(Claims.fromToken(null), isNull);
    expect(Claims.fromToken('not.a.token'), isNull);
    expect(Claims.fromToken(token({'sub': 'u3'})), isNull);
  });

  test('a sign-in takes what another account kept here; the claims follow the token', () async {
    FlutterSecureStorage.setMockInitialValues({});
    final container = phone();
    final db = container.read(localDatabaseProvider);
    await keepDraft(db, 'a');
    await keepDraft(db, 'b');
    container.listen(claimsProvider, (_, _) {});
    expect(container.read(claimsProvider), isNull);
    final signedIn = LoggedIn.fromJson({
      'access_token': token({'sub': 'b', 'age_band': '13_15'}),
      'refresh_token': 'r1',
      'expires_in': 900,
      'next_step': 'none',
      'user': {'id': 'b', 'status': 'active'},
    });
    await container.read(sessionProvider.notifier).signedIn(signedIn);
    expect(container.read(claimsProvider)?.premoderated, isTrue);
    expect(await db.draftOf('a', 'post'), isNull);
    expect(await db.draftOf('b', 'post'), isNotNull);
    await container.read(sessionProvider.notifier).signOut();
    expect(container.read(claimsProvider), isNull);
    expect(await db.draftOf('b', 'post'), isNull);
  });

  test('a revoked session signs out and takes what the member kept here', () async {
    FlutterSecureStorage.setMockInitialValues({'refresh_token': 'r1'});
    final container = phone();
    final db = container.read(localDatabaseProvider);
    await keepDraft(db, 'a');
    container.read(sessionProvider.notifier).moveTo('none');
    final api = await container.read(apiProvider.future);
    api.dio.httpClientAdapter = FakeApi({
      'GET /me': (_) => FakeApi.json(401, {
        'error': {'code': 'AUTH_SESSION_REVOKED', 'message': '', 'request_id': 'q', 'details': {}},
      }),
    });
    await expectLater(api.getProfileApi().readMe(), throwsA(isA<DioException>()));
    expect(container.read(sessionProvider), Stage.signedOut);
    expect(await db.draftOf('a', 'post'), isNull);
    expect(await container.read(tokenStoreProvider).refreshToken(), isNull);
  });
}
