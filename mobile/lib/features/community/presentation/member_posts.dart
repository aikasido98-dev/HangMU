import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../core/claims.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../application/community.dart';
import 'post_card.dart';

/// The posts of one member under PROF-01 and PROF-02 (HM-COMM-122), newest first, read by cursor.
/// The owner also sees the posts that wait or were refused, each with its label; others see only
/// what the server shows them. A list that does not show to this member shows nothing.
class MemberPostsSection extends ConsumerWidget {
  const MemberPostsSection(this.userId, {super.key});

  final String userId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = AppLocalizations.of(context);
    final posts = ref.watch(memberPostsProvider(userId));
    final me = ref.watch(claimsProvider);
    final own = me?.userId == userId;
    return posts.when(
      loading: () => const Padding(
        padding: EdgeInsets.all(24),
        child: Center(child: CircularProgressIndicator()),
      ),
      error: (_, _) => const SizedBox.shrink(),
      data: (page) => Column(
        key: const Key('member-posts'),
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 16, 16, 4),
            child: Text(text.postsTitle, style: Theme.of(context).textTheme.titleMedium),
          ),
          if (page.items.isEmpty)
            Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                children: [
                  Text(text.noPosts),
                  // PROF-01 asks for a first post (P-E PROF-01 "E + CTA đăng bài"), never under 13 (R39).
                  if (own && !(me?.readsOnly ?? true)) ...[
                    const SizedBox(height: 12),
                    FilledButton(
                      onPressed: () => context.push('/compose'),
                      child: Text(text.writePost),
                    ),
                  ],
                ],
              ),
            ),
          for (final post in page.items) PostCard(post, key: ValueKey(post.id)),
          if (page.hasMore)
            TextButton(
              key: const Key('member-posts-more'),
              onPressed: () => ref.read(memberPostsProvider(userId).notifier).more(),
              child: Text(text.morePosts),
            ),
        ],
      ),
    );
  }
}
