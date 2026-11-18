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

  /// The documents in force, by type: version and Markdown text (20 §20.6).
  Future<Map<String, ({String version, String content})>> documents() async {
    final api = await _api;
    final current = await apiCall(() => api.getPrivacyApi().currentLegalDocuments());
    return {
      for (final doc in current.data!.data)
        doc.docType: (version: doc.version, content: doc.contentMd),
    };
  }

  /// AUTH-09 (HM-PRIV-512): the three consents the service needs, at the versions shown, and
  /// analytics only when switched on; `GET /me` then names the next step.
  Future<void> consents(Map<String, String> versions, {required bool analytics}) async {
    final api = await _api;
    final appVersion = ref.read(appConfigProvider).appVersion;
    Future<void> grant(String type, String? version) => apiCall(
      () => api.getPrivacyApi().changeMyConsent(
        consentType: type,
        xAppVersion: appVersion,
        changeMyConsentRequest: ChangeMyConsentRequest(
          action: ChangeMyConsentRequestActionEnum.grant,
          documentVersion: version,
          surface: 'AUTH-09',
        ),
      ),
    );
    await grant('terms', versions['terms']);
    await grant('community_standards', versions['community_standards']);
    await grant('privacy_notice', versions['privacy']);
    if (analytics) {
      await grant('analytics', null);
    }
    final me = await apiCall(() => api.getProfileApi().readMe());
    _session.moveTo(me.data!.nextStep.value);
  }

  /// AUTH-03 live check (`GET /nicknames/availability`): yes or no, never why (11 §11.6).
  Future<bool> available(String nickname) async {
    final api = await _api;
    final answer = await apiCall(() => api.getProfileApi().nicknameAvailability(nickname: nickname));
    return answer.data!.available;
  }

  /// AUTH-03: the nickname that ends onboarding (HM-AUTH-009). The account is now active, so
  /// the tokens are refreshed for the user scope (ASM-395 d); the avatar is the server's pick
  /// until the preset images exist (DEC-061 mục 5).
  Future<void> nickname(String nickname) async {
    final api = await _api;
    final me = await apiCall(
      () => api.getProfileApi().updateMe(
        ifMatch: '"v0"',
        updateMeRequest: UpdateMeRequest(nickname: nickname),
      ),
    );
    await _session.refreshTokens();
    _session.moveTo(me.data!.nextStep.value);
  }

  /// AUTH-13: the account behind a recycled number (HM-AUTH-016); either answer is followed by
  /// a refresh, which signs in to the right account (ASM-400).
  Future<void> owner({required bool mine}) async {
    final api = await _api;
    final decision = mine
        ? ConfirmOwnerRequestDecisionEnum.mine
        : ConfirmOwnerRequestDecisionEnum.notMine;
    await apiCall(
      () => api.getAuthApi().confirmOwner(
        idempotencyKey: const Uuid().v4(),
        confirmOwnerRequest: ConfirmOwnerRequest(decision: decision),
      ),
    );
    await _session.refreshTokens();
    final me = await apiCall(() => api.getProfileApi().readMe());
    _session.moveTo(me.data!.nextStep.value);
  }

  /// The account AUTH-13 asks about: its nickname (GET /me in the owner-check scope).
  Future<String?> askedAbout() async {
    final api = await _api;
    return (await apiCall(() => api.getProfileApi().readMe())).data!.nickname;
  }
}
