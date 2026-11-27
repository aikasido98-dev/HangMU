import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/core/api_failure.dart';
import 'package:hangmu/core/limits.dart';
import 'package:hangmu/core/load_states.dart';
import 'package:hangmu/l10n/gen/app_localizations.dart';

import 'support/limits.dart';

Widget screen(Widget child) => ProviderScope(
  overrides: [limitsProvider.overrideWith((ref) async => testLimits)],
  child: MaterialApp(
    locale: const Locale('vi'),
    localizationsDelegates: AppLocalizations.localizationsDelegates,
    supportedLocales: AppLocalizations.supportedLocales,
    home: Scaffold(body: child),
  ),
);

void main() {
  testWidgets('a load that takes long says so and offers to start again (HM-UX-002)', (
    tester,
  ) async {
    var again = 0;
    await tester.pumpWidget(screen(Loading(onRetry: () => again++)));
    await tester.pump();
    expect(find.byKey(const Key('slow-loading')), findsNothing);
    await tester.pump(const Duration(seconds: 8)); // ui.loading.slow_notice_seconds
    expect(find.text('Mạng chậm, vẫn đang tải…'), findsOneWidget);
    await tester.tap(find.text('Thử lại'));
    expect(again, 1);
  });

  testWidgets('a failed read offers a retry and the support code, never the error code', (
    tester,
  ) async {
    final copied = <String>[];
    tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(SystemChannels.platform, (
      call,
    ) async {
      if (call.method == 'Clipboard.setData') {
        copied.add((call.arguments as Map)['text'] as String);
      }
      return null;
    });
    await tester.pumpWidget(
      screen(Failed(const ApiFailure('INTERNAL_ERROR', {}, 500, 'req-42'), onRetry: () {})),
    );
    await tester.pump();
    expect(find.text('Chưa tải được nội dung. Thử lại nhé.'), findsOneWidget);
    expect(find.textContaining('INTERNAL_ERROR'), findsNothing);
    await tester.tap(find.byKey(const Key('copy-support-code')));
    await tester.pump();
    expect(copied, ['req-42']);
    expect(find.text('Đã sao chép mã hỗ trợ'), findsOneWidget);
  });
}
