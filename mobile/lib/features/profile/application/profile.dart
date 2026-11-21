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
