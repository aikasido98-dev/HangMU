import 'package:hangmu_api/hangmu_api.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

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
}
