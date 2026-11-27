import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:hangmu_api/hangmu_api.dart';

import '../../../core/api_failure.dart';
import '../../../core/claims.dart';
import '../../../core/limits.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../application/community.dart';
import '../application/rules.dart';
import '../application/writing.dart';
import 'comment_composer.dart';
import 'comment_tile.dart';
import 'post_card.dart';
import 'sheets.dart';
import 'unavailable.dart';
import 'write_failure.dart';

/// COMM-03 (12.5, P-E E.9.1): the post with its likes, then its top-level comments oldest first,
/// read by cursor; the composer stays at the foot. A post that does not show to this member, for
/// whatever reason, says one thing (HM-NAV-008). Its author sees the banner of a post that waits
/// (R14), edits within the window and deletes after a confirmation (HM-COMM-120).
class PostScreen extends ConsumerStatefulWidget {
  const PostScreen(this.id, {super.key});

  final String id;

  @override
  ConsumerState<PostScreen> createState() => _PostScreenState();
}

class _PostScreenState extends ConsumerState<PostScreen> {
  final _focus = FocusNode();
  Target? _editing;

  @override
  void dispose() {
    _focus.dispose();
    super.dispose();
  }

  void _say(String message) =>
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(message)));

  Future<void> _deleteComment(Comment comment) async {
    final text = AppLocalizations.of(context);
    if (!await confirmDelete(context, text.deleteCommentQuestion, text.deleteCommentEffect)) {
      return;
    }
    try {
      await ref.read(writingProvider.notifier).deleteComment(comment);
    } on ApiFailure catch (failure) {
      if (mounted) {
        _say(writeFailure(text, failure, ref));
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    final post = ref.watch(postDetailProvider(widget.id));
    return Scaffold(
      appBar: AppBar(title: Text(text.postTitle)),
      body: post.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (error, _) => ApiFailure.of(error).code == 'NOT_FOUND'
            ? const Unavailable()
            : Center(
                child: TextButton(
                  onPressed: () => ref.invalidate(postDetailProvider(widget.id)),
                  child: Text('${text.networkError} ${text.retry}'),
                ),
              ),
        data: (post) => Column(
          children: [
            Expanded(child: _thread(text, post)),
            _foot(text, post),
          ],
        ),
      ),
    );
  }

  Widget _thread(AppLocalizations text, Post post) {
    final thread = ref.watch(threadProvider(post.id));
    final me = ref.watch(claimsProvider);
    final window = ref.watch(limitsProvider).value?.editWindowMinutes;
    final open = post.status == ContentStatus.published && !post.commentsLocked;
    final writes = open && !(me?.readsOnly ?? true);
    return RefreshIndicator(
      onRefresh: () {
        ref.invalidate(threadProvider(post.id));
        return ref.refresh(postDetailProvider(post.id).future);
      },
      child: NotificationListener<ScrollNotification>(
        onNotification: (scroll) {
          if (scroll.metrics.extentAfter < 400) {
            ref.read(threadProvider(post.id).notifier).more();
          }
          return false;
        },
        child: ListView(
          physics: const AlwaysScrollableScrollPhysics(),
          children: [
            PostCard(
              post,
              full: true,
              onLikers: () => showLikers(context, 'post', post.id),
              onDeleted: () => context.pop(),
            ),
            ...thread.when(
              loading: () => [
                const Padding(
                  padding: EdgeInsets.all(24),
                  child: Center(child: CircularProgressIndicator()),
                ),
              ],
              error: (_, _) => [
                TextButton(
                  onPressed: () => ref.invalidate(threadProvider(post.id)),
                  child: Text('${text.networkError} ${text.retry}'),
                ),
              ],
              data: (page) => [
                if (page.items.isEmpty && open)
                  Padding(padding: const EdgeInsets.all(24), child: Text(text.noComments)),
                for (final comment in page.items)
                  CommentTile(
                    comment,
                    key: ValueKey(comment.id),
                    onReplies: () => context.push('/post/${post.id}/c/${comment.id}'),
                    onReply: writes
                        ? () => context.push('/post/${post.id}/c/${comment.id}?reply=1')
                        : null,
                    onEdit: writes && canEdit(comment.createdAt, comment.status, window)
                        ? () {
                            setState(() => _editing = Target.edit(post.id, comment));
                            _focus.requestFocus();
                          }
                        : null,
                    onDelete: canDelete(comment.status) ? () => _deleteComment(comment) : null,
                    onLikers: () => showLikers(context, 'comment', comment.id),
                  ),
              ],
            ),
            const SizedBox(height: 24),
          ],
        ),
      ),
    );
  }

  Widget _foot(AppLocalizations text, Post post) {
    final me = ref.watch(claimsProvider);
    final note = switch (post) {
      _ when me?.readsOnly ?? false => text.composerAgeRestricted,
      Post(commentsLocked: true) => text.commentsLocked,
      Post(status: != ContentStatus.published) => null,
      _ => '',
    };
    if (note == null) {
      return const SizedBox.shrink();
    }
    if (note.isNotEmpty) {
      return SafeArea(
        top: false,
        child: Padding(
          key: const Key('composer-closed'),
          padding: const EdgeInsets.all(16),
          child: Text(note),
        ),
      );
    }
    return CommentComposer(
      _editing ?? Target.post(post.id),
      focus: _focus,
      onCancel: _editing == null ? null : () => setState(() => _editing = null),
    );
  }
}
