import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/core/claims.dart';

import 'support/app_harness.dart';
import 'support/community.dart';

Map<String, Object?> gone(String id, String tombstone, {int replies = 1}) => {
  'id': id,
  'post_id': 'p1',
  'parent_comment_id': null,
  'kind': 'tombstone',
  'tombstone': tombstone,
  'reply_count': replies,
  'created_at': '2026-11-24T08:01:00.000Z',
};

Map<String, Object?> hidden(String id) => {
  'id': id,
  'post_id': 'p1',
  'parent_comment_id': null,
  'kind': 'hidden_for_minor',
  'reply_count': 0,
  'created_at': '2026-11-24T08:02:00.000Z',
};

FakeApi postApi({
  Map<String, Object?>? shown,
  List<Map<String, Object?>>? comments,
  Map<String, Object? Function(dynamic)> more = const {},
}) => FakeApi({
  'GET /me': (_) => me(),
  'GET /feed': (_) => page([]),
  'GET /posts/p1': (_) => shown ?? post('p1'),
  'GET /posts/p1/comments': (_) => page(comments ?? [comment('c1', 'p1')]),
  for (final MapEntry(:key, :value) in more.entries) key: (request) => value(request),
});

void main() {
  testWidgets('COMM-03 shows the post, its comments, a tombstone and the placeholder', (
    tester,
  ) async {
    final api = postApi(
      comments: [
        comment('c1', 'p1', changes: {'reply_count': 2}),
        gone('c2', 'deleted'),
        hidden('c3'),
      ],
    );
    await openAt(tester, api, '/post/p1');
    expect(find.text('Hàng thủ chơi chắc chắn hôm nay.'), findsOneWidget);
    expect(find.text('Đồng ý với bạn.'), findsOneWidget);
    expect(find.byKey(const Key('replies-c1')), findsOneWidget);
    expect(find.byKey(const Key('gone-c2')), findsOneWidget);
    expect(find.byKey(const Key('gone-c3')), findsOneWidget);
    expect(find.byKey(const Key('like-c2')), findsNothing); // no like on a tombstone
    expect(find.byKey(const Key('reply-c3')), findsNothing); // nor a reply on a placeholder
  });

  testWidgets('a post that does not show says one thing, whatever the reason (HM-NAV-008)', (
    tester,
  ) async {
    final api = postApi(
      more: {
        'GET /posts/p1': (_) => FakeApi.json(404, {
          'error': {'code': 'NOT_FOUND', 'message': '', 'request_id': 'q', 'details': {}},
        }),
      },
    );
    await openAt(tester, api, '/post/p1');
    expect(find.text('Nội dung này không tồn tại hoặc bạn không thể xem.'), findsOneWidget);
  });

  testWidgets('a comment goes with the key of its text, also when sent again (AC-COMM-01)', (
    tester,
  ) async {
    var down = true;
    final api = postApi(
      more: {
        'POST /posts/p1/comments': (_) =>
            down ? FakeApi.json(503) : FakeApi.json(201, comment('c9', 'p1', body: 'Chuẩn')),
      },
    );
    await openAt(tester, api, '/post/p1');
    await tester.enterText(find.byKey(const Key('comment-field')), 'Chuẩn');
    await tester.pump();
    await tester.tap(find.byKey(const Key('comment-send')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('comment-failed')), findsOneWidget);
    down = false;
    await tester.tap(find.byKey(const Key('comment-send')));
    await tester.pumpAndSettle();
    final sent = api.requests
        .where((r) => r.method == 'POST' && r.path == '/posts/p1/comments')
        .toList();
    expect(sent, hasLength(2));
    expect(sent.map((r) => r.headers['Idempotency-Key']).toSet(), hasLength(1));
    expect(jsonDecode(sent.last.data as String), containsPair('body', 'Chuẩn'));
  });

  testWidgets('the author deletes after a confirmation (HM-COMM-120)', (tester) async {
    final api = postApi(shown: myPost('p1'), more: {'DELETE /posts/p1': (_) => FakeApi.json(204)});
    await openAt(tester, api, '/post/p1');
    await tester.tap(find.byKey(const Key('menu-p1')));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Xóa').last);
    await tester.pumpAndSettle();
    expect(api.calls, isNot(contains('DELETE /posts/p1'))); // asked first
    await tester.tap(find.byKey(const Key('confirm-delete')));
    await tester.pumpAndSettle();
    expect(api.calls, contains('DELETE /posts/p1'));
    expect(find.byKey(const Key('menu-p1')), findsNothing); // back where it came from
  });

  testWidgets('AC-COMM-13: the author of a waiting post sees the R14 line, no composer', (
    tester,
  ) async {
    final api = postApi(
      shown: myPost('p1', changes: {'status': 'pending_moderation', 'published_at': null}),
      comments: [],
    );
    await openAt(tester, api, '/post/p1');
    expect(find.byKey(const Key('pending-banner')), findsOneWidget);
    expect(find.text('Đang chờ duyệt'), findsOneWidget);
    expect(find.byKey(const Key('comment-field')), findsNothing);
  });

  testWidgets('no composer under 13 (R39), nor on a post closed to comments (HM-COMM-114)', (
    tester,
  ) async {
    await openAt(tester, postApi(), '/post/p1', claims: const Claims('c1', 'under_13'));
    expect(find.byKey(const Key('comment-field')), findsNothing);
    expect(find.byKey(const Key('composer-closed')), findsOneWidget);
  });

  testWidgets('a locked post says comments are closed (HM-COMM-114)', (tester) async {
    await openAt(
      tester,
      postApi(shown: post('p1', changes: {'comments_locked': true})),
      '/post/p1',
    );
    expect(find.byKey(const Key('comment-field')), findsNothing);
    expect(find.byKey(const Key('composer-closed')), findsOneWidget);
  });

  testWidgets('who liked opens from the count (HM-COMM-121)', (tester) async {
    final api = postApi(
      more: {
        'GET /targets/post/p1/reactions': (_) => page([
          {...author(nickname: 'Fan.Nam'), 'following': false},
        ]),
      },
    );
    await openAt(tester, api, '/post/p1');
    await tester.tap(find.byKey(const Key('likers-p1')));
    await tester.pumpAndSettle();
    expect(find.text('Fan.Nam'), findsOneWidget);
  });

  testWidgets('COMM-04: a reply to a reply goes under the top-level comment (R3)', (tester) async {
    final api = postApi(
      more: {
        'GET /comments/c1/replies': (_) => {
          ...page([comment('r1', 'p1', parent: 'c1', body: 'Trả lời đầu')]),
          'parent': comment('c1', 'p1', changes: {'reply_count': 1}),
        },
        'POST /posts/p1/comments': (_) => FakeApi.json(201, comment('r2', 'p1', parent: 'c1')),
      },
    );
    await openAt(tester, api, '/post/p1/c/c1');
    expect(find.text('Trả lời đầu'), findsOneWidget);
    await tester.tap(find.byKey(const Key('reply-r1')));
    await tester.pumpAndSettle();
    expect(find.text('@Fan.Bac '), findsOneWidget); // the composer starts with the mention
    await tester.enterText(find.byKey(const Key('comment-field')), 'Đúng vậy');
    await tester.pump();
    await tester.tap(find.byKey(const Key('comment-send')));
    await tester.pumpAndSettle();
    final sent = api.requests.lastWhere((r) => r.method == 'POST');
    expect(jsonDecode(sent.data as String), containsPair('parent_comment_id', 'r1'));
  });

  testWidgets('a thread that no longer shows falls back to its post (P-E route table)', (
    tester,
  ) async {
    final api = postApi(
      more: {
        'GET /comments/c9/replies': (_) => FakeApi.json(404, {
          'error': {'code': 'NOT_FOUND', 'message': '', 'request_id': 'q', 'details': {}},
        }),
      },
    );
    await openAt(tester, api, '/post/p1/c/c9');
    expect(find.text('Hàng thủ chơi chắc chắn hôm nay.'), findsOneWidget);
    expect(find.byKey(const Key('comment-field')), findsOneWidget);
  });
}
