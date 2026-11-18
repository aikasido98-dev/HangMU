import 'package:hangmu_api/hangmu_api.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';
import 'package:uuid/uuid.dart';

import '../../../core/api_failure.dart';
import '../../../core/providers.dart';
import '../../auth/application/session.dart';

part 'account.g.dart';

/// AUTH-10: the owner's number and birth date, half hidden by the server (ASM-397).
@riverpod
Future<Account> myAccount(Ref ref) async {
  final api = await ref.watch(apiProvider.future);
  return (await apiCall(() => api.getAuthApi().readMyAccount())).data!;
}

/// AUTH-11: active sessions, most recently used first; `current` is this phone.
@riverpod
Future<List<SessionListDataInner>> mySessions(Ref ref) async {
  final api = await ref.watch(apiProvider.future);
  return (await apiCall(() => api.getAuthApi().listMySessions())).data!.data;
}

@Riverpod(keepAlive: true)
class AccountActions extends _$AccountActions {
  @override
  void build() {}

  Future<AuthApi> get _auth async => (await ref.read(apiProvider.future)).getAuthApi();

  /// AUTH-11: one other phone signs out (HM-AUTH-012).
  Future<void> endSession(String id) async {
    final auth = await _auth;
    await apiCall(() => auth.endMySession(sessionId: id));
    ref.invalidate(mySessionsProvider);
  }

  /// AUTH-11: every other phone signs out (AC-AUTH-03).
  Future<void> endOthers() async {
    final auth = await _auth;
    await apiCall(() => auth.endMySessions(scope: 'others'));
    ref.invalidate(mySessionsProvider);
  }

  /// This phone signs out; locally it is signed out even when the call fails.
  Future<void> logout() async {
    try {
      await (await _auth).logout();
    } on Exception {
      // the session ends anyway when its tokens expire
    }
    await ref.read(sessionProvider.notifier).signOut();
  }

  /// AUTH-14 step 1: a code to the new number and one to the current number (HM-AUTH-015).
  Future<PhoneChangePair> startPhoneChange(String newPhone) async {
    final auth = await _auth;
    final started = await apiCall(
      () => auth.startPhoneChange(
        idempotencyKey: const Uuid().v4(),
        startPhoneChangeRequest: StartPhoneChangeRequest(newPhone: newPhone),
      ),
    );
    return started.data!.challengeIds;
  }

  /// AUTH-14 step 2: both codes; every other session ends (TC-AUTH-011).
  Future<void> finishPhoneChange(PhoneChangePair ids, {required String fresh, required String old}) async {
    final auth = await _auth;
    await apiCall(
      () => auth.verifyPhoneChange(
        idempotencyKey: const Uuid().v4(),
        verifyPhoneChangeRequest: VerifyPhoneChangeRequest(
          challengeIds: ids,
          codes: VerifyPhoneChangeRequestCodes(new_: fresh, old: old),
        ),
      ),
    );
    ref
      ..invalidate(myAccountProvider)
      ..invalidate(mySessionsProvider);
  }
}
