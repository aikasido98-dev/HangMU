import 'package:hangmu_api/hangmu_api.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';
import 'package:uuid/uuid.dart';

import '../../../core/api_failure.dart';
import '../../../core/providers.dart';
import 'session.dart';

part 'sign_in.g.dart';

/// A code was sent to [phone]; a new one may be asked from [resendAt] (AUTH-05).
class Challenge {
  const Challenge(this.phone, this.id, this.resendAt);

  final String phone;
  final String id;
  final DateTime resendAt;
}

/// AUTH-02: one call for sign-up and sign-in (HM-AUTH-001); the reply is the same whether the
/// number has an account or not (HM-AUTH-003).
@Riverpod(keepAlive: true)
class SignIn extends _$SignIn {
  @override
  Challenge? build() => null;

  Future<void> start(String phone, String? invite) async {
    final api = await ref.read(apiProvider.future);
    final installation = await ref.read(installationIdProvider.future);
    final body = OtpStart(phone: phone, inviteCode: invite, installationId: installation);
    final started = await apiCall(
      () => api.getAuthApi().startOtp(
        idempotencyKey: const Uuid().v4(),
        xInstallationId: installation,
        otpStart: body,
      ),
    );
    final challenge = started.data!;
    final wait = Duration(seconds: challenge.resendAfterSeconds);
    state = Challenge(phone, challenge.challengeId, DateTime.now().add(wait));
  }

  /// AUTH-05: a right code signs in and the session moves to its next step (10 §10.3 mục 1).
  Future<void> verify(String code) async {
    final challenge = state!;
    final api = await ref.read(apiProvider.future);
    final installation = await ref.read(installationIdProvider.future);
    final config = ref.read(appConfigProvider);
    final device = OtpVerifyDevice(
      platform: OtpVerifyDevicePlatformEnum.values.byName(config.platform),
      appVersion: config.appVersion,
    );
    final body = OtpVerify(
      challengeId: challenge.id,
      code: code,
      installationId: installation,
      device: device,
    );
    final done = await apiCall(() => api.getAuthApi().verifyOtp(otpVerify: body));
    await ref.read(sessionProvider.notifier).signedIn(done.data!);
  }

  /// A new code for the same number; the old one stops working (AC-AUTH-02).
  Future<void> resend() async {
    final challenge = state!;
    final api = await ref.read(apiProvider.future);
    final installation = await ref.read(installationIdProvider.future);
    final resent = await apiCall(
      () => api.getAuthApi().resendOtp(
        idempotencyKey: const Uuid().v4(),
        xInstallationId: installation,
        otpResend: OtpResend(challengeId: challenge.id),
      ),
    );
    final wait = Duration(seconds: resent.data!.resendAfterSeconds);
    state = Challenge(challenge.phone, resent.data!.challengeId, DateTime.now().add(wait));
  }
}
