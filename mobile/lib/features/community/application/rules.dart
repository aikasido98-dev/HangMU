/// What the app offers for a text, before the server checks it again (12.3 R2, R5; DEC-065 v4).
library;

import 'package:hangmu_api/hangmu_api.dart';

/// Within `comm.edit.window_minutes` of creation, the end minute included, and only while the text
/// may still change: a removed or refused text stays as it is (12.4, R5).
bool canEdit(DateTime? created, ContentStatus? status, int? windowMinutes) =>
    created != null &&
    windowMinutes != null &&
    (status == ContentStatus.published || status == ContentStatus.pendingModeration) &&
    !DateTime.now().isAfter(created.add(Duration(minutes: windowMinutes)));

/// A removed or refused text is kept for its author and cannot be deleted (DEC-065 v4).
bool canDelete(ContentStatus? status) =>
    status != ContentStatus.removed && status != ContentStatus.rejected;

/// The length the server checks: code points of the text trimmed at both ends.
int lengthOf(String text) => text.trim().runes.length;

/// A text with nothing visible, only spaces, line breaks or zero-width characters, is empty.
bool isBlank(String text) => text.runes.every(_invisible);

bool _invisible(int rune) =>
    rune <= 0x20 ||
    (rune >= 0x7F && rune <= 0xA0) ||
    rune == 0xAD ||
    rune == 0x061C ||
    rune == 0x1680 ||
    rune == 0x180E ||
    (rune >= 0x2000 && rune <= 0x200F) ||
    (rune >= 0x2028 && rune <= 0x202F) ||
    (rune >= 0x205F && rune <= 0x206F) ||
    rune == 0x3000 ||
    rune == 0xFEFF;
