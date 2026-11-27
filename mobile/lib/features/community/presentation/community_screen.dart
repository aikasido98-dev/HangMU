import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../core/api_failure.dart';
import '../../../core/claims.dart';
import '../../../core/providers.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../../profile/application/profile.dart';
import '../application/community.dart';
import 'post_card.dart';

const _filterKey = 'feed_filter';

/// COMM-01 (12.5): the feed, "Mới nhất" or "Theo dõi", newest first; the app remembers the last
/// filter on the device (R19). Pull to refresh starts again; scrolling reads the next page by its
/// cursor, so nothing repeats (AC-COMM-04). The composer card is missing for a member under 13,
/// who sees why instead (R39). "Tin nhắn" joins this screen with slice 11.
class CommunityScreen extends ConsumerStatefulWidget {
  const CommunityScreen({super.key});

  @override
  ConsumerState<CommunityScreen> createState() => _CommunityScreenState();
}

class _CommunityScreenState extends ConsumerState<CommunityScreen> {
  String _filter = 'latest';

  @override
  void initState() {
    super.initState();
    ref.read(secureStorageProvider).read(key: _filterKey).then((kept) {
      if (mounted && (kept == 'latest' || kept == 'following')) {
        setState(() => _filter = kept!);
      }
    });
  }

  void _choose(String filter) {
    setState(() => _filter = filter);
    ref.read(secureStorageProvider).write(key: _filterKey, value: filter);
  }

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    final feed = ref.watch(feedProvider(_filter));
    final readsOnly = ref.watch(claimsProvider)?.readsOnly ?? false;
    return Scaffold(
      appBar: AppBar(
        title: Text(text.communityTab),
        actions: [
          if (!readsOnly)
            IconButton(
              key: const Key('compose-button'),
              tooltip: text.writePost,
              icon: const Icon(Icons.edit_square),
              onPressed: () => context.push('/compose'),
            ),
        ],
      ),
      body: RefreshIndicator(
        onRefresh: () => ref.refresh(feedProvider(_filter).future),
        child: NotificationListener<ScrollNotification>(
          onNotification: (scroll) {
            if (scroll.metrics.extentAfter < 400) {
              ref.read(feedProvider(_filter).notifier).more();
            }
            return false;
          },
          child: ListView(
            physics: const AlwaysScrollableScrollPhysics(),
            children: [
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 12),
                child: Wrap(
                  spacing: 8,
                  children: [
                    for (final (filter, label) in [
                      ('latest', text.feedLatest),
                      ('following', text.feedFollowing),
                    ])
                      ChoiceChip(
                        key: Key('filter-$filter'),
                        label: Text(label),
                        selected: _filter == filter,
                        onSelected: (_) => _choose(filter),
                      ),
                  ],
                ),
              ),
              if (readsOnly)
                Padding(padding: const EdgeInsets.all(16), child: Text(text.composerAgeRestricted))
              else
                Card(
                  margin: const EdgeInsets.all(12),
                  child: ListTile(
                    key: const Key('composer-card'),
                    leading: const Icon(Icons.edit_outlined),
                    title: Text(text.composerPrompt),
                    onTap: () => context.push('/compose'),
                  ),
                ),
              ...feed.when(
                loading: () => [
                  const Padding(
                    padding: EdgeInsets.all(32),
                    child: Center(child: CircularProgressIndicator()),
                  ),
                ],
                error: (error, _) => [
                  TextButton(
                    onPressed: () => ref.invalidate(feedProvider(_filter)),
                    child: Text(
                      ApiFailure.of(error).code == 'NETWORK'
                          ? '${text.networkError} ${text.retry}'
                          : text.retry,
                    ),
                  ),
                ],
                data: (page) => page.items.isEmpty
                    ? [_empty(text, readsOnly: readsOnly)]
                    : [for (final post in page.items) PostCard(post, key: ValueKey(post.id))],
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _empty(AppLocalizations text, {required bool readsOnly}) {
    final following = _filter == 'following';
    // "Bạn chưa theo dõi ai" would be false for a member who follows people who have not posted.
    final follows = (ref.watch(myProfileProvider).value?.counts?.following ?? 0) > 0;
    return Padding(
      padding: const EdgeInsets.all(24),
      child: Column(
        children: [
          Text(
            following
                ? (follows ? text.feedEmptyFollowed : text.feedEmptyFollowing)
                : text.feedEmptyLatest,
          ),
          const SizedBox(height: 12),
          if (following)
            FilledButton(onPressed: () => _choose('latest'), child: Text(text.seeLatest))
          else if (!readsOnly)
            FilledButton(onPressed: () => context.push('/compose'), child: Text(text.writePost)),
        ],
      ),
    );
  }
}
