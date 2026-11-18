import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:hangmu_api/hangmu_api.dart';

import '../../../core/api_failure.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../application/account.dart';

/// AUTH-14 (10 §10.5, HM-AUTH-015): the new number, then the code sent to it and the code sent
/// to the current number. A number that cannot be used gets one generic message, whoever holds
/// it (TC-AUTH-011). Without the old number the change goes through support.
class PhoneChangeScreen extends ConsumerStatefulWidget {
  const PhoneChangeScreen({super.key});

  @override
  ConsumerState<PhoneChangeScreen> createState() => _PhoneChangeScreenState();
}

class _PhoneChangeScreenState extends ConsumerState<PhoneChangeScreen> {
  final _phone = TextEditingController();
  final _fresh = TextEditingController();
  final _old = TextEditingController();
  PhoneChangePair? _sent;
  String? _error;
  bool _busy = false;

  @override
  void dispose() {
    for (final field in [_phone, _fresh, _old]) {
      field.dispose();
    }
    super.dispose();
  }

  Future<void> _run(Future<void> Function() step, AppLocalizations text) async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      await step();
    } on ApiFailure catch (failure) {
      final left = failure.details['attempts_left'] as int?;
      setState(() {
        _error = switch (failure.code) {
          'AUTH_PHONE_INVALID' => text.phoneUnusable,
          'AUTH_OTP_INVALID' when left != null => text.otpWrong(left),
          'AUTH_OTP_INVALID' => text.otpExpired,
          'AUTH_OTP_LOCKED' => text.otpLocked,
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

  Future<void> _start(AppLocalizations text) async {
    final digits = _phone.text.replaceAll(RegExp(r'\D'), '').replaceFirst(RegExp('^0'), '');
    if (digits.length != 9) {
      setState(() => _error = text.phoneInvalid);
      return;
    }
    final actions = ref.read(accountActionsProvider.notifier);
    await _run(() async {
      final sent = await actions.startPhoneChange('+84$digits');
      setState(() => _sent = sent);
    }, text);
  }

  Future<void> _finish(AppLocalizations text) => _run(() async {
    await ref
        .read(accountActionsProvider.notifier)
        .finishPhoneChange(_sent!, fresh: _fresh.text.trim(), old: _old.text.trim());
    if (mounted) {
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(text.phoneChanged)));
      context.pop();
    }
  }, text);

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    final sent = _sent != null;
    return Scaffold(
      appBar: AppBar(title: Text(text.changePhone)),
      body: ListView(
        padding: const EdgeInsets.all(24),
        children: [
          TextField(
            key: const Key('new_phone'),
            controller: _phone,
            enabled: !sent,
            keyboardType: TextInputType.phone,
            decoration: InputDecoration(prefixText: '+84 ', labelText: text.newPhone),
          ),
          if (sent) ...[
            const SizedBox(height: 16),
            TextField(
              key: const Key('code_new'),
              controller: _fresh,
              maxLength: 6,
              keyboardType: TextInputType.number,
              autofillHints: const [AutofillHints.oneTimeCode],
              decoration: InputDecoration(labelText: text.codeToNew, counterText: ''),
            ),
            TextField(
              key: const Key('code_old'),
              controller: _old,
              maxLength: 6,
              keyboardType: TextInputType.number,
              decoration: InputDecoration(labelText: text.codeToOld, counterText: ''),
            ),
          ],
          if (_error != null) ...[const SizedBox(height: 8), Text(_error!)],
          const SizedBox(height: 24),
          FilledButton(
            onPressed: _busy ? null : () => sent ? _finish(text) : _start(text),
            child: Text(sent ? text.continueLabel : text.getCode),
          ),
          const SizedBox(height: 16),
          Text(text.lostOldNumber, style: Theme.of(context).textTheme.bodySmall),
        ],
      ),
    );
  }
}
