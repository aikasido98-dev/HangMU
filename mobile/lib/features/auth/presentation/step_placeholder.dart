import 'package:flutter/material.dart';

import '../../../l10n/gen/app_localizations.dart';

/// Stands in for the onboarding screens and the home tabs that the next commits of slice 01
/// and slice 04 bring; the router already sends each step here.
class StepPlaceholder extends StatelessWidget {
  const StepPlaceholder(this.step, {super.key});

  final String step;

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: Text(step)),
    body: Center(child: Text(AppLocalizations.of(context).comingNext)),
  );
}
