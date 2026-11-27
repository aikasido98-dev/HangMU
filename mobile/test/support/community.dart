/// Posts, comments and pages as the API of 12.6 sends them. Names and texts are fictional.
library;

const authorId = '0190a8f2-0000-7000-8000-000000000002';

/// The member signed in by the harness (`adult`, `me()`).
const meId = '0190a8f2-0000-7000-8000-000000000001';

Map<String, Object?> author({String id = authorId, String nickname = 'Fan.Bac'}) => {
  'id': id,
  'nickname': nickname,
  'avatar_preset': 'avatar-02',
};

/// A published post seen by someone other than its author: no version, no created_at.
Map<String, Object?> post(
  String id, {
  String body = 'Hàng thủ chơi chắc chắn hôm nay.',
  Map<String, Object?>? by,
  Map<String, Object?> changes = const {},
}) => {
  'id': id,
  'author': by ?? author(),
  'body': body,
  'status': 'published',
  'audience_restriction': 'all',
  'comments_locked': false,
  'comment_count': 2,
  'reaction_count': 3,
  'liked': false,
  'published_at': '2026-11-24T08:00:00.000Z',
  'edited_at': null,
  ...changes,
};

Map<String, Object?> comment(
  String id,
  String postId, {
  String body = 'Đồng ý với bạn.',
  String? parent,
  Map<String, Object?> changes = const {},
}) => {
  'id': id,
  'post_id': postId,
  'parent_comment_id': parent,
  'kind': 'comment',
  'author': author(),
  'body': body,
  'status': 'published',
  'audience_restriction': 'all',
  'reply_count': 0,
  'reaction_count': 0,
  'liked': false,
  'created_at': '2026-11-24T08:05:00.000Z',
  'edited_at': null,
  ...changes,
};

Map<String, Object?> page(List<Map<String, Object?>> data, {String? next}) => {
  'data': data,
  'next_cursor': next,
  'has_more': next != null,
};

/// A post of the member signed in, as its author reads it: with `version` and `created_at`.
Map<String, Object?> myPost(String id, {Map<String, Object?> changes = const {}}) => post(
  id,
  by: author(id: meId, nickname: 'Quy.Do'),
  changes: {'version': 1, 'created_at': DateTime.now().toUtc().toIso8601String(), ...changes},
);
