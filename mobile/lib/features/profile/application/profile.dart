import 'package:dio/dio.dart';
import 'package:hangmu_api/hangmu_api.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../../core/api_failure.dart';
import '../../../core/providers.dart';

part 'profile.g.dart';

/// PROF-01: the caller's whole profile with its levels and counts (GET /me, 11 §11.6).
@riverpod
Future<Me> myProfile(Ref ref) async {
  final api = await ref.watch(apiProvider.future);
  return (await apiCall(() => api.getProfileApi().readMe())).data!;
}

/// PROF-03 and PRIV-01: one `PATCH /me` with only what changed, under If-Match of the version the
/// screen loaded (11 §11.6, TC-PROF-006). Sent as a plain map, because JSON Merge Patch clears a
/// field with `null` and the generated model leaves nulls out (HM-API-202).
@Riverpod(keepAlive: true)
class ProfileEditor extends _$ProfileEditor {
  @override
  void build() {}

  Future<Me> save(int version, Map<String, Object?> changes) async {
    final api = await ref.read(apiProvider.future);
    final saved = await apiCall(
      () => api.dio.patch<Map<String, Object?>>(
        '/me',
        data: changes,
        options: Options(headers: {'If-Match': '"v$version"'}),
      ),
    );
    ref.invalidate(myProfileProvider);
    return Me.fromJson(saved.data!);
  }
}

/// PROF-02: another member's profile as the server filtered it (GET /users/{id}, DEC-064 item 3).
@riverpod
Future<Profile> memberProfile(Ref ref, String id) async {
  final api = await ref.watch(apiProvider.future);
  return (await apiCall(() => api.getProfileApi().readProfile(userId: id))).data!;
}

/// Follow and unfollow (HM-PROF-201): both idempotent, so a retry is safe (HM-UX-004).
@Riverpod(keepAlive: true)
class Following extends _$Following {
  @override
  void build() {}

  Future<void> set(String id, {required bool following}) async {
    final profiles = (await ref.read(apiProvider.future)).getProfileApi();
    await apiCall(
      () => following ? profiles.followUser(userId: id) : profiles.unfollowUser(userId: id),
    );
    ref
      ..invalidate(memberProfileProvider(id))
      ..invalidate(myProfileProvider);
  }
}
