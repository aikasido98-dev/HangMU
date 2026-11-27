import 'package:dio/dio.dart' show Response;
import 'package:drift/drift.dart' show Value;
import 'package:hangmu_api/hangmu_api.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';
import 'package:uuid/uuid.dart';

import '../../../core/api_failure.dart';
import '../../../core/claims.dart';
import '../../../core/local_database.dart';
import 'community.dart';

part 'writing.g.dart';

/// Slots of drafts (12 §12.10): a new post, the edit of a post, a comment, a reply, the edit of a
/// comment.
String postSlot() => 'post';
String editSlot(String postId) => 'edit:$postId';
String commentSlot(String postId) => 'comment:$postId';
String replySlot(String commentId) => 'reply:$commentId';
String commentEditSlot(String commentId) => 'edit-comment:$commentId';

/// Drafts on the device and the Idempotency-Key of what is sent (DEC-065 items 13 and 15, DEC-066).
/// What is sent goes with the key it was first sent with, so a resend after a timeout or a lost
/// answer gets the first post back (AC-COMM-01) whether the app was closed in between or not. The
/// key stays even when the text changed, until the server answered for good: a text that did reach
/// the server comes back IDEMPOTENCY_KEY_REUSED instead of being posted twice. The draft goes once
/// the server took the text.
@Riverpod(keepAlive: true)
class Drafting extends _$Drafting {
  @override
  void build() {}

  LocalDatabase get _db => ref.read(localDatabaseProvider);
  String? get _user => ref.read(claimsProvider)?.userId;

  Future<String?> load(String slot) async {
    final user = _user;
    return user == null ? null : (await _db.draftOf(user, slot))?.body;
  }

  Future<void> save(String slot, String body) async {
    final user = _user;
    if (user == null) {
      return;
    }
    final row = await _db.draftOf(user, slot);
    if (body.trim().isEmpty && row?.sentKey == null) {
      return _db.drop(user, slot);
    }
    await _db.keep(
      DraftsCompanion.insert(
        userId: user,
        slot: slot,
        body: body,
        updatedAt: DateTime.now().toUtc(),
        sentKey: Value(row?.sentKey),
        sentBody: Value(row?.sentBody),
      ),
    );
  }

  Future<String> keyFor(String slot, String body) async {
    final user = _user;
    final row = user == null ? null : await _db.draftOf(user, slot);
    final key = row?.sentKey ?? const Uuid().v4();
    if (user != null) {
      await _db.keep(
        DraftsCompanion.insert(
          userId: user,
          slot: slot,
          body: body,
          updatedAt: DateTime.now().toUtc(),
          sentKey: Value(key),
          sentBody: Value(body),
        ),
      );
    }
    return key;
  }

  /// The server answered for good without taking the text (a stored 400, 404 or 422): the text
  /// stays, and the next send gets a new key.
  Future<void> settled(String slot) async {
    final user = _user;
    final row = user == null ? null : await _db.draftOf(user, slot);
    if (row == null) {
      return;
    }
    await _db.keep(
      DraftsCompanion.insert(
        userId: row.userId,
        slot: slot,
        body: row.body,
        updatedAt: DateTime.now().toUtc(),
        sentKey: const Value(null), // an upsert keeps the columns it is not given
        sentBody: const Value(null),
      ),
    );
  }

  Future<void> sent(String slot) async {
    final user = _user;
    if (user != null) {
      await _db.drop(user, slot);
    }
  }
}

/// Every write of the community (12.6). Lists that show what changed are refreshed.
@Riverpod(keepAlive: true)
class Writing extends _$Writing {
  @override
  void build() {}

  Future<CommunityApi> get _api => communityApi(ref);
  Drafting get _drafts => ref.read(draftingProvider.notifier);

  /// Sends what [slot] holds under its key; an answer the server stored frees the key (DEC-066).
  Future<Response<T>> _keyed<T>(
    String slot,
    String body,
    Future<Response<T>> Function(String key) send,
  ) async {
    final key = await _drafts.keyFor(slot, body);
    try {
      return await apiCall(() => send(key));
    } on ApiFailure catch (failure) {
      if (failure.stored) {
        await _drafts.settled(slot);
      }
      rethrow;
    }
  }

