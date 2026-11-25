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
import '../application/writing.dart';
import 'linked_text.dart';
import 'outside.dart';

/// "vừa xong", "5 phút", "3 giờ", "2 ngày", then the date (12.5 "thời gian tương đối").
String ago(AppLocalizations text, DateTime at, [DateTime? now]) {
  final gap = (now ?? DateTime.now()).difference(at);
  if (gap.inMinutes < 1) {
    return text.justNow;
  }
  if (gap.inHours < 1) {
    return text.minutesAgo(gap.inMinutes);
  }
  if (gap.inDays < 1) {
    return text.hoursAgo(gap.inHours);
  }
  return gap.inDays < 7 ? text.daysAgo(gap.inDays) : DateFormat('d/M/yyyy').format(at.toLocal());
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
/// count the server sends wins. Share and copy link only for a published post, and only when the
/// build has a domain (R33, DEC-065 item 14).
class PostCard extends ConsumerStatefulWidget {
  const PostCard(this.post, {super.key, this.full = false, this.onDelete, this.onEdit});

  final Post post;
  final bool full;
  final VoidCallback? onDelete;
  final VoidCallback? onEdit;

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

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    final post = widget.post;
    final mine = ref.watch(claimsProvider)?.userId == post.author.id;
    final liked = _liked ?? post.liked;
    final count = _count ?? post.reactionCount;
    final published = post.status == ContentStatus.published;
    final link = published ? postLink(ref, post.id) : null;
    final lines = ref.watch(limitsProvider).value?.collapsedLines;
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
                  _menu(text, mine: mine, link: link),
                ],
              ),
              if (label != null) Chip(label: Text(label), visualDensity: VisualDensity.compact),
              if (post.audienceRestriction == AudienceRestriction.adultsOnly)
                Text(text.adultsOnlyLabel, style: _muted),
              const SizedBox(height: 4),
              LinkedText(post.body, lines: widget.full ? null : lines),
              Row(
                children: [
                  TextButton.icon(
                    key: Key('like-${post.id}'),
                    onPressed: published ? () => _like(liked, count) : null,
                    icon: Icon(liked ? Icons.favorite : Icons.favorite_border),
                    label: Text('$count'),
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

  Widget _menu(AppLocalizations text, {required bool mine, required String? link}) {
    final items = <(String, VoidCallback)>[
      if (link != null) (text.copyLink, () => copyLink(context, link)),
      if (mine && widget.onEdit != null) (text.edit, widget.onEdit!),
      if (mine && widget.onDelete != null) (text.delete, widget.onDelete!),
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
