import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:intl/intl.dart';

import '../../../l10n/gen/app_localizations.dart';
import '../../community/presentation/member_posts.dart';
import '../application/profile.dart';
import 'preset_avatar.dart';

/// PROF-01 (11 §11.5): the root of the Profile tab. Avatar, nickname, the self-declared fan-since
/// year, bio and favourites, the post, follower and following counts, the gear to PROF-05, and the
/// member's posts with the label of those that wait or were refused (HM-COMM-122). Prediction stats
/// (slices 09–10) join later, with no placeholder (P-E §E.1).
class MyProfileScreen extends ConsumerWidget {
  const MyProfileScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = AppLocalizations.of(context);
    final profile = ref.watch(myProfileProvider);
    final count = NumberFormat.decimalPattern('vi');
    return Scaffold(
      appBar: AppBar(
        title: Text(text.myProfileTitle),
        actions: [
          IconButton(
            key: const Key('settings'),
            tooltip: text.settingsTitle,
            icon: const Icon(Icons.settings_outlined),
            onPressed: () => context.push('/settings'),
          ),
        ],
      ),
      body: profile.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (_, _) => Center(
          child: TextButton(
            onPressed: () => ref.invalidate(myProfileProvider),
            child: Text('${text.networkError} ${text.retry}'),
          ),
        ),
        data: (me) => RefreshIndicator(
          onRefresh: () => ref.refresh(myProfileProvider.future),
          child: ListView(
            padding: const EdgeInsets.all(16),
            children: [
              Row(
                children: [
                  PresetAvatar(me.avatarPreset, size: 72),
                  const SizedBox(width: 16),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(me.nickname ?? '', style: Theme.of(context).textTheme.titleLarge),
                        if (me.fanSinceYear != null) Text(text.fanSince('${me.fanSinceYear}')),
                      ],
                    ),
                  ),
                ],
              ),
              if (me.bio != null) ...[const SizedBox(height: 12), Text(me.bio!)],
              for (final (label, value) in [
                (text.favoritePlayer, me.favoritePlayerText),
                (text.favoriteEra, me.favoriteEraText),
                (text.favoriteTopics, me.favoriteTopicsText),
              ])
                if (value != null)
                  ListTile(
                    contentPadding: EdgeInsets.zero,
                    title: Text(label),
                    subtitle: Text(value),
                  ),
              const SizedBox(height: 8),
              Wrap(
                spacing: 16,
                crossAxisAlignment: WrapCrossAlignment.center,
                children: [
                  // Published posts, as anyone counts them (11 §11.5, DEC-066 item 12).
                  Text(
                    text.postsCount(count.format(me.counts?.posts ?? 0)),
                    key: const Key('posts-count'),
                  ),
                  TextButton(
                    key: const Key('followers'),
                    onPressed: () => context.push('/u/${me.id!}/followers'),
                    child: Text(text.followersCount(count.format(me.counts?.followers ?? 0))),
                  ),
                  TextButton(
                    key: const Key('following'),
                    onPressed: () => context.push('/u/${me.id!}/following'),
                    child: Text(text.followingCount(count.format(me.counts?.following ?? 0))),
                  ),
                ],
              ),
              const SizedBox(height: 16),
              OutlinedButton(
                onPressed: () => context.push('/profile/edit'),
                child: Text(text.editProfile),
              ),
              MemberPostsSection(me.id!),
            ],
          ),
        ),
      ),
    );
  }
}
