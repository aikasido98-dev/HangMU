import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../core/api_failure.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../application/sign_in.dart';

/// AUTH-02 (10 §10.5): the number after a fixed +84, the invite code of the closed beta,
/// "Nhận mã". Format errors sit right under the field; a full beta shows the waitlist.
class PhoneScreen extends ConsumerStatefulWidget {
  const PhoneScreen({super.key});

  @override
  ConsumerState<PhoneScreen> createState() => _PhoneScreenState();
}

class _PhoneScreenState extends ConsumerState<PhoneScreen> {
  final _phone = TextEditingController();
  final _invite = TextEditingController();
  String? _phoneError;
  String? _inviteError;
  String? _notice;
  bool _sending = false;

  @override
  void dispose() {
    _phone.dispose();
    _invite.dispose();
    super.dispose();
  }

  Future<void> _submit(AppLocalizations text) async {
    final digits = _phone.text.replaceAll(RegExp(r'\D'), '').replaceFirst(RegExp('^0'), '');
    if (digits.length != 9) {
      setState(() => _phoneError = text.phoneInvalid);
      return;
    }
    setState(() {
      _sending = true;
      _phoneError = _inviteError = _notice = null;
    });
    try {
      final invite = _invite.text.trim();
      await ref.read(signInProvider.notifier).start('+84$digits', invite.isEmpty ? null : invite);
      if (mounted) {
        await context.push('/auth/otp');
      }
    } on ApiFailure catch (failure) {
      setState(() {
        switch (failure.code) {
          case 'AUTH_PHONE_INVALID':
            _phoneError = text.phoneInvalid;
          case 'AUTH_INVITE_INVALID':
            _inviteError = text.inviteInvalid;
          case 'AUTH_BETA_FULL':
            _notice = text.betaFull;
          case 'AUTH_OTP_RESEND_TOO_SOON' || 'RATE_LIMITED':
            _notice = text.tooFast(failure.retryAfterSeconds ?? 60);
          default:
            _notice = text.networkError;
        }
      });
    } finally {
      if (mounted) {
        setState(() => _sending = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(text.phoneTitle)),
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          children: [
            TextField(
              key: const Key('phone'),
              controller: _phone,
              keyboardType: TextInputType.phone,
              autofillHints: const [AutofillHints.telephoneNumberNational],
              decoration: InputDecoration(
                prefixText: '+84 ',
                labelText: text.phoneLabel,
                errorText: _phoneError,
              ),
            ),
            const SizedBox(height: 16),
            TextField(
              key: const Key('invite'),
              controller: _invite,
              textCapitalization: TextCapitalization.characters,
              decoration: InputDecoration(labelText: text.inviteLabel, errorText: _inviteError),
            ),
            if (_notice != null) ...[const SizedBox(height: 16), Text(_notice!)],
            const Spacer(),
            SizedBox(
              width: double.infinity,
              child: FilledButton(
                onPressed: _sending ? null : () => _submit(text),
                child: Text(text.getCode),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
