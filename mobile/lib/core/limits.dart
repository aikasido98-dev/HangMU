import 'package:riverpod_annotation/riverpod_annotation.dart';

import 'providers.dart';

part 'limits.g.dart';

/// Parameters the server sends in `GET /config` `values` (DEC-064 item 10). The app never
/// hard-codes them (AGENTS.md); the server checks every write anyway.
class Limits {
  const Limits(this.values);

  final Map<String, Object?> values;

  int _int(String key) => (values[key]! as num).toInt();

  int get nicknameMin => _int('prof.nickname.min_chars');
  int get nicknameMax => _int('prof.nickname.max_chars');
  int get bioMax => _int('prof.bio.max_chars');
  int get favoriteMax => _int('prof.favorite_text.max_chars');
  int get fanSinceMinYear => _int('prof.fan_since.min_year');
  int get followMax => _int('prof.follow.max_following');
  List<String> get avatarPresets =>
      (values['media.avatar.preset_ids']! as List<Object?>).cast<String>();
}

@Riverpod(keepAlive: true)
Future<Limits> limits(Ref ref) async {
  final api = await ref.watch(apiProvider.future);
  final config = await api.getPlatformApi().getConfig();
  return Limits(config.data!.values);
}
