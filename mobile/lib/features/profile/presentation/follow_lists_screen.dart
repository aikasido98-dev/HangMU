import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:hangmu_api/hangmu_api.dart' show MemberSummary;

import '../../../core/api_failure.dart';
import '../../../core/providers.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../application/profile.dart';
import 'preset_avatar.dart';

/// PROF-04 (11 §11.5, HM-PROF-203): followers and following in two tabs, newest first, a page at a
/// time by cursor. A row opens PROF-02 and has a follow button (not on your own row); a hidden list
/// or profile shows the one generic message (HM-NAV-008).
class FollowListsScreen extends StatelessWidget {
  const FollowListsScreen(this.owner, {required this.following, super.key});

  final String owner;
  final bool following;

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    return DefaultTabController(
      length: 2,
      initialIndex: following ? 1 : 0,
      child: Scaffold(
        appBar: AppBar(
          bottom: TabBar(
            tabs: [
              Tab(text: text.followersTab),
              Tab(text: text.followingTab),
            ],
          ),
        ),
        body: TabBarView(
          children: [
            _MemberList(owner, 'followers', empty: text.noFollowers),
            _MemberList(owner, 'following', empty: text.noFollowing),
          ],
        ),
      ),
    );
  }
}

class _MemberList extends ConsumerStatefulWidget {
  const _MemberList(this.owner, this.kind, {required this.empty});

  final String owner;
  final String kind;
  final String empty;

  @override
  ConsumerState<_MemberList> createState() => _MemberListState();
}

class _MemberListState extends ConsumerState<_MemberList> {
  final _rows = <MemberSummary>[];
  final _following = <String, bool>{};
  String? _cursor;
  bool _done = false;
  bool _loading = false;
  ApiFailure? _failure;

  @override
  void initState() {
    super.initState();
    _more();
  }

  Future<void> _more() async {
    if (_loading || _done) {
      return;
    }
    setState(() {
      _loading = true;
      _failure = null;
    });
    try {
      final profiles = (await ref.read(apiProvider.future)).getProfileApi();
      final page = (await apiCall(
        () => widget.kind == 'followers'
            ? profiles.listFollowers(userId: widget.owner, cursor: _cursor)
            : profiles.listFollowing(userId: widget.owner, cursor: _cursor),
      )).data!;
      if (mounted) {
        setState(() {
          _rows.addAll(page.data);
          _cursor = page.nextCursor;
          _done = !page.hasMore;
        });
      }
    } on ApiFailure catch (failure) {
      if (mounted) {
        setState(() => _failure = failure);
      }
    } finally {
      if (mounted) {
        setState(() => _loading = false);
      }
    }
  }

  Future<void> _toggle(MemberSummary row, bool now, AppLocalizations text) async {
    setState(() => _following[row.id] = !now);
    try {
      await ref.read(followingProvider.notifier).set(row.id, following: !now);
    } on ApiFailure {
      if (mounted) {
        setState(() => _following[row.id] = now);
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(text.cannotFollow)));
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    final me = ref.watch(myProfileProvider).value?.id;
    if (_failure?.code == 'NOT_FOUND') {
      return Center(
        child: Padding(padding: const EdgeInsets.all(24), child: Text(text.deniedGeneric)),
      );
    }
    if (_rows.isEmpty && _done) {
      return Center(child: Text(widget.empty));
    }
    return ListView.builder(
      itemCount: _rows.length + 1,
      itemBuilder: (context, index) {
        if (index == _rows.length) {
          if (_failure == null && !_done && !_loading) {
            // the end of the list is in view: fetch the next page after this frame
            WidgetsBinding.instance.addPostFrameCallback((_) => _more());
          }
          return _failure != null
              ? TextButton(onPressed: _more, child: Text('${text.networkError} ${text.retry}'))
              : _done
              ? const SizedBox.shrink()
              : const Padding(
                  padding: EdgeInsets.all(16),
                  child: Center(child: CircularProgressIndicator()),
                );
        }
        final row = _rows[index];
        final following = _following[row.id] ?? row.following;
        return ListTile(
          leading: PresetAvatar(row.avatarPreset),
          title: Text(row.nickname),
          onTap: () => context.push('/u/${row.id}'),
          trailing: row.id == me
              ? null
              : following
              ? OutlinedButton(
                  onPressed: () => _toggle(row, true, text),
                  child: Text(text.followingLabel),
                )
              : FilledButton(onPressed: () => _toggle(row, false, text), child: Text(text.follow)),
        );
      },
    );
  }
}
