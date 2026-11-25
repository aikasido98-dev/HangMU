import 'dart:convert';

import 'package:riverpod_annotation/riverpod_annotation.dart';

import 'providers.dart';

part 'claims.g.dart';

/// Who is signed in, as the access token says (`sub`, `age_band`). Only to shape screens, such as
/// the composer of a member under 13 or the notice of pre-moderation (12.5): the server checks
/// every write itself and never trusts the app (R38).
class Claims {
  const Claims(this.userId, this.ageBand);

  final String userId;
  final String ageBand;

  /// Under 13: reads and likes, never posts nor comments (R39).
  bool get readsOnly => ageBand == 'under_13';

  /// 13–15: everything written waits for a moderator (R40).
  bool get premoderated => ageBand == '13_15';

  static Claims? fromToken(String? token) {
    final parts = token?.split('.') ?? const [];
    if (parts.length != 3) {
      return null;
    }
    try {
      final payload = jsonDecode(utf8.decode(base64Url.decode(base64Url.normalize(parts[1]))));
      final id = payload is Map ? payload['sub'] : null;
      final band = payload is Map ? payload['age_band'] : null;
      return id is String && band is String ? Claims(id, band) : null;
    } on FormatException {
      return null;
    }
  }
}

/// Read again whenever the access token changes: at sign-in, refresh and sign-out.
@riverpod
Claims? claims(Ref ref) {
  final tokens = ref.watch(tokenStoreProvider);
  void changed() => ref.invalidateSelf();
  tokens.addListener(changed);
  ref.onDispose(() => tokens.removeListener(changed));
  return Claims.fromToken(tokens.access);
}
