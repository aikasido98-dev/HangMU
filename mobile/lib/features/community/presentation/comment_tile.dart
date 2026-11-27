import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:hangmu_api/hangmu_api.dart';

import '../../../core/api_failure.dart';
import '../../../core/claims.dart';
import '../../../core/theme.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../../profile/presentation/preset_avatar.dart';
import '../application/writing.dart';
import 'linked_text.dart';
import 'post_card.dart';

/// One comment of COMM-03 or COMM-04 in the form the server sent it (DEC-065 item 6): a comment, a
/// tombstone with no author and no text (HM-COMM-105), or the placeholder "Nội dung đã ẩn" of an
/// adults-only comment (R42). Tombstones and placeholders take no like and no reply. A like turns
/// at once and goes back if the server refuses (HM-UX-003).
class CommentTile extends ConsumerStatefulWidget {
  const CommentTile(
    this.comment, {
    super.key,
    this.onReply,
    this.onReplies,
    this.onEdit,
    this.onDelete,
    this.onLikers,
  });

  final Comment comment;
  final VoidCallback? onReply;
  final VoidCallback? onReplies;
  final VoidCallback? onEdit;
  final VoidCallback? onDelete;
  final VoidCallback? onLikers;

  @override
  ConsumerState<CommentTile> createState() => _CommentTileState();
}

class _CommentTileState extends ConsumerState<CommentTile> {
  bool? _liked;
  int? _count;

  @override
  void didUpdateWidget(CommentTile old) {
    super.didUpdateWidget(old);
    if (old.comment != widget.comment) {
      _show(null, null);
    }
  }

  void _show(bool? liked, int? count) {
    _liked = liked;
    _count = count;
  }

  Future<void> _like(bool now, int count) async {
    final text = AppLocalizations.of(context);
    setState(() => _show(!now, now ? count - 1 : count + 1));
    try {
      final state = await ref
          .read(writingProvider.notifier)
          .like('comment', widget.comment.id, liked: !now);
      if (mounted) {
        setState(() => _show(state.liked, state.reactionCount));
      }
    } on ApiFailure catch (failure) {
      if (!mounted) {
        return;
      }
      setState(() => _show(now, count));
      final message = failure.code == 'NETWORK' ? text.networkError : text.cannotLike;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(message)));
    }
  }

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    final comment = widget.comment;
    final replies = comment.replyCount > 0 && widget.onReplies != null
        ? TextButton(
            key: Key('replies-${comment.id}'),
            onPressed: widget.onReplies,
            child: Text(text.seeReplies(comment.replyCount)),
          )
        : null;
    if (comment.kind != CommentKindEnum.comment) {
      return Padding(
        padding: const EdgeInsets.fromLTRB(16, 8, 16, 4),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              key: Key('gone-${comment.id}'),
              _goneLabel(text, comment),
              style: const TextStyle(
                color: HangMuColors.textSecondary,
                fontStyle: FontStyle.italic,
              ),
            ),
            ?replies,
          ],
        ),
      );
    }
    final author = comment.author!;
    final mine = ref.watch(claimsProvider)?.userId == author.id;
    final published = comment.status == ContentStatus.published;
    final liked = _liked ?? comment.liked ?? false;
    final count = _count ?? comment.reactionCount ?? 0;
    final label = mine ? statusLabel(text, comment.status) : null;
    return Padding(
      padding: const EdgeInsets.fromLTRB(12, 8, 4, 0),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          InkWell(
            onTap: () => context.push('/u/${author.id}'),
            child: PresetAvatar(author.avatarPreset, size: 32),
          ),
          const SizedBox(width: 8),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text.rich(
                  TextSpan(
                    text: author.nickname,
                    style: const TextStyle(fontWeight: FontWeight.w600),
                    children: [
                      TextSpan(text: ' · ${ago(text, comment.createdAt)}', style: _muted),
                      if (comment.editedAt != null)
                        TextSpan(text: ' · ${text.edited}', style: _muted),
                    ],
                  ),
                ),
                if (label != null) Text(label, style: _muted),
                if (comment.audienceRestriction == AudienceRestriction.adultsOnly)
                  Text(text.adultsOnlyLabel, style: _muted),
                LinkedText(comment.body ?? ''),
                Row(
                  children: [
                    IconButton(
                      key: Key('like-${comment.id}'),
                      tooltip: text.like,
                      onPressed: published ? () => _like(liked, count) : null,
                      icon: Icon(liked ? Icons.favorite : Icons.favorite_border, size: 18),
                    ),
                    TextButton(
                      key: Key('likers-${comment.id}'),
                      onPressed: count > 0 ? widget.onLikers : null,
                      child: Text('$count'),
                    ),
                    if (published && widget.onReply != null)
                      TextButton(
                        key: Key('reply-${comment.id}'),
                        onPressed: widget.onReply,
                        child: Text(text.reply),
                      ),
                  ],
                ),
                ?replies,
              ],
            ),
          ),
          if (mine && (widget.onEdit != null || widget.onDelete != null))
            PopupMenuButton<VoidCallback>(
              key: Key('menu-${comment.id}'),
              onSelected: (action) => action(),
              itemBuilder: (context) => [
                if (widget.onEdit != null)
                  PopupMenuItem(value: widget.onEdit, child: Text(text.edit)),
                if (widget.onDelete != null)
                  PopupMenuItem(value: widget.onDelete, child: Text(text.delete)),
              ],
            ),
        ],
      ),
    );
  }

  static const _muted = TextStyle(color: HangMuColors.textSecondary, fontWeight: FontWeight.w400);

  static String _goneLabel(AppLocalizations text, Comment comment) => switch (comment.kind) {
    CommentKindEnum.hiddenForMinor => text.hiddenForMinor,
    _ => switch (comment.tombstone) {
      CommentTombstoneEnum.removed => text.commentRemoved,
      CommentTombstoneEnum.unavailable => text.commentUnavailable,
      _ => text.commentDeleted,
    },
  };
}
