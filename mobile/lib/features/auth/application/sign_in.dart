import 'package:hangmu_api/hangmu_api.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';
import 'package:uuid/uuid.dart';

import '../../../core/api_failure.dart';
import '../../../core/providers.dart';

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
}
