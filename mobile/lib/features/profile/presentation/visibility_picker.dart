import 'package:flutter/material.dart';

import '../../../l10n/gen/app_localizations.dart';

/// The three levels of HM-PROF-101 with the labels of DEC-005; `public` means every signed-in
/// member, since the app has no public web surface.
const levels = ['public', 'followers', 'private'];

String levelLabel(AppLocalizations text, String level) => switch (level) {
  'public' => text.levelPublic,
  'followers' => text.levelFollowers,
  _ => text.levelPrivate,
};

IconData levelIcon(String level) => switch (level) {
  'public' => Icons.public,
  'followers' => Icons.group_outlined,
  _ => Icons.lock_outline,
};

/// The level chosen next to a field of PROF-03 or a row of PRIV-01.
class VisibilityPicker extends StatelessWidget {
  const VisibilityPicker({required this.value, required this.onChanged, super.key});

  final String value;
  final ValueChanged<String>? onChanged;

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    return PopupMenuButton<String>(
      tooltip: text.whoSees(levelLabel(text, value)),
      enabled: onChanged != null,
      initialValue: value,
      onSelected: onChanged,
      itemBuilder: (context) => [
        for (final level in levels)
          PopupMenuItem(
            value: level,
            child: ListTile(leading: Icon(levelIcon(level)), title: Text(levelLabel(text, level))),
          ),
      ],
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Icon(levelIcon(value), semanticLabel: text.whoSees(levelLabel(text, value))),
      ),
    );
  }
}
