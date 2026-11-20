import 'dart:async';
import 'dart:math';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/api_failure.dart';
import '../../../core/limits.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../application/onboarding.dart';

/// AUTH-03 (10 §10.5, 11 HM-PROF-105): the nickname is checked while typing, but never while the
/// keyboard is still composing a Vietnamese letter (P-E §E.9), and only from
/// `prof.nickname.min_chars` (GET /config); a taken or refused one gets up to three free names to
/// pick from. Saving it ends onboarding.
class NicknameScreen extends ConsumerStatefulWidget {
  const NicknameScreen({super.key});

  @override
  ConsumerState<NicknameScreen> createState() => _NicknameScreenState();
}

class _NicknameScreenState extends ConsumerState<NicknameScreen> {
  final _nickname = TextEditingController();
  Timer? _debounce;
  bool? _free;
  String? _error;
  List<String> _ideas = const [];
  bool _busy = false;

  String _checked = '';

  Onboarding get _onboarding => ref.read(onboardingProvider.notifier);

  @override
  void initState() {
    super.initState();
    _nickname.addListener(_edited);
  }

  @override
  void dispose() {
    _debounce?.cancel();
    _nickname.dispose();
    super.dispose();
  }

  /// Every change of the field, composing included; a check starts once a word is committed.
  void _edited() {
    final value = _nickname.value;
    if (value.composing.isValid && !value.composing.isCollapsed) {
      _debounce?.cancel();
      return;
    }
    if (value.text != _checked) {
      _checked = value.text;
      _changed(value.text);
    }
  }

  void _changed(String value) {
    _debounce?.cancel();
    setState(() => _free = null);
    final shortest = ref.read(limitsProvider).value?.nicknameMin ?? 1;
    if (value.trim().length < shortest) {
      return;
    }
    _debounce = Timer(const Duration(milliseconds: 400), () async {
      try {
        final free = await _onboarding.available(value.trim());
        if (mounted && _nickname.text == value) {
          setState(() => _free = free);
        }
      } on ApiFailure {
        // only a hint: saving answers anyway
      }
    });
  }

  Future<List<String>> _suggest(String base) async {
    final stem = base.replaceAll(RegExp(r'[^\p{L}\p{N}._]', unicode: true), '');
    final random = Random();
    final ideas = <String>[];
    for (var tries = 0; ideas.length < 3 && tries < 6; tries++) {
      final joiner = const ['_', '.', ''][tries % 3];
      final idea = '${stem.isEmpty ? 'fan' : stem}$joiner${random.nextInt(90) + 10}';
      if (!ideas.contains(idea) && await _onboarding.available(idea)) {
        ideas.add(idea);
      }
    }
    return ideas;
  }

  Future<void> _save(AppLocalizations text) async {
    final nickname = _nickname.text.trim();
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      await _onboarding.nickname(nickname);
    } on ApiFailure catch (failure) {
      final fields = (failure.details['fields'] as List?)?.cast<Map<dynamic, dynamic>>() ?? [];
      final code = fields.isEmpty ? null : fields.first['code'];
      setState(() {
        _error = switch ((failure.code, code)) {
          ('NICKNAME_UNAVAILABLE', _) => text.nicknameTaken,
          (_, 'TOO_SHORT') => text.nicknameShort,
          (_, 'TOO_LONG') => text.nicknameLong,
          (_, 'INVALID') => text.nicknameInvalid,
          _ => text.networkError,
        };
      });
      if (failure.code == 'NICKNAME_UNAVAILABLE') {
        final ideas = await _suggest(nickname);
        if (mounted) {
          setState(() => _ideas = ideas);
        }
      }
    } finally {
      if (mounted) {
        setState(() => _busy = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    ref.watch(limitsProvider); // loads the minimum before the first check
    return Scaffold(
      appBar: AppBar(title: Text(text.nicknameTitle)),
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            TextField(
              key: const Key('nickname'),
              controller: _nickname,
              decoration: InputDecoration(
                labelText: text.nicknameLabel,
                helperText: _free == true ? text.nicknameFree : text.nicknameHint,
                errorText: _free == false ? text.nicknameTaken : _error,
              ),
            ),
            if (_ideas.isNotEmpty) ...[
              const SizedBox(height: 8),
              Wrap(
                spacing: 8,
                crossAxisAlignment: WrapCrossAlignment.center,
                children: [
                  Text(text.tryThese),
                  for (final idea in _ideas)
                    ActionChip(
                      label: Text(idea),
                      onPressed: () => _nickname.text = idea,
                    ),
                ],
              ),
            ],
            const Spacer(),
            FilledButton(
              onPressed: _busy || _nickname.text.trim().isEmpty ? null : () => _save(text),
              child: Text(text.continueLabel),
            ),
          ],
        ),
      ),
    );
  }
}
