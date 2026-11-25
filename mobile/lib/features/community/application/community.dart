import 'package:hangmu_api/hangmu_api.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../../core/api_failure.dart';
import '../../../core/providers.dart';

part 'community.g.dart';

/// One page of a list read by keyset cursor (12.6), with the comment a page of replies hangs
/// under. A page never repeats nor skips an item: the cursor names only the last key read (R17).
class Paged<T> {
  const Paged(this.items, this.next, {this.parent});

  final List<T> items;
  final String? next;
  final Comment? parent;

  bool get hasMore => next != null;

  Paged<T> then(List<T> more, String? next) => Paged([...items, ...more], next, parent: parent);

  Paged<T> map(T Function(T item) change) =>
      Paged(items.map(change).toList(), next, parent: parent);
}

Future<CommunityApi> communityApi(Ref ref) async =>
    (await ref.watch(apiProvider.future)).getCommunityApi();

/// Reads the next page of a list once at a time.
class _Pager<T> {
  bool _busy = false;

  Future<Paged<T>?> next(Paged<T>? current, Future<Paged<T>> Function(String? cursor) page) async {
    if (current == null || !current.hasMore || _busy) {
      return null;
    }
    _busy = true;
    try {
      final read = await page(current.next);
      return current.then(read.items, read.next);
    } finally {
      _busy = false;
    }
  }
}

/// COMM-01: the feed of one filter, `latest` or `following`, newest first (R17, R19).
@riverpod
class Feed extends _$Feed {
  final _pager = _Pager<Post>();

  Future<void> more() async {
    final next = await _pager.next(state.value, page);
    if (next != null) {
      state = AsyncData(next);
    }
  }

  @override
  Future<Paged<Post>> build(String filter) => page(null);

  Future<Paged<Post>> page(String? cursor) async {
    final api = await communityApi(ref);
    final found = (await apiCall(() => api.listFeed(filter: filter, cursor: cursor))).data!;
    return Paged(found.data, found.nextCursor);
  }

  /// A post changed here (a like, an edit) shows changed in the list at once.
  void put(Post post) =>
      state = AsyncData(state.requireValue.map((p) => p.id == post.id ? post : p));
}

/// The Home block "Bài mới trong cộng đồng": the newest posts (P-E NAV-02, 12.5).
@riverpod
Future<List<Post>> latestPosts(Ref ref, int count) async {
  final api = await communityApi(ref);
  return (await apiCall(() => api.listFeed(filter: 'latest', limit: count))).data!.data;
}

/// COMM-03: one post; 404 when it does not show to this member (R16, HM-NAV-008).
@riverpod
Future<Post> postDetail(Ref ref, String id) async {
  final api = await communityApi(ref);
  return (await apiCall(() => api.readPost(postId: id))).data!;
}

/// PROF-01 and PROF-02: one member's posts (HM-COMM-122); the owner also sees those waiting.
@riverpod
class MemberPosts extends _$MemberPosts {
  final _pager = _Pager<Post>();

  Future<void> more() async {
    final next = await _pager.next(state.value, page);
    if (next != null) {
      state = AsyncData(next);
    }
  }

  @override
  Future<Paged<Post>> build(String userId) => page(null);

  Future<Paged<Post>> page(String? cursor) async {
    final api = await communityApi(ref);
    final found = (await apiCall(() => api.listMemberPosts(userId: userId, cursor: cursor))).data!;
    return Paged(found.data, found.nextCursor);
  }
}

/// COMM-03: the top-level comments of a post, oldest first, with tombstones and placeholders.
@riverpod
class Thread extends _$Thread {
  final _pager = _Pager<Comment>();

  Future<void> more() async {
    final next = await _pager.next(state.value, page);
    if (next != null) {
      state = AsyncData(next);
    }
  }

  @override
  Future<Paged<Comment>> build(String postId) => page(null);

  Future<Paged<Comment>> page(String? cursor) async {
    final api = await communityApi(ref);
    final found = (await apiCall(() => api.listComments(postId: postId, cursor: cursor))).data!;
    return Paged(found.data, found.nextCursor);
  }
}

/// COMM-04: the replies of a top-level comment, with that comment in the form it appears in.
@riverpod
class Replies extends _$Replies {
  final _pager = _Pager<Comment>();

  Future<void> more() async {
    final next = await _pager.next(state.value, page);
    if (next != null) {
      state = AsyncData(next);
    }
  }

  @override
  Future<Paged<Comment>> build(String commentId) => page(null);

  Future<Paged<Comment>> page(String? cursor) async {
    final api = await communityApi(ref);
    final found = (await apiCall(() => api.listReplies(commentId: commentId, cursor: cursor)))
        .data!;
    return Paged(found.data, found.nextCursor, parent: found.parent);
  }
}
