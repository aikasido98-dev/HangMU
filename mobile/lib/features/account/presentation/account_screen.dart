import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../l10n/gen/app_localizations.dart';
import '../application/account.dart';

/// AUTH-10 (10 §10.5): the number and the birth date, half hidden; the way to the phone change
/// and the sessions; sign out. Data export and account deletion join with chapter 20 (slice 07).
class AccountScreen extends ConsumerWidget {
  const AccountScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = AppLocalizations.of(context);
    final account = ref.watch(myAccountProvider);
    return Scaffold(
      appBar: AppBar(title: Text(text.accountTitle)),
      body: ListView(
        children: [
          ...account.when(
            data: (me) => [
              ListTile(title: Text(text.phoneNumber), subtitle: Text(me.phoneMasked ?? '')),
              ListTile(title: Text(text.birthDate), subtitle: Text(me.birthDateMasked ?? '')),
            ],
            loading: () => const [LinearProgressIndicator()],
            error: (_, _) => [ListTile(title: Text(text.networkError))],
          ),
          const Divider(),
          ListTile(
            title: Text(text.changePhone),
            trailing: const Icon(Icons.chevron_right),
            onTap: () => context.push('/settings/account/phone'),
          ),
          ListTile(
            title: Text(text.sessionsTitle),
            trailing: const Icon(Icons.chevron_right),
            onTap: () => context.push('/settings/sessions'),
          ),
          ListTile(
            title: Text(text.signOut),
            leading: const Icon(Icons.logout),
            onTap: () => ref.read(accountActionsProvider.notifier).logout(),
          ),
        ],
      ),
    );
  }
}
