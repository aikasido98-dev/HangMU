import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/core/claims.dart';
import 'package:hangmu/core/config.dart';
import 'package:hangmu/core/providers.dart';
import 'package:hangmu/features/community/presentation/outside.dart';

import 'support/app_harness.dart';
import 'support/community.dart';

const linkText = 'Xem https://tin.example/bai-viet nhé';

/// A member who follows nobody yet (the start of AC-COMM-30) unless [following] says otherwise.
FakeApi feedApi({Object? Function()? onLike, int following = 0}) => FakeApi({
  'GET /me': (_) => me(
    changes: {
      'counts': {'followers': 3, 'following': following, 'posts': 0},
    },
  ),
  'GET /feed': (request) => request.queryParameters['filter'] == 'following'
      ? page([])
      : page([post('p1'), post('p2', body: linkText)]),
  'PUT /targets/post/p1/reaction': (_) => onLike?.call() ?? {'liked': true, 'reaction_count': 4},
});

Future<void> openCommunity(WidgetTester tester) async {
  await tester.tap(find.text('Cộng đồng'));
  await tester.pumpAndSettle();
}

void main() {
  testWidgets('AC-COMM-30: COMM-01 lists the feed; an empty "Theo dõi" leads to the latest', (
    tester,
  ) async {
    await openSignedIn(tester, feedApi());
    await openCommunity(tester);
    expect(find.text('Hàng thủ chơi chắc chắn hôm nay.'), findsOneWidget);
    expect(find.byKey(const Key('composer-card')), findsOneWidget);
    await tester.tap(find.byKey(const Key('filter-following')));
    await tester.pumpAndSettle();
    expect(find.textContaining('Bạn chưa theo dõi ai.'), findsOneWidget);
    await tester.tap(find.text('Xem bài mới nhất'));
    await tester.pumpAndSettle();
    expect(find.text('Hàng thủ chơi chắc chắn hôm nay.'), findsOneWidget);
  });

  testWidgets('a member who follows people with no posts is not told they follow nobody', (
    tester,
  ) async {
    await openSignedIn(tester, feedApi(following: 2));
    await openCommunity(tester);
    await tester.tap(find.byKey(const Key('filter-following')));
    await tester.pumpAndSettle();
    expect(find.textContaining('Bạn chưa theo dõi ai.'), findsNothing);
    expect(find.text('Xem bài mới nhất'), findsOneWidget);
  });

  testWidgets('a member under 13 reads and likes but has no composer (R39)', (tester) async {
    await openSignedIn(tester, feedApi(), claims: const Claims('c1', 'under_13'));
    await openCommunity(tester);
    expect(find.byKey(const Key('composer-card')), findsNothing);
    expect(find.textContaining('Bạn có thể đọc và thích bài viết.'), findsOneWidget);
  });

  testWidgets('a like turns at once, and the server count wins (R8)', (tester) async {
    await openSignedIn(tester, feedApi());
    await openCommunity(tester);
    await tester.tap(find.byKey(const Key('like-p1')));
    await tester.pumpAndSettle();
    expect(
      find.descendant(of: find.byKey(const Key('likers-p1')), matching: find.text('4')),
      findsOne,
    );
  });

  testWidgets('a refused like goes back with one message (HM-UX-003)', (tester) async {
    final refused = FakeApi.json(409, {
      'error': {
        'code': 'STATE_TRANSITION_INVALID',
        'message': '',
        'request_id': 'q',
        'details': {},
      },
    });
    await openSignedIn(tester, feedApi(onLike: () => refused));
    await openCommunity(tester);
    await tester.tap(find.byKey(const Key('like-p1')));
    await tester.pumpAndSettle();
    expect(
      find.descendant(of: find.byKey(const Key('likers-p1')), matching: find.text('3')),
      findsOne,
    );
    expect(find.text('Chưa thích được. Thử lại nhé.'), findsOneWidget);
  });

  testWidgets('a link opens only after the warning (HM-COMM-116)', (tester) async {
    final opened = <Uri>[];
    await openSignedIn(
      tester,
      feedApi(),
      overrides: [
        linkOpenerProvider.overrideWithValue((link) async {
          opened.add(link);
          return true;
        }),
      ],
    );
    await openCommunity(tester);
    await tester.tapOnText(find.textRange.ofSubstring('https://tin.example/bai-viet'));
    await tester.pumpAndSettle();
    expect(find.text('Bạn sắp rời Hang MU tới tin.example'), findsOneWidget);
    await tester.tap(find.text('Tiếp tục'));
    await tester.pumpAndSettle();
    expect(opened, [Uri.parse('https://tin.example/bai-viet')]);
  });

  testWidgets('sharing needs the domain of the build, and the link carries only the id', (
    tester,
  ) async {
    await openSignedIn(tester, feedApi());
    await openCommunity(tester);
    expect(find.byKey(const Key('share-p1')), findsNothing); // no domain yet (X-02)
  });

  testWidgets('with a domain, the share sheet gets https://{domain}/post/{id} (AC-COMM-28)', (
    tester,
  ) async {
    final shared = <String>[];
    await openSignedIn(
      tester,
      feedApi(),
      overrides: [
        appConfigProvider.overrideWithValue(
          const AppConfig(apiOrigin: 'http://api', appVersion: '1.0.0', appDomain: 'hang.test'),
        ),
        sharerProvider.overrideWithValue((text) async => shared.add(text)),
      ],
    );
    await openCommunity(tester);
    await tester.tap(find.byKey(const Key('share-p1')));
    await tester.pumpAndSettle();
    expect(shared, ['https://hang.test/post/p1']);
  });
}
