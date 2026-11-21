import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'support/app_harness.dart';

Future<FakeApi> openEditor(WidgetTester tester, {Map<String, Object?> changes = const {}}) async {
  final api = FakeApi({
    'GET /me': (_) => me(changes: changes),
    'PATCH /me': (request) => me(changes: {'version': 5}),
  });
  await openSignedIn(tester, api);
  await tester.tap(find.text('Hồ sơ'));
  await tester.pumpAndSettle();
  await tester.tap(find.text('Sửa hồ sơ'));
  await tester.pumpAndSettle();
  return api;
}

void main() {
  testWidgets('PROF-03 sends only what changed under If-Match; an emptied field is cleared', (
    tester,
  ) async {
    final api = await openEditor(tester);
    await tester.enterText(find.byKey(const Key('bio')), '');
    await tester.enterText(find.byKey(const Key('favorite_era_text')), 'Những năm 90');
    await tester.tap(find.byKey(const Key('avatar-02')));
    await tester.tap(find.byKey(const Key('level_bio')));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Chỉ mình tôi').last);
    await tester.pumpAndSettle();
    await tester.tap(find.text('Lưu'));
    await tester.pumpAndSettle();
    final patch = api.requests.singleWhere((r) => r.method == 'PATCH');
    expect(patch.headers['If-Match'], '"v4"');
    expect(jsonDecode(jsonEncode(patch.data)), {
      'avatar_preset': 'avatar-02',
      'bio': null,
      'favorite_era_text': 'Những năm 90',
      'field_visibility': {'bio': 'private'},
    });
    expect(find.text('Hồ sơ của tôi'), findsOneWidget); // back on PROF-01
  });

  testWidgets('PROF-03 shows the field the server refused', (tester) async {
    final api = await openEditor(tester);
    api.handlers['PATCH /me'] = (_) => FakeApi.json(422, {
      'error': {
        'code': 'VALIDATION_FAILED',
        'message': '',
        'request_id': 'q',
        'details': {
          'fields': [
            {'field': 'bio', 'code': 'TOO_LONG'},
          ],
        },
      },
    });
    await tester.enterText(find.byKey(const Key('bio')), 'Một câu rất dài');
    await tester.tap(find.text('Lưu'));
    await tester.pumpAndSettle();
    expect(find.text('Tối đa 160 ký tự'), findsOneWidget);
  });

  testWidgets('HM-PROF-107: the nickname waits for its next change date', (tester) async {
    await openEditor(tester, changes: {'nickname_changeable_at': '2026-12-20T03:00:00.000Z'});
    final field = tester.widget<TextField>(find.byKey(const Key('nickname')));
    expect(field.enabled, isFalse);
    expect(find.text('Bạn đổi được nickname từ ngày 20/12/2026'), findsOneWidget);
  });

  testWidgets('leaving with changes asks "Bỏ bản nháp?" first', (tester) async {
    await openEditor(tester);
    await tester.enterText(find.byKey(const Key('favorite_topics_text')), 'Lò đào tạo');
    final back = find.byType(BackButton);
    await tester.tap(back);
    await tester.pumpAndSettle();
    expect(find.text('Bỏ bản nháp?'), findsOneWidget);
    await tester.tap(find.text('Bỏ'));
    await tester.pumpAndSettle();
    expect(find.text('Hồ sơ của tôi'), findsOneWidget);
  });
}
