import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:hangmu_api/hangmu_api.dart' show Me;
import 'package:intl/intl.dart';

import '../../../core/api_failure.dart';
import '../../../core/limits.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../application/profile.dart';
import 'preset_avatar.dart';
import 'visibility_picker.dart';

const _texts = ['bio', 'favorite_player_text', 'favorite_era_text', 'favorite_topics_text'];

/// PROF-03 (11 §11.5, P-E): the fields of HM-PROF-001 with the level of each optional one next to
/// it, a preset avatar (uploads wait for slice 06) and the nickname, which changes once every
/// `prof.nickname.change_per_days` (HM-PROF-107). One save sends only what changed; leaving with
/// changes asks first (HM-NAV-003).
class EditProfileScreen extends ConsumerStatefulWidget {
  const EditProfileScreen({super.key});

  @override
  ConsumerState<EditProfileScreen> createState() => _EditProfileScreenState();
}

class _EditProfileScreenState extends ConsumerState<EditProfileScreen> {
  Me? _me;
  final _nickname = TextEditingController();
  final _fields = {for (final name in _texts) name: TextEditingController()};
  int? _year;
  String? _avatar;
  final _levels = <String, String>{};
  final _errors = <String, String>{};
  String? _failure;
  bool _busy = false;

  @override
  void dispose() {
    _nickname.dispose();
    for (final field in _fields.values) {
      field.dispose();
    }
    super.dispose();
  }

  void _load(Me me) {
    _me = me;
    _nickname.text = me.nickname ?? '';
    final values = me.toJson();
    for (final name in _texts) {
      _fields[name]!.text = values[name] as String? ?? '';
    }
    _year = me.fanSinceYear;
    _avatar = me.avatarPreset;
    final shown = me.fieldVisibility!.toJson();
    for (final name in [..._texts, 'fan_since_year']) {
      _levels[name] = shown[name] as String;
    }
  }

  Map<String, Object?> _changes() {
    final me = _me!;
    final before = me.toJson();
    final levels = me.fieldVisibility!.toJson();
    return {
      if (_nickname.text.trim() != me.nickname) 'nickname': _nickname.text.trim(),
      if (_avatar != me.avatarPreset) 'avatar_preset': _avatar,
      for (final name in _texts)
        if (_fields[name]!.text.trim() != (before[name] as String? ?? ''))
          name: _fields[name]!.text.trim().isEmpty ? null : _fields[name]!.text.trim(),
      if (_year != me.fanSinceYear) 'fan_since_year': _year,
      if (_levels.entries.any((e) => levels[e.key] != e.value))
        'field_visibility': {
          for (final e in _levels.entries)
            if (levels[e.key] != e.value) e.key: e.value,
        },
    };
  }

  Future<void> _save(AppLocalizations text, Limits limits) async {
    final changes = _changes();
    if (changes.isEmpty) {
      context.pop();
      return;
    }
    setState(() {
      _busy = true;
      _errors.clear();
      _failure = null;
    });
    try {
      await ref.read(profileEditorProvider.notifier).save(_me!.version!, changes);
      if (mounted) {
        context.pop();
      }
    } on ApiFailure catch (failure) {
      setState(() => _explain(failure, text, limits));
    } finally {
      if (mounted) {
        setState(() => _busy = false);
      }
    }
  }

  void _explain(ApiFailure failure, AppLocalizations text, Limits limits) {
    final fields = (failure.details['fields'] as List?)?.cast<Map<dynamic, dynamic>>() ?? [];
    for (final field in fields) {
      final name = field['field'] as String;
      _errors[name] = switch ((name, field['code'])) {
        ('nickname', 'TOO_SHORT') => text.nicknameShort,
        ('nickname', 'TOO_LONG') => text.nicknameLong,
        ('nickname', _) => text.nicknameInvalid,
        ('bio', 'TOO_LONG') => text.tooLong(limits.bioMax),
        (_, 'TOO_LONG') => text.tooLong(limits.favoriteMax),
        _ => text.yearInvalid,
      };
    }
    if (fields.isNotEmpty) {
      return;
    }
    switch (failure.code) {
      case 'NICKNAME_UNAVAILABLE':
        _errors['nickname'] = text.nicknameTaken;
      case 'NICKNAME_CHANGE_TOO_SOON':
        _errors['nickname'] = text.nicknameTooSoon;
      case 'PRECONDITION_FAILED':
        _failure = text.profileChangedElsewhere;
        ref.invalidate(myProfileProvider);
        _me = null;
      default:
        _failure = text.networkError;
    }
  }

