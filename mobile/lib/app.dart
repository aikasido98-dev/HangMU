import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import 'core/app_title.dart';
import 'core/router.dart';
import 'core/theme.dart';
import 'features/auth/application/session.dart';
import 'features/startup/version_gate.dart';
import 'l10n/gen/app_localizations.dart';

part 'app.g.dart';

/// A stored session resumes before the first screen (10 §10.3 mục 1).
@Riverpod(keepAlive: true)
Future<void> startup(Ref ref) => ref.read(sessionProvider.notifier).resume();

class HangMuApp extends ConsumerWidget {
  const HangMuApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return MaterialApp.router(
      title: 'Hang MU',
      theme: hangMuTheme(),
      locale: const Locale('vi'),
      supportedLocales: AppLocalizations.supportedLocales,
      localizationsDelegates: const [
        AppLocalizations.delegate,
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      routerConfig: ref.watch(routerProvider),
      builder: (context, child) => VersionGate(
        child: ref.watch(startupProvider).isLoading
            ? const Scaffold(body: Center(child: AppTitle()))
            : child ?? const SizedBox.shrink(),
      ),
    );
  }
}
