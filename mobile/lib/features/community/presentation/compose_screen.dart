import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:hangmu_api/hangmu_api.dart';

import '../../../core/api_failure.dart';
import '../../../core/claims.dart';
import '../../../core/limits.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../application/community.dart';
import '../application/rules.dart';
import '../application/writing.dart';
import 'mention_field.dart';
import 'write_failure.dart';

/// COMM-02 (12.5, P-E E.9.1): a new post, or the edit of post [postId]. The text shows as it will
/// be posted; there is no separate preview (HM-COMM-109). The draft is kept on the phone as it is
/// typed, and opening the composer again asks "Tiếp tục bản nháp?" (AC-COMM-31). Leaving with
/// text asks "Bỏ bản nháp?": keep it for later or drop it (HM-NAV-003, DEC-066). A refused text
/// stays here with the reason, to be changed; there is no "post anyway" (12, over P-E E.9.1). The
/// count shows once a tenth of `comm.post.max_chars` is left. A member aged 13–15 is told that the
/// post waits for a moderator (R40). No image button while images are off (HM-COMM-118). Done,
/// the app opens the post (COMM-02 → COMM-03).
class ComposeScreen extends ConsumerStatefulWidget {
  const ComposeScreen({super.key, this.postId, this.openAfter = false});

  final String? postId;

  /// An edit started outside COMM-03 opens the post when it is saved.
  final bool openAfter;

  @override
  ConsumerState<ComposeScreen> createState() => _ComposeScreenState();
}

class _ComposeScreenState extends ConsumerState<ComposeScreen> {
  final _text = MentionController();
  late final Drafting _drafts = ref.read(draftingProvider.notifier);
  Post? _editing;
  bool _ready = false;
  bool _busy = false;
  bool _gone = false;
  bool _left = false;
  String? _refused;
  String _opened = '';
  String _saved = '';
  Timer? _keep;

  String get _slot => widget.postId == null ? postSlot() : editSlot(widget.postId!);

  bool get _unsaved => _ready && !_left && !isBlank(_text.text) && _text.text != _opened;

  @override
  void initState() {
    super.initState();
    _text.addListener(_typed);
    _start();
  }

  @override
  void dispose() {
    _flush();
    _text.dispose();
    super.dispose();
  }

  Future<void> _start() async {
    var start = '';
    if (widget.postId != null) {
      try {
        _editing = await ref.read(postDetailProvider(widget.postId!).future);
        start = _editing!.body;
      } on Object {
        if (mounted) {
          setState(() => _gone = true);
        }
        return;
      }
    }
    _opened = start;
    final kept = await _drafts.load(_slot);
    if (!mounted) {
      return;
    }
    if (kept != null && !isBlank(kept) && kept != start) {
      final text = AppLocalizations.of(context);
      final resume = await showDialog<bool>(
        context: context,
        barrierDismissible: false,
        builder: (context) => AlertDialog(
          title: Text(text.resumeDraft),
          actions: [
            TextButton(
              key: const Key('draft-drop'),
              onPressed: () => Navigator.pop(context, false),
              child: Text(text.discard),
            ),
            FilledButton(
              key: const Key('draft-resume'),
              onPressed: () => Navigator.pop(context, true),
              child: Text(text.continueLabel),
            ),
          ],
        ),
      );
      // Only "Bỏ" drops the draft; a back press on the question keeps it.
      if (resume == false) {
        await _drafts.sent(_slot);
      } else {
        start = kept;
      }
    }
    if (!mounted) {
      return;
    }
    _saved = start;
    _text.text = start;
    setState(() => _ready = true);
  }

  void _typed() {
    _keep?.cancel();
    _keep = Timer(const Duration(milliseconds: 400), _flush);
    setState(() => _refused = null);
  }

  void _flush() {
    _keep?.cancel();
    final typed = _text.text;
    if (!_ready || typed == _saved) {
      return;
    }
    _saved = typed;
    unawaited(_drafts.save(_slot, typed));
  }

