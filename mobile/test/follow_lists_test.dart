import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/core/router.dart';

import 'support/app_harness.dart';

const owner = '0190a8f2-0000-7000-8000-000000000009';
final myId = me()['id']! as String;

Map<String, Object?> row(String id, String nickname, {bool following = false}) => {
  'id': id,
  'nickname': nickname,
  'avatar_preset': 'avatar-02',
  'following': following,
};

Future<FakeApi> openLists(WidgetTester tester, Map<String, Object? Function(dynamic)> more) async {
  final api = FakeApi({'GET /me': (_) => me(), ...more});
  final container = await openSignedIn(tester, api);
  unawaited(container.read(routerProvider).push('/u/$owner/followers'));
  await tester.pumpAndSettle();
  return api;
}

void main() {
  testWidgets('PROF-04 pages by cursor, newest first, with a button on every row but mine', (
    tester,
  ) async {
    final api = await openLists(tester, {
      'GET /users/$owner/followers': (request) => request.queryParameters['cursor'] == null
          ? {
              'data': [row('a', 'An.Nhien'), row(myId, 'Quy.Do')],
              'next_cursor': 'c1',
              'has_more': true,
            }
          : {
              'data': [row('b', 'Binh.Minh', following: true)],
              'next_cursor': null,
              'has_more': false,
            },
      'PUT /users/a/follow': (_) => FakeApi.json(204),
    });
    expect(find.text('An.Nhien'), findsOneWidget);
    expect(find.text('Binh.Minh'), findsOneWidget); // the second page came in as the list ended
    final cursors = api.requests
        .where((r) => r.path == '/users/$owner/followers')
        .map((r) => r.queryParameters['cursor']);
    expect(cursors, [null, 'c1']);
    final mine = find.ancestor(of: find.text('Quy.Do'), matching: find.byType(ListTile));
    expect(find.descendant(of: mine, matching: find.byType(FilledButton)), findsNothing);
    await tester.tap(find.widgetWithText(FilledButton, 'Theo dõi'));
    await tester.pumpAndSettle();
    expect(api.calls, contains('PUT /users/a/follow'));
  });

  testWidgets('a list the viewer may not read shows the one generic message', (tester) async {
    await openLists(tester, {
      'GET /users/$owner/followers': (_) => FakeApi.json(404, {
        'error': {'code': 'NOT_FOUND', 'message': '', 'request_id': 'q', 'details': {}},
      }),
    });
    expect(find.text('Nội dung này không tồn tại hoặc bạn không thể xem.'), findsOneWidget);
  });

  testWidgets('an empty list says so', (tester) async {
    await openLists(tester, {
      'GET /users/$owner/followers': (_) => {'data': [], 'next_cursor': null, 'has_more': false},
    });
    expect(find.text('Chưa có ai theo dõi.'), findsOneWidget);
  });
}
