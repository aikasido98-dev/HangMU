import 'package:flutter/material.dart';

import '../l10n/gen/app_localizations.dart';

/// HM-LEGAL-009: the app name, and right below it "Mạng xã hội" at 2/3 of its size.
class AppTitle extends StatelessWidget {
  const AppTitle({super.key, this.size = 28});

  final double size;

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        Text(text.appName, style: TextStyle(fontSize: size, fontWeight: FontWeight.w800)),
        Text(text.appKind, style: TextStyle(fontSize: size * 2 / 3)),
      ],
    );
  }
}
