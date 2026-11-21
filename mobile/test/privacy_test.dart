import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'support/app_harness.dart';

Future<FakeApi> openSettings(WidgetTester tester) async {
  final api = FakeApi({
    'GET /me': (_) => me(),
    'PATCH /me': (_) => me(changes: {'version': 5}),
  });
  await openSignedIn(tester, api);
  await tester.tap(find.text('Hồ sơ'));
  await tester.pumpAndSettle();
  await tester.tap(find.byKey(const Key('settings')));
  await tester.pumpAndSettle();
  return api;
}

void main() {
  testWidgets('PRIV-01 saves one level at a time; stats wait for the prediction flag', (
    tester,
  ) async {
    final api = await openSettings(tester);
    await tester.tap(find.text('Quyền riêng tư'));
    await tester.pumpAndSettle();
    expect(find.text('Thống kê dự đoán'), findsNothing); // feature.pred.enabled is off
    final row = find.byKey(const Key('privacy_follow_lists'));
    await tester.tap(find.descendant(of: row, matching: find.byIcon(Icons.public)));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Người theo dõi').last);
    await tester.pumpAndSettle();
    final patch = api.requests.singleWhere((r) => r.method == 'PATCH');
    expect(patch.headers['If-Match'], '"v4"');
    expect(jsonDecode(jsonEncode(patch.data)), {
      'field_visibility': {'follow_lists': 'followers'},
    });
  });

  testWidgets('PROF-06 shows the one dark theme, system text size and Vietnamese', (tester) async {
    await openSettings(tester);
    await tester.tap(find.text('Giao diện'));
    await tester.pumpAndSettle();
    expect(find.text('Tối'), findsOneWidget);
    expect(find.text('Theo cài đặt của máy'), findsOneWidget);
    expect(find.text('Tiếng Việt'), findsOneWidget);
  });
}
