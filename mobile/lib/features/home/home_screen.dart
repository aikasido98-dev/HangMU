import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../core/app_title.dart';
import '../../l10n/gen/app_localizations.dart';

/// The main screen until the five tabs of slice 04: the header of HM-LEGAL-009 (app name with
/// "Mạng xã hội" under it) and the way to the account.
class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    return Scaffold(
      appBar: AppBar(
        toolbarHeight: 72,
        title: const AppTitle(size: 22),
        actions: [
          IconButton(
            key: const Key('account'),
            tooltip: text.accountTitle,
            icon: const Icon(Icons.account_circle),
            onPressed: () => context.push('/account'),
          ),
        ],
      ),
      body: Center(child: Text(text.comingNext)),
    );
  }
}
