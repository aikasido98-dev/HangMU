import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../../l10n/gen/app_localizations.dart';

/// NAV-06 for content that does not show to this member: one message whatever the reason, so it
/// never tells a block or an age (HM-NAV-008), and the way back home. The link to the community
/// standards (LEGAL-02) joins with slice 07.
class Unavailable extends StatelessWidget {
  const Unavailable({super.key});

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(text.deniedGeneric, textAlign: TextAlign.center),
            const SizedBox(height: 16),
            FilledButton(
              key: const Key('go-home'),
              onPressed: () => context.go('/home'),
              child: Text(text.goHome),
            ),
          ],
        ),
      ),
    );
  }
}
