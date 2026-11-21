import 'package:flutter/material.dart';

import '../../../l10n/gen/app_localizations.dart';

/// PROF-06 (11 §11.5): one dark theme (DEC-052), text size from the phone's settings and Vietnamese
/// only (01 §1.6); nothing to change yet, so the screen only says so.
class AppearanceScreen extends StatelessWidget {
  const AppearanceScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(text.appearance)),
      body: ListView(
        children: [
          ListTile(title: Text(text.theme), subtitle: Text(text.themeDark)),
          ListTile(title: Text(text.textSize), subtitle: Text(text.textSizeSystem)),
          ListTile(title: Text(text.language), subtitle: Text(text.vietnamese)),
        ],
      ),
    );
  }
}