  Future<bool> _leave(AppLocalizations text) async {
    if (_me == null || _changes().isEmpty) {
      return true;
    }
    final leave = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        content: Text(text.discardDraft),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context, false), child: Text(text.cancel)),
          FilledButton(onPressed: () => Navigator.pop(context, true), child: Text(text.discard)),
        ],
      ),
    );
    return leave ?? false;
  }

  @override
  Widget build(BuildContext context) {
    final text = AppLocalizations.of(context);
    final profile = ref.watch(myProfileProvider);
    final limits = ref.watch(limitsProvider).value;
    final me = profile.value;
    if (me != null && _me == null && !profile.isLoading) {
      _load(me);
    }
    return PopScope(
      canPop: false,
      onPopInvokedWithResult: (popped, _) async {
        if (!popped && await _leave(text) && context.mounted) {
          context.pop();
        }
      },
      child: Scaffold(
        appBar: AppBar(
          title: Text(text.editProfile),
          actions: [
            TextButton(
              onPressed: _busy || _me == null || limits == null ? null : () => _save(text, limits),
              child: Text(text.save),
            ),
          ],
        ),
        body: _me == null || limits == null
            ? Center(
                child: profile.hasError
                    ? TextButton(
                        onPressed: () => ref.invalidate(myProfileProvider),
                        child: Text('${text.networkError} ${text.retry}'),
                      )
                    : const CircularProgressIndicator(),
              )
            : _form(text, limits),
      ),
    );
  }

  Widget _form(AppLocalizations text, Limits limits) {
    final changeable = _me!.nicknameChangeableAt;
    final thisYear = DateTime.now().year;
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        if (_failure != null)
          Text(_failure!, style: TextStyle(color: Theme.of(context).colorScheme.error)),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            for (final preset in limits.avatarPresets)
              ChoiceChip(
                key: Key(preset),
                avatar: PresetAvatar(preset, size: 32),
                label: Text(preset.split('-').last),
                selected: preset == _avatar,
                onSelected: (_) => setState(() => _avatar = preset),
              ),
          ],
        ),
        const SizedBox(height: 16),
        TextField(
          key: const Key('nickname'),
          controller: _nickname,
          enabled: changeable == null,
          maxLength: limits.nicknameMax,
          maxLengthEnforcement: MaxLengthEnforcement.none,
          decoration: InputDecoration(
            labelText: text.nicknameLabel,
            helperText: changeable == null
                ? null
                : text.nicknameChangeableOn(DateFormat('dd/MM/yyyy').format(changeable.toLocal())),
            errorText: _errors['nickname'],
          ),
        ),
        for (final (name, label) in [
          ('bio', text.bioLabel),
          ('favorite_player_text', text.favoritePlayer),
          ('favorite_era_text', text.favoriteEra),
          ('favorite_topics_text', text.favoriteTopics),
        ])
          _withLevel(
            name,
            TextField(
              key: Key(name),
              controller: _fields[name],
              maxLines: name == 'bio' ? 4 : 1,
              minLines: 1,
              maxLength: name == 'bio' ? limits.bioMax : limits.favoriteMax,
              maxLengthEnforcement: MaxLengthEnforcement.none,
              decoration: InputDecoration(labelText: label, errorText: _errors[name]),
            ),
          ),
        _withLevel(
          'fan_since_year',
          DropdownButtonFormField<int?>(
            key: const Key('fan_since_year'),
            initialValue: _year,
            decoration: InputDecoration(
              labelText: text.fanSinceLabel,
              errorText: _errors['fan_since_year'],
            ),
            items: [
              DropdownMenuItem(child: Text(text.notSet)),
              for (var year = thisYear; year >= limits.fanSinceMinYear; year--)
                DropdownMenuItem(value: year, child: Text('$year')),
            ],
            onChanged: (year) => setState(() => _year = year),
          ),
        ),
      ],
    );
  }

  Widget _withLevel(String name, Widget field) => Row(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Expanded(child: field),
      VisibilityPicker(
        key: Key('level_$name'),
        value: _levels[name]!,
        onChanged: (level) => setState(() => _levels[name] = level),
      ),
    ],
  );
}
