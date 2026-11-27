import 'dart:async';

import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:intl/intl.dart';

import '../../../core/api_failure.dart';
import '../../../core/limits.dart';
import '../../../l10n/gen/app_localizations.dart';

/// One message for each failure of a community write: what happened and what to do next, never
/// why in a way that tells an age or a block (HM-UX-003, P-E E.7, 22.5).
String writeFailure(AppLocalizations text, ApiFailure failure, WidgetRef ref) {
  final window = ref.read(limitsProvider).value?.editWindowMinutes;
  return switch (failure.code) {
    'NETWORK' => text.networkError,
    'RATE_LIMITED' => waitText(text, failure.retryAfterSeconds),
    'COMM_CONTENT_BLOCKED' => text.contentBlocked,
    'COMM_COMMENTS_CLOSED' => text.commentsLocked,
    'COMM_EDIT_WINDOW_CLOSED' when window != null => text.editWindowClosed(window),
    'PRECONDITION_FAILED' => text.changedElsewhere,
    'IDEMPOTENCY_KEY_REUSED' => text.sentBefore,
    'ACCOUNT_RESTRICTED' || 'ACCOUNT_SUSPENDED' || 'MINR_AGE_RESTRICTED' => text.accountRestricted,
    'NOT_FOUND' => text.deniedGeneric,
    _ => text.notSaved,
  };
}

/// `common.error.rate_limited` counts in seconds; a longer wait, up to the next day for the daily
/// post limit (R4), reads in minutes or as the time it ends (DEC-066). It also gives the
/// `haptic.warning` of P-E E.8.
String waitText(AppLocalizations text, int? seconds, [DateTime? now]) {
  unawaited(HapticFeedback.heavyImpact());
  final wait = seconds ?? 60;
  if (wait < 60) {
    return text.tooFast(wait < 1 ? 1 : wait);
  }
  if (wait < 3600) {
    return text.tooFastMinutes((wait / 60).ceil());
  }
  final until = (now ?? DateTime.now()).add(Duration(seconds: wait));
  return text.tooFastUntil(DateFormat('HH:mm').format(until));
}