  /// HM-NAV-003: keep the draft for later, drop it, or stay.
  Future<void> _leave(AppLocalizations text) async {
    final choice = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text(text.discardDraft),
        actions: [
          TextButton(
            key: const Key('leave-keep'),
            onPressed: () => Navigator.pop(context, false),
            child: Text(text.keepDraft),
          ),
          TextButton(
            key: const Key('leave-drop'),
            onPressed: () => Navigator.pop(context, true),
            child: Text(text.discard),
          ),
        ],
      ),
    );
    if (choice == null || !mounted) {
      return;
    }
    if (choice) {
      _keep?.cancel();
      _saved = _text.text;
      await _drafts.sent(_slot);
    } else {
      _flush();
    }
    _left = true;
    if (mounted) {
      context.pop();
    }
  }

  Future<void> _post(AppLocalizations text) async {
    final body = _text.text.trim();
    setState(() => _busy = true);
    try {
      final writing = ref.read(writingProvider.notifier);
      final editing = _editing;
      final post = editing == null
          ? await writing.publish(body, _text.mentions)
          : await writing.edit(editing, body, _text.mentions);
      _keep?.cancel();
      _saved = _text.text;
      _left = true;
      unawaited(HapticFeedback.mediumImpact()); // haptic.success (P-E E.8)
      if (!mounted) {
        return;
      }
      if (editing == null || widget.openAfter) {
        context.pushReplacement('/post/${post.id}');
      } else {
        context.pop();
      }
    } on ApiFailure catch (failure) {
      if (!mounted) {
        return;
      }
      if (failure.code == 'COMM_CONTENT_BLOCKED') {
        setState(() => _refused = text.contentBlocked);
      } else {
        if (failure.code == 'PRECONDITION_FAILED' && widget.postId != null) {
          ref.invalidate(postDetailProvider(widget.postId!));
          try {
            _editing = await ref.read(postDetailProvider(widget.postId!).future);
          } on Object {
            if (mounted) {
              setState(() => _gone = true); // the post went away meanwhile
            }
            return;
          }
        }
        if (mounted) {
          ScaffoldMessenger.of(context)
              .showSnackBar(SnackBar(content: Text(writeFailure(text, failure, ref))));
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
    final max = ref.watch(limitsProvider).value?.postMax;
    final length = lengthOf(_text.text);
    final over = max != null && length > max;
    final near = max != null && length * 10 >= max * 9;
    final premoderated = ref.watch(claimsProvider)?.premoderated ?? false;
    final ready = _ready && !_busy && !over && !isBlank(_text.text);
    return PopScope(
      canPop: !_unsaved,
      onPopInvokedWithResult: (popped, _) {
        if (!popped) {
          _leave(text);
        }
      },
      child: Scaffold(
        appBar: AppBar(
          leading: IconButton(
            key: const Key('compose-close'),
            tooltip: text.close,
            icon: const Icon(Icons.close),
            onPressed: () => Navigator.maybePop(context),
          ),
          title: Text(widget.postId == null ? text.newPostTitle : text.editPostTitle),
          actions: [
            Padding(
              padding: const EdgeInsets.only(right: 8),
              child: FilledButton(
                key: const Key('compose-send'),
                onPressed: ready ? () => _post(text) : null,
                child: Text(widget.postId == null ? text.postAction : text.save),
              ),
            ),
          ],
        ),
        body: _gone
            ? Center(
                child: Padding(padding: const EdgeInsets.all(24), child: Text(text.deniedGeneric)),
              )
            : SafeArea(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      if (premoderated)
                        Padding(
                          padding: const EdgeInsets.only(bottom: 8),
                          child: Text(
                            text.premodNotice,
                            key: const Key('premod-notice'),
                            style: Theme.of(context).textTheme.bodySmall,
                          ),
                        ),
                      if (_refused != null)
                        MaterialBanner(
                          key: const Key('refused'),
                          content: Text(_refused!),
                          actions: [
                            TextButton(
                              onPressed: () => setState(() => _refused = null),
                              child: Text(text.fixText),
                            ),
                          ],
                        ),
                      Expanded(
                        child: TextField(
                          key: const Key('compose-field'),
                          controller: _text,
                          enabled: _ready,
                          autofocus: true,
                          expands: true,
                          maxLines: null,
                          textAlignVertical: TextAlignVertical.top,
                          textCapitalization: TextCapitalization.sentences,
                          decoration: InputDecoration(
                            hintText: text.composerPrompt,
                            border: InputBorder.none,
                            errorText: over ? text.tooLong(max) : null,
                          ),
                        ),
                      ),
                      MentionSuggestions(_text),
                      if (near)
                        Align(
                          alignment: Alignment.centerRight,
                          child: Text(
                            '$length/$max',
                            key: const Key('compose-counter'),
                            style: TextStyle(
                              color: over ? Theme.of(context).colorScheme.error : null,
                            ),
                          ),
                        ),
                    ],
                  ),
                ),
              ),
      ),
    );
  }
}
