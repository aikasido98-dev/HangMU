import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../core/app_title.dart';
import '../../core/providers.dart';
import '../../l10n/gen/app_localizations.dart';

part 'version_gate.g.dart';

/// NAV-03: below `app.min_supported_version.<platform>` the app must update first (10 §10.6,
/// DEC-062). Offline the answer is "no": only the server may block, and every API call it makes
/// answers 426 anyway (HM-API-207).
@riverpod
Future<bool> mustUpdate(Ref ref) async {
  final config = ref.watch(appConfigProvider);
  try {
    final api = await ref.watch(apiProvider.future);
    final policy = await api.getPlatformApi().getAppVersionPolicy(
      platform: config.platform,
      appVersion: config.appVersion,
    );
    return policy.data?.forceUpdate ?? false;
  } on Exception {
    return false;
  }
}

class VersionGate extends ConsumerWidget {
  const VersionGate({required this.child, super.key});

  final Widget child;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final blocked = ref.watch(mustUpdateProvider).value ?? false;
    return blocked ? const UpdateScreen() : child;
  }
}

/// Cannot be dismissed; the store link comes with the store listings (slice 18).
class UpdateScreen extends StatelessWidget {
  const UpdateScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const AppTitle(),
              const SizedBox(height: 32),
              Text(text.updateTitle, style: Theme.of(context).textTheme.titleLarge),
              const SizedBox(height: 8),
              Text(text.updateBody, textAlign: TextAlign.center),
              const SizedBox(height: 24),
              FilledButton(onPressed: null, child: Text(text.update)),
            ],
          ),
        ),
      ),
    );
  }
}
