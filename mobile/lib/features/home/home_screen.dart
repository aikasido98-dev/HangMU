import 'package:flutter/material.dart';

import '../../core/app_title.dart';
import '../../l10n/gen/app_localizations.dart';

/// The Home tab until the feed of slice 04: the header of HM-LEGAL-009 (app name with "Mạng xã
/// hội" under it). The account is reached from the Profile tab (PROF-05).
class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    return Scaffold(
      appBar: AppBar(toolbarHeight: 72, title: const AppTitle(size: 22)),
      body: Center(child: Text(text.comingNext)),
    );
  }
}
