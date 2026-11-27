import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/core/router.dart';

import 'support/app_harness.dart';
import 'support/community.dart';

void main() {
  testWidgets('Home shows the newest posts, and a post opens COMM-03 (DEC-065 item 15)', (
    tester,
  ) async {
    final api = FakeApi({
      'GET /me': (_) => me(),
      'GET /feed': (request) => page([post('p1')]),
      'GET /posts/p1': (_) => post('p1'),
      'GET /posts/p1/comments': (_) => page([]),
    });
    await openSignedIn(tester, api);
    final read = api.requests.firstWhere((r) => r.path == '/feed');
    expect(read.queryParameters, containsPair('limit', 5)); // home.highlights.count
    await tester.tap(find.text('Hàng thủ chơi chắc chắn hôm nay.'));
    await tester.pumpAndSettle();
    expect(api.calls, contains('GET /posts/p1'));
    expect(find.byKey(const Key('comment-field')), findsOneWidget);
  });

  testWidgets('an empty community asks for the first post on Home (P-E H7)', (tester) async {
    await openSignedIn(tester, FakeApi({'GET /me': (_) => me(), 'GET /feed': (_) => page([])}));
    expect(find.text('Hãy mở màn cuộc thảo luận đầu tiên'), findsOneWidget);
    expect(find.text('Đăng bài'), findsOneWidget);
  });

  testWidgets('AC-COMM-13: PROF-01 lists my posts; one that waits has its label and R14 line', (
    tester,
  ) async {
    final api = FakeApi({
      'GET /me': (_) => me(),
      'GET /feed': (_) => page([]),
      'GET /users/$meId/posts': (_) => page([
        myPost('p5', changes: {'status': 'pending_moderation', 'published_at': null}),
      ]),
    });
    await openSignedIn(tester, api);
    await tester.tap(find.text('Hồ sơ'));
    await tester.pumpAndSettle();
    await tester.scrollUntilVisible(find.byKey(const Key('like-p5')), 200);
    expect(find.text('Đang chờ duyệt'), findsOneWidget);
    expect(
      find.text('Bài viết đang chờ kiểm duyệt. Hiện chỉ bạn nhìn thấy bài này.'),
      findsOneWidget,
    );
  });

  testWidgets('PROF-02 lists the posts the server shows this member (HM-COMM-122)', (tester) async {
    final api = FakeApi({
      'GET /me': (_) => me(),
      'GET /feed': (_) => page([]),
      'GET /users/$authorId': (_) => {
        'id': authorId,
        'nickname': 'Fan.Bac',
        'avatar_preset': 'avatar-02',
        'follow_lists_visible': true,
        'counts': {'followers': 3, 'following': 2},
        'relationship': {'following': false, 'followed_by': false},
      },
      'GET /users/$authorId/posts': (_) => page([post('p8')], next: 'n2'),
    });
    final container = await openSignedIn(tester, api);
    unawaited(container.read(routerProvider).push('/u/$authorId'));
    await tester.pumpAndSettle();
    await tester.scrollUntilVisible(find.byKey(const Key('member-posts-more')), 200);
    expect(find.byKey(const Key('like-p8')), findsOneWidget);
    expect(find.text('Đang chờ duyệt'), findsNothing); // labels are for the author only
  });
}
