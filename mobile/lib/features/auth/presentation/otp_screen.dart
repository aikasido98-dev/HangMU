import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../core/api_failure.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../application/sign_in.dart';

/// AUTH-05 (10 §10.5): six digits, filled from the SMS where the phone allows it (one-time-code
/// autofill), a countdown before a new code, "Đổi số". Six digits send themselves.
class OtpScreen extends ConsumerStatefulWidget {
  const OtpScreen({super.key});

  @override
  ConsumerState<OtpScreen> createState() => _OtpScreenState();
}

class _OtpScreenState extends ConsumerState<OtpScreen> {
  final _code = TextEditingController();
  Timer? _tick;
  String? _error;
  bool _busy = false;

  @override
  void initState() {
    super.initState();
    _tick = Timer.periodic(const Duration(seconds: 1), (_) => setState(() {}));
  }

  @override
  void dispose() {
    _tick?.cancel();
    _code.dispose();
    super.dispose();
  }

  Future<void> _attempt(Future<void> Function() action, AppLocalizations text) async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      await action();
    } on ApiFailure catch (failure) {
      final left = failure.details['attempts_left'] as int?;
      setState(() {
        _code.clear();
        _error = switch (failure.code) {
          'AUTH_OTP_INVALID' when left != null => text.otpWrong(left),
          'AUTH_OTP_INVALID' => text.otpExpired,
          'AUTH_OTP_LOCKED' => text.otpLocked,
          'AUTH_BETA_FULL' => text.betaFull,
          'AUTH_INVITE_INVALID' => text.inviteNeeded,
          'AUTH_OTP_RESEND_TOO_SOON' || 'RATE_LIMITED' => text.tooFast(
            failure.retryAfterSeconds ?? 60,
          ),
          _ => text.networkError,
        };
      });
    } finally {
      if (mounted) {
        setState(() => _busy = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    final challenge = ref.watch(signInProvider);
    if (challenge == null) {
      return const SizedBox.shrink();
    }
    final wait = challenge.resendAt.difference(DateTime.now()).inSeconds;
    final signIn = ref.read(signInProvider.notifier);
    return Scaffold(
      appBar: AppBar(title: Text(text.otpTitle)),
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          children: [
            Text(text.otpSentTo(challenge.phone)),
            const SizedBox(height: 16),
            TextField(
              key: const Key('code'),
              controller: _code,
              enabled: !_busy,
              autofocus: true,
              maxLength: 6,
              keyboardType: TextInputType.number,
              autofillHints: const [AutofillHints.oneTimeCode],
              decoration: InputDecoration(errorText: _error, counterText: ''),
              onChanged: (code) {
                if (code.length == 6) {
                  _attempt(() => signIn.verify(code), text);
                }
              },
            ),
            const SizedBox(height: 16),
            TextButton(
              onPressed: wait > 0 || _busy ? null : () => _attempt(signIn.resend, text),
              child: Text(wait > 0 ? text.resendIn(wait) : text.resend),
            ),
            TextButton(onPressed: () => context.pop(), child: Text(text.changeNumber)),
          ],
        ),
      ),
    );
  }
}
