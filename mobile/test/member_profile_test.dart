import 'dart:async';

import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/core/router.dart';

import 'support/app_harness.dart';

const other = '0190a8f2-0000-7000-8000-000000000002';

/// GET /users/{id} as the server filtered it: only what this viewer may see (DEC-064 item 3).
Map<String, Object?> profile({bool following = false}) => {
  'id': other,
  'nickname': 'Ban.Moi',
  'avatar_preset': 'avatar-05',
  'bio': 'Xem bóng từ bé',
  'follow_lists_visible': true,
  'counts': {'followers': 3, 'following': 2},
  'relationship': {'following': following, 'followed_by': false},
};

Future<FakeApi> openMember(WidgetTester tester, Map<String, Object? Function(dynamic)> more) async {
  final api = FakeApi({'GET /me': (_) => me(), 'GET /users/$other': (_) => profile(), ...more});
  final container = await openSignedIn(tester, api);
  unawaited(container.read(routerProvider).push('/u/$other'));
  await tester.pumpAndSettle();
  return api;
}

void main() {
  testWidgets('PROF-02 shows what the server sent; following turns at once and back', (
    tester,
  ) async {
    final api = await openMember(tester, {
      'PUT /users/$other/follow': (_) => FakeApi.json(204),
      'DELETE /users/$other/follow': (_) => FakeApi.json(204),
    });
    expect(find.text('Xem bóng từ bé'), findsOneWidget);
    expect(find.text('Cầu thủ yêu thích'), findsNothing);
    await tester.tap(find.text('Theo dõi'));
    await tester.pump();
    expect(find.text('Đang theo dõi'), findsOneWidget); // optimistic (HM-UX-003)
    await tester.pumpAndSettle();
    expect(api.calls, contains('PUT /users/$other/follow'));
    api.handlers['GET /users/$other'] = (_) => profile(following: true);
    await tester.tap(find.text('Đang theo dõi'));
    await tester.pumpAndSettle();
    expect(api.calls, contains('DELETE /users/$other/follow'));
  });

  testWidgets('a refused follow goes back with one message whatever the reason', (tester) async {
    await openMember(tester, {
      'PUT /users/$other/follow': (_) => FakeApi.json(404, {
        'error': {'code': 'NOT_FOUND', 'message': '', 'request_id': 'q', 'details': {}},
      }),
    });
    await tester.tap(find.text('Theo dõi'));
    await tester.pumpAndSettle();
    expect(find.text('Theo dõi'), findsOneWidget);
    expect(find.text('Không thể theo dõi người này.'), findsOneWidget);
  });

  testWidgets('the follow limit names the maximum the server applied', (tester) async {
    await openMember(tester, {
      'PUT /users/$other/follow': (_) => FakeApi.json(409, {
        'error': {
          'code': 'PROF_FOLLOW_LIMIT',
          'message': '',
          'request_id': 'q',
          'details': {'max': 5000},
        },
      }),
    });
    await tester.tap(find.text('Theo dõi'));
    await tester.pumpAndSettle();
    expect(find.text('Bạn đã theo dõi tối đa 5.000 người.'), findsOneWidget);
  });

  testWidgets('a hidden or missing profile shows the one generic message', (tester) async {
    await openMember(tester, {
      'GET /users/$other': (_) => FakeApi.json(404, {
        'error': {'code': 'NOT_FOUND', 'message': '', 'request_id': 'q', 'details': {}},
      }),
    });
    expect(find.text('Nội dung này không tồn tại hoặc bạn không thể xem.'), findsOneWidget);
  });
}
