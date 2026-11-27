import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/app_title.dart';
import '../../core/claims.dart';
import '../../core/limits.dart';
import '../../l10n/gen/app_localizations.dart';
import '../community/application/community.dart';
import '../community/presentation/post_card.dart';

/// NAV-02, the Home tab, under the header of HM-LEGAL-009 (app name with "Mạng xã hội" under it).
/// Slice 04 brings its block "Bài mới trong cộng đồng": the `home.highlights.count` newest posts of
/// "Mới nhất" (01 §1.5, 12.7); a post opens COMM-03, and an empty community asks for the first post
/// (P-E H7). The block fails on its own, with its own retry. The match widget and the AI card join
/// with slices 08 and 13.
class HomeScreen extends ConsumerWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = AppLocalizations.of(context);
    final count = ref.watch(limitsProvider).value?.homeHighlights;
    final latest = count == null ? null : ref.watch(latestPostsProvider(count));
    final readsOnly = ref.watch(claimsProvider)?.readsOnly ?? false;
    return Scaffold(
      appBar: AppBar(toolbarHeight: 72, title: const AppTitle(size: 22)),
      body: RefreshIndicator(
        onRefresh: () =>
            count == null ? Future<void>.value() : ref.refresh(latestPostsProvider(count).future),
        child: ListView(
          physics: const AlwaysScrollableScrollPhysics(),
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 4),
              child: Text(text.homeLatestPosts, style: Theme.of(context).textTheme.titleMedium),
            ),
            ...?latest?.when(
              loading: () => [
                const Padding(
                  padding: EdgeInsets.all(24),
                  child: Center(child: CircularProgressIndicator()),
                ),
              ],
              error: (_, _) => [
                TextButton(
                  onPressed: () => ref.invalidate(latestPostsProvider(count!)),
                  child: Text('${text.networkError} ${text.retry}'),
                ),
              ],
              data: (posts) => posts.isEmpty
                  ? [
                      Padding(
                        key: const Key('home-empty'),
                        padding: const EdgeInsets.all(16),
                        child: Column(
                          children: [
                            Text(text.homeEmpty),
                            const SizedBox(height: 12),
                            if (!readsOnly)
                              FilledButton(
                                onPressed: () => context.push('/compose'),
                                child: Text(text.writePost),
                              ),
                          ],
                        ),
                      ),
                    ]
                  : [for (final post in posts) PostCard(post, key: ValueKey(post.id))],
            ),
          ],
        ),
      ),
    );
  }
}
