import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:hangmu_api/hangmu_api.dart';

import '../../../core/api_failure.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../../profile/presentation/preset_avatar.dart';
import '../application/writing.dart';
import '../../../core/load_states.dart';

/// Deleting asks first, in a sheet that says what follows (HM-UX-005); true when confirmed.
Future<bool> confirmDelete(BuildContext context, String question, String effect) async {
  final text = AppLocalizations.of(context);
  final error = Theme.of(context).colorScheme.error;
  final sure = await showModalBottomSheet<bool>(
    context: context,
    builder: (context) => SafeArea(
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 16, 16, 4),
            child: Text(question, style: Theme.of(context).textTheme.titleMedium),
          ),
          Padding(padding: const EdgeInsets.symmetric(horizontal: 16), child: Text(effect)),
          ListTile(
            key: const Key('confirm-delete'),
            leading: Icon(Icons.delete_outline, color: error),
            title: Text(text.delete, style: TextStyle(color: error)),
            onTap: () => Navigator.pop(context, true),
          ),
          ListTile(title: Text(text.cancel), onTap: () => Navigator.pop(context, false)),
        ],
      ),
    ),
  );
  return sure ?? false;
}

/// Who liked a post or a comment (HM-COMM-121), as the server filtered the list for this member;
/// the count on the card stays the same for everyone (R9).
Future<void> showLikers(BuildContext context, String type, String id) => showModalBottomSheet<void>(
  context: context,
  showDragHandle: true,
  isScrollControlled: true,
  builder: (context) => _Likers(type, id),
);

class _Likers extends ConsumerStatefulWidget {
  const _Likers(this.type, this.id);

  final String type;
  final String id;

  @override
  ConsumerState<_Likers> createState() => _LikersState();
}

class _LikersState extends ConsumerState<_Likers> {
  late Future<List<MemberSummary>> _members = _read();

  Future<List<MemberSummary>> _read() =>
      ref.read(writingProvider.notifier).likers(widget.type, widget.id);

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    return SafeArea(
      child: ConstrainedBox(
        constraints: BoxConstraints(maxHeight: MediaQuery.sizeOf(context).height * 0.6),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Row(
              children: [
                const SizedBox(width: 48),
                Expanded(
                  child: Text(
                    text.likersTitle,
                    textAlign: TextAlign.center,
                    style: Theme.of(context).textTheme.titleMedium,
                  ),
                ),
                IconButton(
                  key: const Key('sheet-close'),
                  tooltip: text.close,
                  icon: const Icon(Icons.close),
                  onPressed: () => Navigator.pop(context),
                ),
              ],
            ),
            Flexible(
              child: FutureBuilder<List<MemberSummary>>(
                future: _members,
                builder: (context, found) {
                  void again() => setState(() => _members = _read());
                  if (found.hasError) {
                    return ApiFailure.of(found.error!).code == 'NOT_FOUND'
                        ? Padding(
                            padding: const EdgeInsets.all(24),
                            child: Text(text.deniedGeneric),
                          )
                        : Failed(found.error!, onRetry: again);
                  }
                  final members = found.data;
                  if (members == null) {
                    return Loading(onRetry: again);
                  }
                  return ListView(
                    shrinkWrap: true,
                    children: [
                      for (final member in members)
                        ListTile(
                          leading: PresetAvatar(member.avatarPreset, size: 36),
                          title: Text(member.nickname),
                          onTap: () {
                            final router = GoRouter.of(context);
                            Navigator.pop(context);
                            router.push('/u/${member.id}');
                          },
                        ),
                    ],
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }
}
