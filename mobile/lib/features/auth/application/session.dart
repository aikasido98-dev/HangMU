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

  Future<void> signOut() async {
    await ref.read(tokenStoreProvider).clear();
    state = Stage.signedOut;
  }
}
