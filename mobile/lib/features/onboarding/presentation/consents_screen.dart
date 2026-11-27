import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/api_failure.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../application/onboarding.dart';
import '../../../core/load_states.dart';

/// AUTH-09 (10 §10.5, 20 §20.3.1): unticked boxes for the terms and the community standards, a
/// box saying the privacy notice was read, all three needed; analytics is a separate switch, off
/// by default. Each document can be read in full before agreeing.
class ConsentsScreen extends ConsumerStatefulWidget {
  const ConsentsScreen({super.key});

  @override
  ConsumerState<ConsentsScreen> createState() => _ConsentsScreenState();
}

class _ConsentsScreenState extends ConsumerState<ConsentsScreen> {
  late var _documents = ref.read(onboardingProvider.notifier).documents();

  void _again() => setState(() => _documents = ref.read(onboardingProvider.notifier).documents());
  final _ticked = <String>{};
  bool _analytics = false;
  bool _busy = false;
  String? _notice;

  Future<void> _submit(Map<String, ({String version, String content})> docs) async {
    final text = AppLocalizations.of(context);
    setState(() => _busy = true);
    try {
      final versions = {for (final entry in docs.entries) entry.key: entry.value.version};
      await ref.read(onboardingProvider.notifier).consents(versions, analytics: _analytics);
    } on ApiFailure {
      setState(() => _notice = text.networkError);
    } finally {
      if (mounted) {
        setState(() => _busy = false);
      }
    }
  }

  void _show(String content) => showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    builder: (context) => SafeArea(
      child: SingleChildScrollView(
        padding: const EdgeInsets.all(24),
        child: SelectableText(content),
      ),
    ),
  );

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    final boxes = {
      'terms': text.agreeTerms,
      'community_standards': text.agreeCommunity,
      'privacy': text.readPrivacy,
    };
    return Scaffold(
      appBar: AppBar(title: Text(text.consentsTitle)),
      body: FutureBuilder(
        future: _documents,
        builder: (context, snapshot) {
          final docs = snapshot.data;
          if (docs == null) {
            return snapshot.hasError
                ? Failed(snapshot.error!, onRetry: _again)
                : Loading(onRetry: _again);
          }
          return ListView(
            padding: const EdgeInsets.all(16),
            children: [
              for (final MapEntry(key: type, value: label) in boxes.entries)
                CheckboxListTile(
                  key: Key('consent_$type'),
                  value: _ticked.contains(type),
                  onChanged: (on) => setState(() => on! ? _ticked.add(type) : _ticked.remove(type)),
                  title: Text(label),
                  secondary: docs[type] == null
                      ? null
                      : TextButton(
                          onPressed: () => _show(docs[type]!.content),
                          child: Text(text.read),
                        ),
                ),
              SwitchListTile(
                key: const Key('consent_analytics'),
                value: _analytics,
                onChanged: (on) => setState(() => _analytics = on),
                title: Text(text.allowAnalytics),
              ),
              if (_notice != null)
                Padding(padding: const EdgeInsets.all(16), child: Text(_notice!)),
              const SizedBox(height: 16),
              FilledButton(
                onPressed: _busy || _ticked.length < boxes.length ? null : () => _submit(docs),
                child: Text(text.continueLabel),
              ),
            ],
          );
        },
      ),
    );
  }
}
