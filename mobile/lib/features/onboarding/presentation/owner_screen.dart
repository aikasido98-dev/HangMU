import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/api_failure.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../application/onboarding.dart';

/// AUTH-13 (10 §10.3 mục 8): a number the carrier gave out again leads to an idle account; its
/// nickname is shown and the holder says whether it is theirs. "Không phải tôi" opens a new
/// account; the old owner gets theirs back through support.
class OwnerScreen extends ConsumerStatefulWidget {
  const OwnerScreen({super.key});

  @override
  ConsumerState<OwnerScreen> createState() => _OwnerScreenState();
}

class _OwnerScreenState extends ConsumerState<OwnerScreen> {
  late final _nickname = ref.read(onboardingProvider.notifier).askedAbout();
  bool _busy = false;
  String? _notice;

  Future<void> _answer({required bool mine}) async {
    final text = AppLocalizations.of(context);
    setState(() => _busy = true);
    try {
      await ref.read(onboardingProvider.notifier).owner(mine: mine);
    } on ApiFailure {
      setState(() => _notice = text.networkError);
    } finally {
      if (mounted) {
        setState(() => _busy = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(text.ownerTitle)),
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(text.ownerQuestion, style: Theme.of(context).textTheme.titleLarge),
            const SizedBox(height: 16),
            FutureBuilder(
              future: _nickname,
              builder: (context, snapshot) => ListTile(
                leading: const CircleAvatar(child: Icon(Icons.person)),
                title: Text(snapshot.data ?? ''),
              ),
            ),
            if (_notice != null) Text(_notice!),
            const Spacer(),
            FilledButton(
              onPressed: _busy ? null : () => _answer(mine: true),
              child: Text(text.ownerMine),
            ),
            const SizedBox(height: 8),
            OutlinedButton(
              onPressed: _busy ? null : () => _answer(mine: false),
              child: Text(text.ownerNotMine),
            ),
          ],
        ),
      ),
    );
  }
}
