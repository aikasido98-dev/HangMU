import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:intl/intl.dart';

import '../../../core/api_failure.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../application/account.dart';
import '../../../core/load_states.dart';

/// AUTH-11 (10 §10.5): each active session with its device, platform and last activity (never a
/// place), "Thiết bị này" for the current one; sign out one, or every other one, after confirming.
class SessionsScreen extends ConsumerWidget {
  const SessionsScreen({super.key});

  Future<void> _confirmThen(
    BuildContext context,
    String question,
    Future<void> Function() action,
  ) async {
    final text = AppLocalizations.of(context);
    final sure = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        content: Text(question),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context, false), child: Text(text.cancel)),
          FilledButton(onPressed: () => Navigator.pop(context, true), child: Text(text.signOut)),
        ],
      ),
    );
    if (sure ?? false) {
      try {
        await action();
      } on ApiFailure {
        if (context.mounted) {
          ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(text.networkError)));
        }
      }
    }
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = AppLocalizations.of(context);
    final actions = ref.read(accountActionsProvider.notifier);
    final sessions = ref.watch(mySessionsProvider);
    final when = DateFormat('HH:mm dd/MM/yyyy');
    return Scaffold(
      appBar: AppBar(title: Text(text.sessionsTitle)),
      body: sessions.when(
        loading: () => Loading(onRetry: () => ref.invalidate(mySessionsProvider)),
        error: (error, _) => Failed(error, onRetry: () => ref.invalidate(mySessionsProvider)),
        data: (all) => ListView(
          children: [
            for (final session in all)
              ListTile(
                leading: Icon(
                  session.platform.value == 'ios' ? Icons.phone_iphone : Icons.phone_android,
                ),
                title: Text(session.deviceModel ?? session.platform.value),
                subtitle: Text(
                  session.current
                      ? text.thisDevice
                      : text.lastActive(when.format(session.lastSeenAt.toLocal())),
                ),
                trailing: session.current
                    ? null
                    : TextButton(
                        onPressed: () => _confirmThen(
                          context,
                          text.confirmSignOutOne,
                          () => actions.endSession(session.id),
                        ),
                        child: Text(text.signOut),
                      ),
              ),
            if (all.length > 1)
              Padding(
                padding: const EdgeInsets.all(16),
                child: OutlinedButton(
                  onPressed: () =>
                      _confirmThen(context, text.confirmSignOutOthers, actions.endOthers),
                  child: Text(text.signOutOthers),
                ),
              ),
          ],
        ),
      ),
    );
  }
}
