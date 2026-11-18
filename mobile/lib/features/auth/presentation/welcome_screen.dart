import 'package:flutter/material.dart';

import '../../../core/app_title.dart';
import '../../../l10n/gen/app_localizations.dart';

/// AUTH-01 (10 §10.5): wordmark, one line, "Bắt đầu", the three legal links and the notice that
/// the app is not affiliated with the club.
class WelcomeScreen extends StatelessWidget {
  const WelcomeScreen({super.key, this.onStart, this.onLegal});

  final VoidCallback? onStart;
  final ValueChanged<String>? onLegal;

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    final legal = {
      'terms': text.terms,
      'privacy': text.privacy,
      'community_standards': text.communityStandards,
    };
    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            children: [
              const Spacer(),
              const AppTitle(size: 36),
              const SizedBox(height: 16),
              Text(text.welcomeLine, textAlign: TextAlign.center),
              const Spacer(),
              SizedBox(
                width: double.infinity,
                child: FilledButton(onPressed: onStart, child: Text(text.start)),
              ),
              const SizedBox(height: 8),
              Wrap(
                alignment: WrapAlignment.center,
                children: [
                  for (final entry in legal.entries)
                    TextButton(
                      onPressed: onLegal == null ? null : () => onLegal!(entry.key),
                      child: Text(entry.value),
                    ),
                ],
              ),
              Text(
                text.notAffiliated,
                textAlign: TextAlign.center,
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ],
          ),
        ),
      ),
    );
  }
}
