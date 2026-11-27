import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:hangmu_api/hangmu_api.dart';
import 'package:intl/intl.dart';

import '../../../core/api_failure.dart';
import '../../../core/claims.dart';
import '../../../core/limits.dart';
import '../../../core/theme.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../../profile/presentation/preset_avatar.dart';
import '../application/rules.dart';
import '../application/writing.dart';
import 'linked_text.dart';
import 'outside.dart';
import 'sheets.dart';
import 'write_failure.dart';

/// "Vừa xong", "{n} phút", "{n} giờ", "Hôm qua", then the date: "Thứ Bảy, 08/11" within the year,
/// otherwise "08/11/2025" (P-E §E.10 vi-VN formats).
String ago(AppLocalizations text, DateTime at, [DateTime? now]) {
  final clock = (now ?? DateTime.now()).toLocal();
  final local = at.toLocal();
  final gap = clock.difference(local);
  if (gap.inMinutes < 1) {
    return text.justNow;
  }
  if (gap.inHours < 1) {
    return text.minutesAgo(gap.inMinutes);
  }
  if (gap.inHours < 24) {
    return text.hoursAgo(gap.inHours);
  }
  final today = DateTime(clock.year, clock.month, clock.day);
  if (DateTime(local.year, local.month, local.day) == today.subtract(const Duration(days: 1))) {
    return text.yesterday;
  }
  final pattern = local.year == clock.year ? 'EEEE, dd/MM' : 'dd/MM/yyyy';
  return DateFormat(pattern, 'vi').format(local);
}

/// The label of content that is not published, shown to its author only (HM-COMM-108, R14).
String? statusLabel(AppLocalizations text, ContentStatus? status) => switch (status) {
  ContentStatus.pendingModeration => text.statusPending,
  ContentStatus.rejected => text.statusRejected,
  ContentStatus.hidden => text.statusHidden,
  ContentStatus.removed => text.statusRemoved,
  _ => null,
};

/// The card of a post in COMM-01, PROF-01, PROF-02 and Home, and the post of COMM-03 when [full]
/// (12.5, P-E E.9.1). A like turns at once and goes back if the server refuses (HM-UX-003); the
/// count the server sends wins, and tapping it opens who liked when [onLikers] is given. Share and
/// copy link only for a published post, and only when the build has a domain (R33, DEC-065 item 14).
/// Its author gets "Sửa" within the window and "Xóa" after a confirmation that says what follows
/// (12.5 COMM-01, HM-UX-005); [onDeleted] runs once the server took the delete.
class PostCard extends ConsumerStatefulWidget {
  const PostCard(this.post, {super.key, this.full = false, this.onLikers, this.onDeleted});

  final Post post;
  final bool full;
  final VoidCallback? onLikers;
  final VoidCallback? onDeleted;

  @override
  ConsumerState<PostCard> createState() => _PostCardState();
}

class _PostCardState extends ConsumerState<PostCard> {
  bool? _liked;
  int? _count;

  @override
  void didUpdateWidget(PostCard old) {
    super.didUpdateWidget(old);
    if (old.post != widget.post) {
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
          .like('post', widget.post.id, liked: !now);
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

  Future<void> _delete() async {
    final text = AppLocalizations.of(context);
    if (!await confirmDelete(context, text.deletePostQuestion, text.deletePostEffect)) {
      return;
    }
    try {
      await ref.read(writingProvider.notifier).deletePost(widget.post.id);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(text.postDeleted)));
      }
      widget.onDeleted?.call();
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
    final post = widget.post;
    final me = ref.watch(claimsProvider);
    final mine = me?.userId == post.author.id;
    final liked = _liked ?? post.liked;
    final count = _count ?? post.reactionCount;
    final published = post.status == ContentStatus.published;
    final link = published ? postLink(ref, post.id) : null;
    final limits = ref.watch(limitsProvider).value;
    final lines = limits?.collapsedLines;
    final editable =
        mine &&
        !(me?.readsOnly ?? true) &&
        canEdit(post.createdAt, post.status, limits?.editWindowMinutes);
    final label = mine ? statusLabel(text, post.status) : null;
    final at = post.publishedAt ?? post.createdAt;
    return Card(
      margin: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      child: InkWell(
        onTap: widget.full ? null : () => context.push('/post/${post.id}'),
        child: Padding(
          padding: const EdgeInsets.fromLTRB(12, 8, 4, 4),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  InkWell(
                    onTap: () => context.push('/u/${post.author.id}'),
                    child: PresetAvatar(post.author.avatarPreset, size: 36),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text.rich(
                      TextSpan(
                        text: post.author.nickname,
                        style: const TextStyle(fontWeight: FontWeight.w600),
                        children: [
                          if (at != null) TextSpan(text: ' · ${ago(text, at)}', style: _muted),
                          if (post.editedAt != null)
                            TextSpan(text: ' · ${text.edited}', style: _muted),
                        ],
                      ),
                    ),
                  ),
                  _menu(
                    text,
                    link: link,
                    edit: editable
                        ? () => context.push('/post/${post.id}/edit${widget.full ? '' : '?open=1'}')
                        : null,
                    delete: mine && canDelete(post.status) ? _delete : null,
                  ),
                ],
              ),
              if (label != null) Chip(label: Text(label), visualDensity: VisualDensity.compact),
              // R14: the author reads why nobody else sees the post (AC-COMM-13).
              if (mine && post.status == ContentStatus.pendingModeration)
                Padding(
                  key: const Key('pending-banner'),
                  padding: const EdgeInsets.only(bottom: 4, right: 8),
                  child: Text(text.postWaits, style: _muted),
                ),
              if (post.audienceRestriction == AudienceRestriction.adultsOnly)
                Text(text.adultsOnlyLabel, style: _muted),
              const SizedBox(height: 4),
              LinkedText(post.body, lines: widget.full ? null : lines),
              Row(
                children: [
                  IconButton(
                    key: Key('like-${post.id}'),
                    tooltip: text.like,
                    onPressed: published ? () => _like(liked, count) : null,
                    icon: Icon(liked ? Icons.favorite : Icons.favorite_border),
                  ),
                  // The count opens who liked (HM-COMM-121).
                  TextButton(
                    key: Key('likers-${post.id}'),
                    onPressed: count > 0 ? widget.onLikers : null,
                    child: Text('$count'),
                  ),
                  TextButton.icon(
                    onPressed: widget.full ? null : () => context.push('/post/${post.id}'),
                    icon: const Icon(Icons.mode_comment_outlined),
                    label: Text('${post.commentCount}'),
                  ),
                  if (link != null)
                    IconButton(
                      key: Key('share-${post.id}'),
                      tooltip: text.share,
                      onPressed: () => ref.read(sharerProvider)(link),
                      icon: const Icon(Icons.share_outlined),
                    ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }

  static const _muted = TextStyle(color: HangMuColors.textSecondary, fontWeight: FontWeight.w400);

  Widget _menu(
    AppLocalizations text, {
    required String? link,
    required VoidCallback? edit,
    required VoidCallback? delete,
  }) {
    final items = <(String, VoidCallback)>[
      if (link != null) (text.copyLink, () => copyLink(context, link)),
      if (edit != null) (text.edit, edit),
      if (delete != null) (text.delete, delete),
    ];
    if (items.isEmpty) {
      return const SizedBox(height: 40);
    }
    return PopupMenuButton<int>(
      key: Key('menu-${widget.post.id}'),
      onSelected: (index) => items[index].$2(),
      itemBuilder: (context) => [
        for (final (index, (label, _)) in items.indexed)
          PopupMenuItem(value: index, child: Text(label)),
      ],
    );
  }
}
