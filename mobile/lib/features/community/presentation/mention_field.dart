import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:hangmu_api/hangmu_api.dart';

import '../../../core/api_failure.dart';
import '../../profile/presentation/preset_avatar.dart';
import '../application/writing.dart';

/// The text of a composer with the members picked after "@" (R7, HM-COMM-107). Only the members
/// whose "@nickname" is still in the text when it is sent are mentioned; the server checks each
/// one again and drops those it may not mention.
class MentionController extends TextEditingController {
  MentionController({super.text});

  static final _typing = RegExp(r'(^|\s)@([^\s@]{1,100})$');
  final _picked = <String, String>{};

  /// What follows the "@" just before the cursor, or null when the cursor is not after one.
  String? get query {
    final at = selection.baseOffset;
    if (at < 0 || at > text.length) {
      return null;
    }
    return _typing.firstMatch(text.substring(0, at))?.group(2);
  }

  void pick(Author member) {
    final typed = query;
    if (typed == null) {
      return;
    }
    final at = selection.baseOffset;
    final start = at - typed.length - 1;
    final inserted = '@${member.nickname} ';
    _picked[member.nickname] = member.id;
    value = TextEditingValue(
      text: text.replaceRange(start, at, inserted),
      selection: TextSelection.collapsed(offset: start + inserted.length),
    );
  }

  /// Starts the text with [member], as a reply does (12.5 COMM-04).
  void mention(Author member) {
    final inserted = '@${member.nickname} ';
    _picked[member.nickname] = member.id;
    value = TextEditingValue(
      text: inserted,
      selection: TextSelection.collapsed(offset: inserted.length),
    );
  }

  List<String> get mentions => [
    for (final MapEntry(key: nickname, value: id) in _picked.entries)
      if (text.contains('@$nickname')) id,
  ];
}

/// The members offered while "@" is typed, read from the server a moment after the typing stops.
/// The list is the same whatever the post (DEC-065 item 11).
class MentionSuggestions extends ConsumerStatefulWidget {
  const MentionSuggestions(this.controller, {super.key});

  final MentionController controller;

  @override
  ConsumerState<MentionSuggestions> createState() => _MentionSuggestionsState();
}

class _MentionSuggestionsState extends ConsumerState<MentionSuggestions> {
  Timer? _wait;
  String? _asked;
  List<Author> _found = const [];

  @override
  void initState() {
    super.initState();
    widget.controller.addListener(_changed);
  }

  @override
  void dispose() {
    _wait?.cancel();
    widget.controller.removeListener(_changed);
    super.dispose();
  }

  void _changed() {
    final typed = widget.controller.query;
    if (typed == _asked) {
      return;
    }
    _asked = typed;
    _wait?.cancel();
    if (typed == null) {
      setState(() => _found = const []);
      return;
    }
    _wait = Timer(const Duration(milliseconds: 250), () async {
      try {
        final found = await ref.read(writingProvider.notifier).candidates(typed);
        if (mounted && widget.controller.query == typed) {
          setState(() => _found = found);
        }
      } on ApiFailure {
        if (mounted) {
          setState(() => _found = const []);
        }
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    if (_found.isEmpty) {
      return const SizedBox.shrink();
    }
    return ConstrainedBox(
      constraints: const BoxConstraints(maxHeight: 220),
      child: Material(
        elevation: 2,
        child: ListView(
          shrinkWrap: true,
          children: [
            for (final member in _found)
              ListTile(
                key: Key('mention-${member.id}'),
                dense: true,
                leading: PresetAvatar(member.avatarPreset, size: 28),
                title: Text(member.nickname),
                onTap: () {
                  widget.controller.pick(member);
                  setState(() => _found = const []);
                },
              ),
          ],
        ),
      ),
    );
  }
}
