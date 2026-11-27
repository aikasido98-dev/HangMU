import 'dart:async';
import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/core/claims.dart';
import 'package:hangmu/core/router.dart';
import 'package:hangmu/features/community/application/writing.dart';

import 'support/app_harness.dart';
import 'support/community.dart';

FakeApi composeApi({Object? Function()? onPost, Map<String, Object?>? edited}) => FakeApi({
  'GET /me': (_) => me(),
  'GET /feed': (_) => page([]),
  'GET /users/mention-candidates': (_) => page([author()]),
  'POST /posts': (_) => onPost?.call() ?? FakeApi.json(201, myPost('p7', changes: {'body': 'Hay'})),
  'GET /posts/p7': (_) => myPost('p7', changes: {'body': 'Hay'}),
  'GET /posts/p7/comments': (_) => page([]),
  'GET /posts/p1': (_) => myPost('p1', changes: {'version': 3}),
  'GET /posts/p1/comments': (_) => page([]),
  'PATCH /posts/p1': (_) => edited ?? myPost('p1', changes: {'version': 4, 'body': 'Sửa rồi'}),
});

Future<void> type(WidgetTester tester, String text) async {
  await tester.enterText(find.byKey(const Key('compose-field')), text);
  await tester.pump();
}

void main() {
  testWidgets('COMM-02 posts, opens the new post, and the draft goes (HM-COMM-109)', (
    tester,
  ) async {
    final container = await openAt(tester, composeApi(), '/compose');
    await type(tester, 'Hay');
    await tester.tap(find.byKey(const Key('compose-send')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('like-p7')), findsOneWidget); // COMM-03 of the new post
    expect(await container.read(draftingProvider.notifier).load(postSlot()), isNull);
  });

  testWidgets('AC-COMM-31: opening the composer again offers the draft', (tester) async {
    final container = await openSignedIn(tester, composeApi());
    await container.read(draftingProvider.notifier).save(postSlot(), 'Nháp còn dở');
    unawaited(container.read(routerProvider).push('/compose'));
    await tester.pumpAndSettle();
    expect(find.text('Tiếp tục bản nháp?'), findsOneWidget);
    await tester.tap(find.byKey(const Key('draft-resume')));
    await tester.pumpAndSettle();
    expect(find.text('Nháp còn dở'), findsOneWidget);
  });

  testWidgets('a refused text stays with its reason; there is no "post anyway" (R10)', (
    tester,
  ) async {
    final refused = FakeApi.json(422, {
      'error': {
        'code': 'COMM_CONTENT_BLOCKED',
        'message': '',
        'request_id': 'q',
        'details': {'reason_code': 'keyword'},
      },
    });
    await openAt(tester, composeApi(onPost: () => refused), '/compose');
    await type(tester, 'Chữ bị chặn');
    await tester.tap(find.byKey(const Key('compose-send')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('refused')), findsOneWidget);
    expect(find.text('Chữ bị chặn'), findsOneWidget);
  });

  testWidgets('a member aged 13–15 is told the post waits for a moderator (R40)', (tester) async {
    await openAt(tester, composeApi(), '/compose', claims: const Claims('t1', '13_15'));
    expect(find.byKey(const Key('premod-notice')), findsOneWidget);
  });

  testWidgets('"@" offers members and the post carries their ids (HM-COMM-107)', (tester) async {
    final api = composeApi();
    await openAt(tester, api, '/compose');
    await type(tester, 'Chào @Fa');
    await tester.pump(const Duration(milliseconds: 300));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const Key('mention-$authorId')));
    await tester.pump();
    expect(find.text('Chào @Fan.Bac '), findsOneWidget);
    await tester.tap(find.byKey(const Key('compose-send')));
    await tester.pumpAndSettle();
    final sent = api.requests.lastWhere((r) => r.path == '/posts');
    expect(jsonDecode(sent.data as String)['mention_user_ids'], [authorId]);
  });

  testWidgets('the counter shows near the limit; over it the post cannot go', (tester) async {
    await openAt(tester, composeApi(), '/compose');
    await type(tester, 'a' * 4600);
    expect(find.text('4600/5000'), findsOneWidget);
    await type(tester, 'a' * 5001);
    final send = tester.widget<FilledButton>(find.byKey(const Key('compose-send')));
    expect(send.onPressed, isNull);
  });

  testWidgets('an edit goes under If-Match of the version shown (R5)', (tester) async {
    final api = composeApi();
    await openAt(tester, api, '/post/p1/edit');
    await type(tester, 'Sửa rồi');
    await tester.tap(find.byKey(const Key('compose-send')));
    await tester.pumpAndSettle();
    final sent = api.requests.lastWhere((r) => r.method == 'PATCH');
    expect(sent.headers['If-Match'], '"v3"');
  });

  testWidgets('leaving with text asks first, and a kept draft waits (HM-NAV-003)', (tester) async {
    final container = await openAt(tester, composeApi(), '/compose');
    await type(tester, 'Để sau');
    await tester.tap(find.byKey(const Key('compose-close')));
    await tester.pumpAndSettle();
    expect(find.text('Bỏ bản nháp?'), findsOneWidget);
    await tester.tap(find.byKey(const Key('leave-keep')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('compose-field')), findsNothing);
    expect(await container.read(draftingProvider.notifier).load(postSlot()), 'Để sau');
  });

  testWidgets('a back press on "Tiếp tục bản nháp?" keeps the draft', (tester) async {
    final container = await openSignedIn(tester, composeApi());
    await container.read(draftingProvider.notifier).save(postSlot(), 'Nháp còn dở');
    unawaited(container.read(routerProvider).push('/compose'));
    await tester.pumpAndSettle();
    await tester.binding.handlePopRoute();
    await tester.pumpAndSettle();
    expect(await container.read(draftingProvider.notifier).load(postSlot()), 'Nháp còn dở');
  });
}
