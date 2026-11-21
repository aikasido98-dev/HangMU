import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/features/profile/presentation/visibility_picker.dart';
import 'package:hangmu/l10n/gen/app_localizations.dart';

void main() {
  testWidgets('HM-PROF-101: three levels with the labels of DEC-005', (tester) async {
    String? chosen;
    await tester.pumpWidget(
      MaterialApp(
        locale: const Locale('vi'),
        localizationsDelegates: AppLocalizations.localizationsDelegates,
        supportedLocales: AppLocalizations.supportedLocales,
        home: Scaffold(
          body: VisibilityPicker(value: 'public', onChanged: (level) => chosen = level),
        ),
      ),
    );
    expect(find.byTooltip('Ai được xem: Công khai'), findsOneWidget);
    await tester.tap(find.byType(VisibilityPicker));
    await tester.pumpAndSettle();
    for (final label in ['Công khai', 'Người theo dõi', 'Chỉ mình tôi']) {
      expect(find.text(label), findsWidgets);
    }
    await tester.tap(find.text('Người theo dõi'));
    await tester.pumpAndSettle();
    expect(chosen, 'followers');
  });
}
