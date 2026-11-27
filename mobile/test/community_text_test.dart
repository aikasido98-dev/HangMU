import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/features/community/presentation/post_card.dart';
import 'package:hangmu/features/community/presentation/write_failure.dart';
import 'package:hangmu/l10n/gen/app_localizations.dart';
import 'package:intl/date_symbol_data_local.dart';

void main() {
  final text = lookupAppLocalizations(const Locale('vi'));

  setUpAll(() => initializeDateFormatting('vi'));

  test('relative time reads "Vừa xong", "{n} phút", "{n} giờ", "Hôm qua", then the date', () {
    final now = DateTime(2026, 11, 28, 9);
    String at(DateTime then) => ago(text, then, now);
    expect(at(now.subtract(const Duration(seconds: 20))), 'Vừa xong');
    expect(at(now.subtract(const Duration(minutes: 5))), '5 phút');
    expect(at(now.subtract(const Duration(hours: 3))), '3 giờ');
    expect(at(DateTime(2026, 11, 27, 8)), 'Hôm qua');
    expect(at(DateTime(2026, 11, 7, 20)), 'Thứ Bảy, 07/11');
    expect(at(DateTime(2025, 11, 7, 20)), '07/11/2025');
  });

  test('a long wait reads in minutes or as the time it ends (DEC-066)', () {
    TestWidgetsFlutterBinding.ensureInitialized();
    expect(waitText(text, 30), 'Bạn thao tác hơi nhanh. Thử lại sau 30 giây nhé.');
    expect(waitText(text, 600), 'Bạn thao tác hơi nhanh. Thử lại sau 10 phút nhé.');
    expect(
      waitText(text, 7200, DateTime(2026, 11, 27, 21, 5)),
      'Bạn đã dùng hết lượt cho lúc này. Thử lại lúc 23:05 nhé.',
    );
  });
}
