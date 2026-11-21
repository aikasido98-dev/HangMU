import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../core/providers.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../../account/application/account.dart';

/// PROF-05 (11 §11.5): only the rows whose screens exist (DEC-064 item 14) and the app version
/// (P-E). Privacy and appearance join in this slice; notifications, blocked members and the legal
/// pages with slices 14, 05 and 07.
class SettingsScreen extends ConsumerWidget {
  const SettingsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = AppLocalizations.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(text.settingsTitle)),
      body: ListView(
        children: [
          ListTile(
            title: Text(text.accountTitle),
            trailing: const Icon(Icons.chevron_right),
            onTap: () => context.push('/settings/account'),
          ),
          ListTile(
            leading: const Icon(Icons.logout),
            title: Text(text.signOut),
            onTap: () => ref.read(accountActionsProvider.notifier).logout(),
          ),
          Padding(
            padding: const EdgeInsets.all(16),
            child: Text(
              text.appVersion(ref.watch(appConfigProvider).appVersion),
              style: Theme.of(context).textTheme.bodySmall,
            ),
          ),
        ],
      ),
    );
  }
}
