import 'package:hangmu_api/hangmu_api.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../../core/claims.dart';
import '../../../core/local_database.dart';
import '../../../core/providers.dart';

part 'session.g.dart';

/// Where a user stands: signed out, at an onboarding step of 10 §10.3, or home.
enum Stage { signedOut, dob, guardian, consents, nickname, confirmOwner, home }

/// The `next_step` of verify and `GET /me` (ASM-395).
Stage stageOf(String nextStep) => switch (nextStep) {
  'dob' => Stage.dob,
  'guardian' => Stage.guardian,
  'consents' => Stage.consents,
  'nickname' => Stage.nickname,
  'confirm_owner' => Stage.confirmOwner,
  _ => Stage.home,
};

@Riverpod(keepAlive: true)
class Session extends _$Session {
  @override
  Stage build() => Stage.signedOut;

  /// Data another account kept on this phone never shows to this one (DEC-065 item 15).
  Future<void> signedIn(LoggedIn done) async {
    await ref.read(tokenStoreProvider).save(access: done.accessToken, refresh: done.refreshToken);
    final user = Claims.fromToken(done.accessToken)?.userId;
    final local = ref.read(localDatabaseProvider);
    await (user == null ? local.forgetAll() : local.forgetOthers(user));
    state = stageOf(done.nextStep.value);
  }

  void moveTo(String nextStep) => state = stageOf(nextStep);

  /// New tokens for the account as it is now, e.g. the user scope right after activation
  /// (ASM-395 d) or after the AUTH-13 answer (ASM-400). False when the server refused.
  Future<bool> refreshTokens() async {
    final tokens = ref.read(tokenStoreProvider);
    final token = await tokens.refreshToken();
    final pair = token == null ? null : await (await ref.read(refresherProvider.future))(token);
    if (pair == null) {
      return false;
    }
    await tokens.save(access: pair.access, refresh: pair.refresh);
    return true;
  }

  /// At start: a stored session resumes at the step `GET /me` names; otherwise signed out.
  Future<void> resume() async {
    if (!await refreshTokens()) {
      return;
    }
    try {
      final me = await (await ref.read(apiProvider.future)).getProfileApi().readMe();
      moveTo(me.data!.nextStep.value);
    } on Exception {
      state = Stage.signedOut;
    }
  }

  /// Also when the session is revoked. Drafts and everything else kept on the device go with
  /// it, so the next member on this phone never sees them (DEC-065 item 15).
  Future<void> signOut() async {
    await ref.read(tokenStoreProvider).clear();
    await ref.read(localDatabaseProvider).forgetAll();
    state = Stage.signedOut;
  }
}
