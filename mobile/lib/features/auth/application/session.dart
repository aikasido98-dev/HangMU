import 'package:hangmu_api/hangmu_api.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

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

  Future<void> signedIn(LoggedIn done) async {
    await ref.read(tokenStoreProvider).save(access: done.accessToken, refresh: done.refreshToken);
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

  Future<void> signOut() async {
    await ref.read(tokenStoreProvider).clear();
    state = Stage.signedOut;
  }
}
