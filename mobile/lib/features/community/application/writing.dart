import 'package:drift/drift.dart' show Value;
import 'package:hangmu_api/hangmu_api.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';
import 'package:uuid/uuid.dart';

import '../../../core/api_failure.dart';
import '../../../core/claims.dart';
import '../../../core/local_database.dart';
import 'community.dart';

part 'writing.g.dart';

/// Slots of drafts (12 §12.10): a new post, the edit of a post, a comment, a reply.
String postSlot() => 'post';
String editSlot(String postId) => 'edit:$postId';
String commentSlot(String postId) => 'comment:$postId';
String replySlot(String commentId) => 'reply:$commentId';

/// Drafts on the device and the Idempotency-Key of what is sent (DEC-065 items 13 and 15). A
/// text goes with the key it was first sent with, so a resend after a timeout or a lost answer
/// gets the first post back (AC-COMM-01) whether the app was closed in between or not; a different
/// text gets a new key. The draft goes once the server took the text.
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
    if (row?.sentKey != null && row!.sentBody == body) {
      return row.sentKey!;
    }
    final key = const Uuid().v4();
    if (user != null) {
      final now = DateTime.now().toUtc();
      await _db.keep(
        DraftsCompanion.insert(
          userId: user,
          slot: slot,
          body: body,
          updatedAt: now,
          sentKey: Value(key),
          sentBody: Value(body),
        ),
      );
    }
    return key;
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

  /// COMM-02: a new post; 201 with the post, maybe waiting for a moderator (R10, R40).
  Future<Post> publish(String body, List<String> mentions) async {
    final key = await _drafts.keyFor(postSlot(), body);
    final api = await _api;
    final sent = CreatePostRequest(body: body, mentionUserIds: mentions);
    final post = (await apiCall(() => api.createPost(idempotencyKey: key, createPostRequest: sent)))
        .data!;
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

  /// COMM-03 and COMM-04: a comment, or a reply to [parentId] (R3), sent with its draft's key.
  Future<Comment> comment(String postId, String slot, String body, {String? parentId}) async {
    final key = await _drafts.keyFor(slot, body);
    final api = await _api;
    final sent = CreateCommentRequest(body: body, parentCommentId: parentId);
    final made = (await apiCall(
      () => api.createComment(postId: postId, idempotencyKey: key, createCommentRequest: sent),
    )).data!;
    await _drafts.sent(slot);
    ref
      ..invalidate(threadProvider(postId))
      ..invalidate(postDetailProvider(postId));
    if (made.parentCommentId != null) {
      ref.invalidate(repliesProvider(made.parentCommentId!));
    }
    return made;
  }

  Future<void> deleteComment(Comment comment) async {
    final api = await _api;
    await apiCall(() => api.deleteComment(commentId: comment.id));
    ref
      ..invalidate(threadProvider(comment.postId))
      ..invalidate(postDetailProvider(comment.postId));
    if (comment.parentCommentId != null) {
      ref.invalidate(repliesProvider(comment.parentCommentId!));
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
