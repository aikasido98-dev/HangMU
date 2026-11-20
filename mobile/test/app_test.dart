import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/app.dart';
import 'package:hangmu/features/startup/version_gate.dart';

Widget appWhere({required bool mustUpdate}) => ProviderScope(
  overrides: [
    mustUpdateProvider.overrideWith((ref) async => mustUpdate),
    startupProvider.overrideWith((ref) async {}),
  ],
  child: const HangMuApp(),
);

void main() {
  testWidgets('AUTH-01 shows the start button, the legal links and the notice', (tester) async {
    await tester.pumpWidget(appWhere(mustUpdate: false));
    await tester.pumpAndSettle();
    expect(find.text('Bắt đầu'), findsOneWidget);
    for (final link in ['Điều khoản', 'Quyền riêng tư', 'Tiêu chuẩn cộng đồng']) {
      expect(find.text(link), findsOneWidget);
    }
    expect(
      find.text('Ứng dụng cộng đồng người hâm mộ, không liên kết với Manchester United'),
      findsOneWidget,
    );
  });

  testWidgets('DEC-052: one dark theme, deep red buttons with white text', (tester) async {
    await tester.pumpWidget(appWhere(mustUpdate: false));
    await tester.pumpAndSettle();
    final theme = Theme.of(tester.element(find.text('Bắt đầu')));
    expect(theme.brightness, Brightness.dark);
    expect(theme.colorScheme.onPrimary, Colors.white);
  });

  testWidgets('HM-LEGAL-009 puts "Mạng xã hội" under the name at 2/3 of its size', (tester) async {
    await tester.pumpWidget(appWhere(mustUpdate: false));
    await tester.pumpAndSettle();
    final name = tester.widget<Text>(find.text('Hang MU'));
    final kind = tester.widget<Text>(find.text('Mạng xã hội'));
    expect(kind.style!.fontSize! / name.style!.fontSize!, closeTo(2 / 3, 1e-9));
  });

  testWidgets('NAV-03 replaces everything when the app is below the minimum', (tester) async {
    await tester.pumpWidget(appWhere(mustUpdate: true));
    await tester.pumpAndSettle();
    expect(find.text('Cần cập nhật ứng dụng'), findsOneWidget);
    expect(find.text('Bắt đầu'), findsNothing);
  });
}
