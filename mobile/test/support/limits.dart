import 'package:hangmu/core/limits.dart';

/// The registry values the server sends in GET /config `values` (docs/config/registry.yaml).
const testLimits = Limits(
  {
    'prof.nickname.min_chars': 3,
    'prof.nickname.max_chars': 30,
    'prof.bio.max_chars': 160,
    'prof.favorite_text.max_chars': 50,
    'prof.fan_since.min_year': 1900,
    'prof.follow.max_following': 5000,
    'media.avatar.preset_ids': ['avatar-01', 'avatar-02', 'avatar-03', 'avatar-04'],
  },
  flags: {'feature.pred.enabled': false},
);