  /// COMM-02: a new post; 201 with the post, maybe waiting for a moderator (R10, R40).
  Future<Post> publish(String body, List<String> mentions) async {
    final api = await _api;
    final sent = CreatePostRequest(body: body, mentionUserIds: mentions);
    final post = (await _keyed(
      postSlot(),
      body,
      (key) => api.createPost(idempotencyKey: key, createPostRequest: sent),
    )).data!;
    await _drafts.sent(postSlot());
    ref
      ..invalidate(feedProvider)
      ..invalidate(latestPostsProvider)
      ..invalidate(memberPostsProvider);
    return post;
  }

  /// COMM-02 in edit mode, under If-Match of the version shown (R5).
  Future<Post> edit(Post post, String body, List<String> mentions) async {
    final api = await _api;
    final sent = EditPostRequest(body: body, mentionUserIds: mentions);
    final edited = (await apiCall(
      () => api.editPost(postId: post.id, ifMatch: '"v${post.version}"', editPostRequest: sent),
    )).data!;
    await _drafts.sent(editSlot(post.id));
    ref
      ..invalidate(postDetailProvider(post.id))
      ..invalidate(feedProvider)
      ..invalidate(memberPostsProvider);
    return edited;
  }

  Future<void> deletePost(String id) async {
    final api = await _api;
    await apiCall(() => api.deletePost(postId: id));
    ref
      ..invalidate(feedProvider)
      ..invalidate(latestPostsProvider)
      ..invalidate(memberPostsProvider);
  }

  /// COMM-03 and COMM-04: a comment, or a reply to [parentId] (R3), sent with its draft's key. A
  /// reply to a reply hangs under its top-level comment; the server adds the mention (R3).
  Future<Comment> comment(
    String postId,
    String slot,
    String body, {
    String? parentId,
    List<String> mentions = const [],
  }) async {
    final api = await _api;
    final sent = CreateCommentRequest(
      body: body,
      parentCommentId: parentId,
      mentionUserIds: mentions,
    );
    final made = (await _keyed(
      slot,
      body,
      (key) => api.createComment(postId: postId, idempotencyKey: key, createCommentRequest: sent),
    )).data!;
    await _drafts.sent(slot);
    _changed(postId, made.parentCommentId);
    return made;
  }

  /// The author's edit of a comment within the window, under If-Match of the version shown (R5).
  Future<Comment> editComment(Comment comment, String body, List<String> mentions) async {
    final api = await _api;
    final sent = EditCommentRequest(body: body, mentionUserIds: mentions);
    final edited = (await apiCall(
      () => api.editComment(
        commentId: comment.id,
        ifMatch: '"v${comment.version}"',
        editCommentRequest: sent,
      ),
    )).data!;
    await _drafts.sent(commentEditSlot(comment.id));
    _changed(comment.postId, comment.parentCommentId);
    return edited;
  }

  Future<void> deleteComment(Comment comment) async {
    final api = await _api;
    await apiCall(() => api.deleteComment(commentId: comment.id));
    _changed(comment.postId, comment.parentCommentId);
  }

  void _changed(String postId, String? parentId) {
    ref
      ..invalidate(threadProvider(postId))
      ..invalidate(postDetailProvider(postId));
    if (parentId != null) {
      ref.invalidate(repliesProvider(parentId));
    }
  }

  /// Like or take it back (R8); both are idempotent, so a retry is safe (HM-UX-004).
  Future<ReactionState> like(String type, String id, {required bool liked}) async {
    final api = await _api;
    final answer = await apiCall(
      () => liked
          ? api.likeTarget(
              targetType: type,
              targetId: id,
              likeTargetRequest: LikeTargetRequest(
                reactionType: LikeTargetRequestReactionTypeEnum.like,
              ),
            )
          : api.unlikeTarget(targetType: type, targetId: id),
    );
    return answer.data!;
  }

  Future<List<MemberSummary>> likers(String type, String id) async {
    final api = await _api;
    return (await apiCall(() => api.listLikers(targetType: type, targetId: id))).data!.data;
  }

  /// "@" in a composer: members whose nickname starts with [query] (R7, R44).
  Future<List<Author>> candidates(String query, {String? postId}) async {
    final api = await _api;
    final found = await apiCall(() => api.listMentionCandidates(q: query, postId: postId));
    return found.data!.data;
  }
}
