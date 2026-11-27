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
import 'sheets.dart';
import 'write_failure.dart';

/// COMM-04 (12.5, HM-COMM-106): one top-level comment in the form it shows to this member, then
/// its replies oldest first, read by cursor. A reply to a reply hangs under the top-level comment
/// with a mention of the member answered, which the server adds (R3). A tombstone or a placeholder
/// takes no reply (DEC-065 item 6). The composer starts with "@nickname" of the member answered
/// (12.5, HM-COMM-106). [reply] opens with the composer focused.
class RepliesScreen extends ConsumerStatefulWidget {
  const RepliesScreen(this.postId, this.commentId, {super.key, this.reply = false});

  final String postId;
  final String commentId;
  final bool reply;

  @override
  ConsumerState<RepliesScreen> createState() => _RepliesScreenState();
}

class _RepliesScreenState extends ConsumerState<RepliesScreen> {
  final _focus = FocusNode();
  Target? _target;

  @override
  void initState() {
    super.initState();
    if (widget.reply) {
      WidgetsBinding.instance.addPostFrameCallback((_) => _focus.requestFocus());
    }
  }

  @override
  void dispose() {
    _focus.dispose();
    super.dispose();
  }

  void _aim(Target? target) {
    setState(() => _target = target);
    _focus.requestFocus();
  }

  Future<void> _delete(Comment comment) async {
    final text = AppLocalizations.of(context);
    if (!await confirmDelete(context, text.deleteCommentQuestion, text.deleteCommentEffect)) {
      return;
    }
    try {
      await ref.read(writingProvider.notifier).deleteComment(comment);
    } on ApiFailure catch (failure) {
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text(writeFailure(text, failure, ref))));
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    final replies = ref.watch(repliesProvider(widget.commentId));
    final post = ref.watch(postDetailProvider(widget.postId)).value;
    final me = ref.watch(claimsProvider);
    final window = ref.watch(limitsProvider).value?.editWindowMinutes;
    final open = post != null && post.status == ContentStatus.published && !post.commentsLocked;
    return Scaffold(
      appBar: AppBar(title: Text(text.repliesTitle)),
      body: replies.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (error, _) => ApiFailure.of(error).code == 'NOT_FOUND'
            ? _BackToPost(widget.postId)
            : Center(
                child: TextButton(
                  onPressed: () => ref.invalidate(repliesProvider(widget.commentId)),
                  child: Text('${text.networkError} ${text.retry}'),
                ),
              ),
        data: (page) {
          final parent = page.parent;
          // Only a published top-level comment takes replies; one's own pending one does not.
          final answerable =
              open &&
              parent?.kind == CommentKindEnum.comment &&
              parent?.status == ContentStatus.published &&
              !(me?.readsOnly ?? true);
          CommentTile tile(Comment comment) => CommentTile(
            comment,
            key: ValueKey(comment.id),
            onReply: answerable
                ? () => _aim(comment.id == parent?.id ? null : Target.reply(widget.postId, comment))
                : null,
            onEdit:
                open &&
                    !(me?.readsOnly ?? true) &&
                    canEdit(comment.createdAt, comment.status, window)
                ? () => _aim(Target.edit(widget.postId, comment))
                : null,
            onDelete: canDelete(comment.status) ? () => _delete(comment) : null,
            onLikers: () => showLikers(context, 'comment', comment.id),
          );
          return Column(
            children: [
              Expanded(
                child: RefreshIndicator(
                  onRefresh: () => ref.refresh(repliesProvider(widget.commentId).future),
                  child: NotificationListener<ScrollNotification>(
                    onNotification: (scroll) {
                      if (scroll.metrics.extentAfter < 400) {
                        ref.read(repliesProvider(widget.commentId).notifier).more();
                      }
                      return false;
                    },
                    child: ListView(
                      physics: const AlwaysScrollableScrollPhysics(),
                      children: [
                        if (parent != null) tile(parent),
                        const Divider(),
                        for (final reply in page.items)
                          Padding(padding: const EdgeInsets.only(left: 32), child: tile(reply)),
                        const SizedBox(height: 24),
                      ],
                    ),
                  ),
                ),
              ),
              // An edit shows the composer even where no reply goes, e.g. one's own pending comment.
              if ((answerable || (_target?.editing ?? false)) && parent != null)
                CommentComposer(
                  _target ?? Target.reply(widget.postId, parent),
                  focus: _focus,
                  onCancel: _target == null ? null : () => setState(() => _target = null),
                )
              else if (me?.readsOnly ?? false)
                SafeArea(
                  top: false,
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Text(text.composerAgeRestricted),
                  ),
                )
              else if (post?.commentsLocked ?? false)
                SafeArea(
                  top: false,
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Text(text.commentsLocked),
                  ),
                ),
            ],
          );
        },
      ),
    );
  }
}

/// A thread that no longer shows falls back to its post (P-E route table), which itself says when
/// the post does not show either (NAV-06).
class _BackToPost extends StatefulWidget {
  const _BackToPost(this.postId);

  final String postId;

  @override
  State<_BackToPost> createState() => _BackToPostState();
}

class _BackToPostState extends State<_BackToPost> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) {
        context.pushReplacement('/post/${widget.postId}');
      }
    });
  }

  @override
  Widget build(BuildContext context) => const SizedBox.shrink();
}
