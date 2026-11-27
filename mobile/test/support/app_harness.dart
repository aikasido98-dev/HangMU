import 'dart:async';
import 'dart:convert';
import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:drift/native.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_riverpod/misc.dart' show Override;
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/app.dart';
import 'package:hangmu/core/claims.dart';
import 'package:hangmu/core/limits.dart';
import 'package:hangmu/core/local_database.dart';
import 'package:hangmu/core/providers.dart';
import 'package:hangmu/core/router.dart';
import 'package:hangmu/features/auth/application/session.dart';
import 'package:hangmu/features/startup/version_gate.dart';
import 'package:hangmu_api/hangmu_api.dart';

import 'limits.dart';

/// An API that answers from a table of handlers; every call is recorded as "METHOD /path".
class FakeApi implements HttpClientAdapter {
  FakeApi(this.handlers);

  final Map<String, Object? Function(RequestOptions request)> handlers;
  final calls = <String>[];
  final requests = <RequestOptions>[];

  static ResponseBody json(int status, [Object? body]) => ResponseBody.fromString(
    body == null ? '' : jsonEncode(body),
    status,
    headers: {
      Headers.contentTypeHeader: [Headers.jsonContentType],
    },
  );

  @override
  Future<ResponseBody> fetch(
    RequestOptions options,
    Stream<Uint8List>? requestStream,
    Future<void>? cancelFuture,
  ) async {
    final call = '${options.method} ${options.path}';
    calls.add(call);
    requests.add(options);
    final handler = handlers[call];
    if (handler == null) {
      return json(404, {
        'error': {'code': 'NOT_FOUND', 'message': '', 'request_id': 'q', 'details': {}},
      });
    }
    final answer = handler(options);
    return answer is ResponseBody ? answer : json(200, answer);
  }

  @override
  void close({bool force = false}) {}
}

/// An empty local database in memory, in place of the file on the phone.
Override memoryDatabase() => localDatabaseProvider.overrideWith((ref) {
  final db = LocalDatabase(NativeDatabase.memory());
  ref.onDispose(db.close);
  return db;
});

/// The member of [me], an adult unless a test says otherwise.
const adult = Claims('0190a8f2-0000-7000-8000-000000000001', '18_plus');

/// The app signed in at the home stage, talking to [api], with an empty local database in memory.
Future<ProviderContainer> openSignedIn(
  WidgetTester tester,
  FakeApi api, {
  Claims claims = adult,
  List<Override> overrides = const [],
}) async {
  FlutterSecureStorage.setMockInitialValues({'refresh_token': 'r1'});
  final dio = Dio(BaseOptions(baseUrl: 'http://api/api/v1'))..httpClientAdapter = api;
  final container = ProviderContainer(
    overrides: [
      mustUpdateProvider.overrideWith((ref) async => false),
      startupProvider.overrideWith((ref) async {}),
      apiProvider.overrideWith((ref) async => HangmuApi(dio: dio, interceptors: const [])),
      limitsProvider.overrideWith((ref) async => testLimits),
      claimsProvider.overrideWithValue(claims),
      memoryDatabase(),
      ...overrides,
    ],
  );
  addTearDown(container.dispose);
  container.read(sessionProvider.notifier).moveTo('none');
  await tester.pumpWidget(
    UncontrolledProviderScope(container: container, child: const HangMuApp()),
  );
  await tester.pumpAndSettle();
  return container;
}

/// The app signed in, then at [location] as if the member went there.
Future<ProviderContainer> openAt(
  WidgetTester tester,
  FakeApi api,
  String location, {
  Claims claims = adult,
}) async {
  final container = await openSignedIn(tester, api, claims: claims);
  unawaited(container.read(routerProvider).push(location));
  await tester.pumpAndSettle();
  return container;
}

/// GET /me of an adult member with a filled profile (11 §11.6).
Map<String, Object?> me({Map<String, Object?> changes = const {}}) => {
  'id': '0190a8f2-0000-7000-8000-000000000001',
  'status': 'active',
  'nickname': 'Quy.Do',
  'avatar_preset': 'avatar-03',
  'version': 4,
  'next_step': 'none',
  'bio': 'Fan từ thời ông nội',
  'favorite_player_text': 'Số 7 hư cấu',
  'favorite_era_text': null,
  'favorite_topics_text': 'Chiến thuật',
  'fan_since_year': 1999,
  'field_visibility': {
    'bio': 'public',
    'favorite_player_text': 'public',
    'favorite_era_text': 'public',
    'favorite_topics_text': 'followers',
    'fan_since_year': 'public',
    'follow_lists': 'public',
    'prediction_stats': 'public',
  },
  'counts': {'followers': 1234, 'following': 56, 'posts': 12},
  'nickname_changeable_at': null,
  ...changes,
};
