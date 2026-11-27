import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'support/app_harness.dart';

void main() {
  testWidgets('PROF-01 shows the profile, its counts and the self-declared fan-since year', (
    tester,
  ) async {
    final api = FakeApi({'GET /me': (_) => me()});
    await openSignedIn(tester, api);
    await tester.tap(find.text('Hồ sơ'));
    await tester.pumpAndSettle();
    expect(find.text('Hồ sơ của tôi'), findsOneWidget);
    expect(find.text('Quy.Do'), findsOneWidget);
    expect(find.text('Fan từ năm 1999 (tự khai)'), findsOneWidget);
    expect(find.text('Fan từ thời ông nội'), findsOneWidget);
    expect(find.text('Số 7 hư cấu'), findsOneWidget);
    expect(find.text('Thời kỳ yêu thích'), findsNothing); // empty fields are not shown
    expect(find.text('1.234 người theo dõi'), findsOneWidget);
    expect(find.text('56 đang theo dõi'), findsOneWidget);
    expect(find.text('12 bài'), findsOneWidget); // published posts (DEC-066 item 12)
  });

  testWidgets('PROF-05 opens from the gear with the account, sign out and the version', (
    tester,
  ) async {
    final api = FakeApi({'GET /me': (_) => me(), 'POST /auth/logout': (_) => FakeApi.json(204)});
    await openSignedIn(tester, api);
    await tester.tap(find.text('Hồ sơ'));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const Key('settings')));
    await tester.pumpAndSettle();
    expect(find.text('Cài đặt'), findsOneWidget);
    expect(find.textContaining('Phiên bản '), findsOneWidget);
    await tester.tap(find.text('Đăng xuất'));
    await tester.pumpAndSettle();
    expect(api.calls, contains('POST /auth/logout'));
    expect(find.text('Bắt đầu'), findsOneWidget);
  });

  testWidgets('the tab bar holds only tabs with screens and keeps each stack', (tester) async {
    final api = FakeApi({'GET /me': (_) => me()});
    await openSignedIn(tester, api);
    expect(find.byType(NavigationDestination), findsNWidgets(3)); // Trang chủ, Cộng đồng, Hồ sơ
    await tester.tap(find.text('Hồ sơ'));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const Key('settings')));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Trang chủ'));
    await tester.pumpAndSettle();
    expect(find.text('Mạng xã hội'), findsOneWidget);
    await tester.tap(find.text('Hồ sơ'));
    await tester.pumpAndSettle();
    expect(find.text('Cài đặt'), findsOneWidget); // the Profile stack was kept
    await tester.tap(find.text('Hồ sơ'));
    await tester.pumpAndSettle();
    expect(find.text('Hồ sơ của tôi'), findsOneWidget); // tapping it again goes to its root
  });
}
