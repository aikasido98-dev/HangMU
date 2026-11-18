import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:intl/intl.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../../core/api_failure.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../application/onboarding.dart';

part 'identity_screen.g.dart';

typedef PickDate = Future<DateTime?> Function(BuildContext context);

/// Typed in, with no date chosen in advance (HM-AUTH-501: no default, no age limit shown).
Future<DateTime?> typeBirthDate(BuildContext context) => showDatePicker(
  context: context,
  firstDate: DateTime(1900),
  lastDate: DateTime.now(),
  initialEntryMode: DatePickerEntryMode.input,
);

/// How the birth date is asked; a test answers it directly.
@Riverpod(keepAlive: true)
PickDate birthDatePicker(Ref ref) => typeBirthDate;

/// AUTH-08 (10 §10.5, HM-AUTH-010): full name and birth date, both required and never shown to
/// anyone else.
class IdentityScreen extends ConsumerStatefulWidget {
  const IdentityScreen({super.key});

  @override
  ConsumerState<IdentityScreen> createState() => _IdentityScreenState();
}

class _IdentityScreenState extends ConsumerState<IdentityScreen> {
  final _name = TextEditingController();
  DateTime? _born;
  String? _nameError;
  String? _bornError;
  String? _notice;
  bool _busy = false;

  @override
  void dispose() {
    _name.dispose();
    super.dispose();
  }

  Future<void> _submit(AppLocalizations text) async {
    final name = _name.text.trim();
    setState(() {
      _nameError = name.isEmpty ? text.requiredField : null;
      _bornError = _born == null ? text.requiredField : null;
      _notice = null;
    });
    if (name.isEmpty || _born == null) {
      return;
    }
    setState(() => _busy = true);
    try {
      await ref.read(onboardingProvider.notifier).identity(name, _born!);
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
    final born = _born == null ? '' : DateFormat('dd/MM/yyyy').format(_born!);
    return Scaffold(
      appBar: AppBar(title: Text(text.identityTitle)),
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(text.identityWhy),
            const SizedBox(height: 16),
            TextField(
              key: const Key('full_name'),
              controller: _name,
              maxLength: 100,
              textCapitalization: TextCapitalization.words,
              decoration: InputDecoration(labelText: text.fullName, errorText: _nameError),
            ),
            InkWell(
              key: const Key('birth_date'),
              onTap: () async {
                final picked = await ref.read(birthDatePickerProvider)(context);
                if (picked != null) {
                  setState(() => _born = picked);
                }
              },
              child: InputDecorator(
                decoration: InputDecoration(labelText: text.birthDate, errorText: _bornError),
                child: Text(born),
              ),
            ),
            if (_notice != null) ...[const SizedBox(height: 16), Text(_notice!)],
            const Spacer(),
            FilledButton(
              onPressed: _busy ? null : () => _submit(text),
              child: Text(text.continueLabel),
            ),
          ],
        ),
      ),
    );
  }
}
