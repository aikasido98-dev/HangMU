import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../l10n/gen/app_localizations.dart';
import 'api_failure.dart';
import 'limits.dart';

/// State L of P-E E.0: what is loading. Once it takes longer than `ui.loading.slow_notice_seconds`
/// it says so and offers to start again, never an endless spinner (HM-UX-002).
class Loading extends ConsumerStatefulWidget {
  const Loading({super.key, this.onRetry});

  final VoidCallback? onRetry;

  @override
  ConsumerState<Loading> createState() => _LoadingState();
}

class _LoadingState extends ConsumerState<Loading> {
  Timer? _timer;
  bool _slow = false;

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    final seconds = ref.watch(limitsProvider).value?.slowNoticeSeconds;
    if (seconds != null && _timer == null) {
      _timer = Timer(Duration(seconds: seconds), () {
        if (mounted) {
          setState(() => _slow = true);
        }
      });
    }
    return Padding(
      padding: const EdgeInsets.all(24),
      child: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const CircularProgressIndicator(),
            if (_slow) ...[
              const SizedBox(height: 12),
              Text(text.slowLoading, key: const Key('slow-loading')),
              if (widget.onRetry != null)
                TextButton(onPressed: widget.onRetry, child: Text(text.retry)),
            ],
          ],
        ),
      ),
    );
  }
}

/// State Er of P-E E.0: what failed and a safe retry of the read (HM-UX-004). The error code is
/// never shown; the support code of the request can be copied instead (P-E E.7 rule 2).
class Failed extends StatelessWidget {
  const Failed(this.error, {super.key, required this.onRetry});

  final Object error;
  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    final failure = ApiFailure.of(error);
    final support = failure.requestId;
    return Padding(
      padding: const EdgeInsets.all(24),
      child: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(
              failure.code == 'NETWORK' ? text.networkError : text.loadFailed,
              textAlign: TextAlign.center,
            ),
            TextButton(key: const Key('retry'), onPressed: onRetry, child: Text(text.retry)),
            if (support != null)
              TextButton(
                key: const Key('copy-support-code'),
                onPressed: () async {
                  final messenger = ScaffoldMessenger.of(context);
                  await Clipboard.setData(ClipboardData(text: support));
                  messenger.showSnackBar(SnackBar(content: Text(text.supportCodeCopied)));
                },
                child: Text(text.copySupportCode),
              ),
          ],
        ),
      ),
    );
  }
}
