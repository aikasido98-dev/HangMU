import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/api_failure.dart';
import '../../../core/limits.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../application/profile.dart';
import 'visibility_picker.dart';

/// PRIV-01 (20 §20.5, 11 HM-PROF-101, HM-PROF-203): who sees each profile field and the follow
/// lists. Each row saves on its own and is not optimistic (HM-UX-003): it shows progress, and goes
/// back with a message if the server refuses. The prediction stats row waits for
/// `feature.pred.enabled` (slices 09–10); "who may message me" comes with slice 11 (DEC-064 item 14).
class PrivacyScreen extends ConsumerStatefulWidget {
  const PrivacyScreen({super.key});

  @override
  ConsumerState<PrivacyScreen> createState() => _PrivacyScreenState();
}

class _PrivacyScreenState extends ConsumerState<PrivacyScreen> {
  String? _saving;

  Future<void> _set(int version, String key, String level, AppLocalizations text) async {
    setState(() => _saving = key);
    try {
      await ref.read(profileEditorProvider.notifier).save(version, {
        'field_visibility': {key: level},
      });
    } on ApiFailure {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(text.notSaved)));
      }
    } finally {
      if (mounted) {
        setState(() => _saving = null);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    final profile = ref.watch(myProfileProvider);
    final stats = ref.watch(limitsProvider).value?.enabled('feature.pred.enabled') ?? false;
    return Scaffold(
      appBar: AppBar(title: Text(text.privacy)),
      body: profile.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (_, _) => Center(
          child: TextButton(
            onPressed: () => ref.invalidate(myProfileProvider),
            child: Text('${text.networkError} ${text.retry}'),
          ),
        ),
        data: (me) {
          final levels = me.fieldVisibility!.toJson();
          return ListView(
            children: [
              for (final (key, label) in [
                ('bio', text.bioLabel),
                ('favorite_player_text', text.favoritePlayer),
                ('favorite_era_text', text.favoriteEra),
                ('favorite_topics_text', text.favoriteTopics),
                ('fan_since_year', text.fanSinceLabel),
                ('follow_lists', text.followLists),
                if (stats) ('prediction_stats', text.predictionStats),
              ])
                ListTile(
                  key: Key('privacy_$key'),
                  title: Text(label),
                  subtitle: Text(levelLabel(text, levels[key] as String)),
                  trailing: _saving == key
                      ? const SizedBox.square(dimension: 24, child: CircularProgressIndicator())
                      : VisibilityPicker(
                          value: levels[key] as String,
                          onChanged: _saving == null
                              ? (level) => _set(me.version!, key, level, text)
                              : null,
                        ),
                ),
            ],
          );
        },
      ),
    );
  }
}
