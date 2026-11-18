import 'package:hangmu_api/hangmu_api.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';
import 'package:uuid/uuid.dart';

import '../../../core/api_failure.dart';
import '../../../core/providers.dart';
import '../../auth/application/session.dart';

part 'onboarding.g.dart';

/// The onboarding calls of 10 §10.3 mục 1; each answer moves the session to the step the server
/// names next (ASM-395), so the order lives on the server only.
@Riverpod(keepAlive: true)
class Onboarding extends _$Onboarding {
  @override
  void build() {}

  Future<HangmuApi> get _api => ref.read(apiProvider.future);

  Session get _session => ref.read(sessionProvider.notifier);

  /// AUTH-08: once per account; under 16 the next step is the guardian flow (HM-AUTH-503).
  Future<void> identity(String fullName, DateTime born) async {
    final api = await _api;
    final body = SetMyIdentityRequest(fullName: fullName, birthDate: born);
    final done = await apiCall(
      () => api.getAuthApi().setMyIdentity(
        idempotencyKey: const Uuid().v4(),
        setMyIdentityRequest: body,
      ),
    );
    _session.moveTo(done.data!.nextStep.value);
  }
}
