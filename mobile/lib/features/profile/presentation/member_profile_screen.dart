import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:hangmu_api/hangmu_api.dart' show Profile;
import 'package:intl/intl.dart';

import '../../../core/api_failure.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../../community/presentation/member_posts.dart';
import '../application/profile.dart';
import 'my_profile_screen.dart';
import 'preset_avatar.dart';

/// PROF-02 (11 §11.5): another member's profile as the server filtered it; only the fields it sent
/// are shown. A missing, hidden or blocked profile shows one message whatever the reason (HM-NAV-008,
/// 03 §3.2.1). "Theo dõi" is optimistic (HM-UX-003): it turns at once and goes back if the server
/// refuses, with one message whatever the reason, so nothing tells an age (22.5). Then the posts the
/// server shows this member (HM-COMM-122). Messaging (slice 11), report and block (slice 05) join
/// later. Your own id opens PROF-01.
class MemberProfileScreen extends ConsumerStatefulWidget {
  const MemberProfileScreen(this.id, {super.key});

  final String id;

  @override
  ConsumerState<MemberProfileScreen> createState() => _MemberProfileScreenState();
}

class _MemberProfileScreenState extends ConsumerState<MemberProfileScreen> {
  bool? _following;

  Future<void> _toggle(bool now, AppLocalizations text) async {
    setState(() => _following = !now);
    try {
      await ref.read(followingProvider.notifier).set(widget.id, following: !now);
    } on ApiFailure catch (failure) {
      if (!mounted) {
        return;
      }
      setState(() => _following = now);
      final limit = failure.details['max'] as int?; // the server says which limit applied
      final message = switch (failure.code) {
        'PROF_FOLLOW_LIMIT' when limit != null => text.followLimit(limit),
        'RATE_LIMITED' => text.tooFast(failure.retryAfterSeconds ?? 60),
        'NETWORK' => text.networkError,
        _ => text.cannotFollow,
      };
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(message)));
    }
  }

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    if (ref.watch(myProfileProvider).value?.id == widget.id) {
      return const MyProfileScreen();
    }
    final profile = ref.watch(memberProfileProvider(widget.id));
    return Scaffold(
      appBar: AppBar(title: Text(profile.value?.nickname ?? '')),
      body: profile.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (error, _) => Center(
          child: ApiFailure.of(error).code == 'NOT_FOUND'
              ? Padding(padding: const EdgeInsets.all(24), child: Text(text.deniedGeneric))
              : TextButton(
                  onPressed: () => ref.invalidate(memberProfileProvider(widget.id)),
                  child: Text('${text.networkError} ${text.retry}'),
                ),
        ),
        data: (member) => _profile(member, text),
      ),
    );
  }

  Widget _profile(Profile member, AppLocalizations text) {
    final following = _following ?? member.relationship.following;
    final count = NumberFormat.decimalPattern('vi');
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Row(
          children: [
            PresetAvatar(member.avatarPreset, size: 72),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(member.nickname, style: Theme.of(context).textTheme.titleLarge),
                  if (member.fanSinceYear != null) Text(text.fanSince('${member.fanSinceYear}')),
                ],
              ),
            ),
          ],
        ),
        if (member.bio != null) ...[const SizedBox(height: 12), Text(member.bio!)],
        for (final (label, value) in [
          (text.favoritePlayer, member.favoritePlayerText),
          (text.favoriteEra, member.favoriteEraText),
          (text.favoriteTopics, member.favoriteTopicsText),
        ])
          if (value != null)
            ListTile(contentPadding: EdgeInsets.zero, title: Text(label), subtitle: Text(value)),
        const SizedBox(height: 8),
        Wrap(
          spacing: 16,
          children: [
            TextButton(
              key: const Key('followers'),
              onPressed: member.followListsVisible
                  ? () => context.push('/u/${member.id}/followers')
                  : null,
              child: Text(text.followersCount(count.format(member.counts.followers))),
            ),
            TextButton(
              key: const Key('following'),
              onPressed: member.followListsVisible
                  ? () => context.push('/u/${member.id}/following')
                  : null,
              child: Text(text.followingCount(count.format(member.counts.following))),
            ),
          ],
        ),
        const SizedBox(height: 16),
        if (following)
          FilledButton.tonal(
            key: const Key('follow'),
            onPressed: () => _toggle(true, text),
            child: Text(text.followingLabel),
          )
        else
          FilledButton(
            key: const Key('follow'),
            onPressed: () => _toggle(false, text),
            child: Text(text.follow),
          ),
        MemberPostsSection(member.id),
      ],
    );
  }
}
