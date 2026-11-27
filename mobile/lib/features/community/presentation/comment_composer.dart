import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:hangmu_api/hangmu_api.dart';

import '../../../core/api_failure.dart';
import '../../../core/claims.dart';
import '../../../core/limits.dart';
import '../../../l10n/gen/app_localizations.dart';
import '../application/rules.dart';
import '../application/writing.dart';
import 'mention_field.dart';
import 'write_failure.dart';

/// What the composer at the foot of COMM-03 and COMM-04 writes: a comment on the post, a reply to
/// [comment], or the edit of [comment].
class Target {
  const Target.post(this.postId) : comment = null, editing = false;
  const Target.reply(this.postId, Comment this.comment) : editing = false;
  const Target.edit(this.postId, Comment this.comment) : editing = true;

  final String postId;
  final Comment? comment;
  final bool editing;

  String get slot => switch (comment) {
    null => commentSlot(postId),
    final comment when editing => commentEditSlot(comment.id),
    final comment => replySlot(comment.id),
  };

  @override
  bool operator ==(Object other) =>
      other is Target && other.slot == slot && other.comment?.id == comment?.id;

  @override
  int get hashCode => slot.hashCode;
}

/// The composer at the foot of COMM-03 and COMM-04. What is typed is kept as a draft on the phone
/// for each target and goes with the key it was first sent with (DEC-065 item 15). A member aged
/// 13–15 is told that what they write waits for a moderator (R40).
class CommentComposer extends ConsumerStatefulWidget {
  const CommentComposer(this.target, {super.key, this.onCancel, this.focus});

  final Target target;

  /// Back to the default target; null when [target] is the default.
  final VoidCallback? onCancel;
  final FocusNode? focus;

  @override
  ConsumerState<CommentComposer> createState() => _CommentComposerState();
}

class _CommentComposerState extends ConsumerState<CommentComposer> {
  final _text = MentionController();
  Timer? _keep;
  bool _busy = false;
  String _saved = '';
  String? _failed;

  // Kept from the start: the draft is still saved while the composer goes away.
  late final Drafting _drafts = ref.read(draftingProvider.notifier);

  @override
  void initState() {
    super.initState();
    _load(widget.target);
    _text.addListener(_typed);
  }

  @override
  void didUpdateWidget(CommentComposer old) {
    super.didUpdateWidget(old);
    if (old.target != widget.target) {
      _flush(old.target);
      _load(widget.target);
    }
  }

  @override
  void dispose() {
    _flush(widget.target);
    _text.dispose();
    super.dispose();
  }

  Future<void> _load(Target target) async {
    final kept = await _drafts.load(target.slot);
    if (!mounted || target != widget.target) {
      return;
    }
    _saved = kept ?? (target.editing ? target.comment!.body ?? '' : '');
    _text.text = _saved;
    // A reply starts with the member answered (12.5 COMM-04, HM-COMM-106), never oneself.
    final answered = target.editing ? null : target.comment?.author;
    if (_saved.isEmpty && answered != null && answered.id != ref.read(claimsProvider)?.userId) {
      _text.mention(answered);
      _saved = _text.text; // not a draft until the member writes something
    }
    widget.focus?.requestFocus();
  }

  void _typed() {
    _keep?.cancel();
    _keep = Timer(const Duration(milliseconds: 400), () => _flush(widget.target));
    setState(() => _failed = null);
  }

  void _flush(Target target) {
    _keep?.cancel();
    final typed = _text.text;
    if (typed == _saved) {
      return;
    }
    _saved = typed;
    unawaited(_drafts.save(target.slot, typed));
  }

  Future<void> _send(AppLocalizations text) async {
    final body = _text.text.trim();
    if (isBlank(body) || _busy) {
      return;
    }
    final target = widget.target;
    setState(() {
      _busy = true;
      _failed = null;
    });
    try {
      final writing = ref.read(writingProvider.notifier);
      final done = target.editing
          ? await writing.editComment(target.comment!, body, _text.mentions)
          : await writing.comment(
              target.postId,
              target.slot,
              body,
              parentId: target.comment?.id,
              mentions: _text.mentions,
            );
      _keep?.cancel();
      _saved = '';
      _text.clear();
      if (!mounted) {
        return;
      }
      if (done.status == ContentStatus.pendingModeration) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(text.commentWaits)));
      }
      widget.onCancel?.call();
    } on ApiFailure catch (failure) {
      // Said here, not in a snack bar that would cover the field.
      if (mounted) {
        setState(() => _failed = writeFailure(text, failure, ref));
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
    final target = widget.target;
    final max = ref.watch(limitsProvider).value?.commentMax;
    final length = lengthOf(_text.text);
    final over = max != null && length > max;
    // Like COMM-02, the count shows once a tenth of the limit is left (12.5, DEC-066).
    final near = max != null && length * 10 >= max * 9;
    final premoderated = ref.watch(claimsProvider)?.premoderated ?? false;
    final what = switch (target) {
      Target(editing: true) => text.editingComment,
      Target(comment: final Comment comment) => text.replyingTo(comment.author?.nickname ?? ''),
      _ => null,
    };
    return Material(
      elevation: 4,
      child: SafeArea(
        top: false,
        child: Padding(
          padding: const EdgeInsets.fromLTRB(12, 4, 4, 4),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              MentionSuggestions(_text),
              if (what != null)
                Row(
                  children: [
                    Expanded(child: Text(what, style: Theme.of(context).textTheme.bodySmall)),
                    if (widget.onCancel != null)
                      IconButton(
                        key: const Key('composer-cancel'),
                        tooltip: text.cancel,
                        icon: const Icon(Icons.close, size: 18),
                        onPressed: widget.onCancel,
                      ),
                  ],
                ),
              if (premoderated)
                Text(text.premodNotice, style: Theme.of(context).textTheme.bodySmall),
              if (_failed != null)
                Text(
                  _failed!,
                  key: const Key('comment-failed'),
                  style: TextStyle(color: Theme.of(context).colorScheme.error),
                ),
              Row(
                children: [
                  Expanded(
                    child: TextField(
                      key: const Key('comment-field'),
                      controller: _text,
                      focusNode: widget.focus,
                      minLines: 1,
                      maxLines: 5,
                      textCapitalization: TextCapitalization.sentences,
                      decoration: InputDecoration(
                        hintText: target.comment == null ? text.writeComment : text.writeReply,
                        errorText: over ? text.tooLong(max) : null,
                        counterText: near ? '$length/$max' : null,
                        border: InputBorder.none,
                      ),
                    ),
                  ),
                  IconButton(
                    key: const Key('comment-send'),
                    tooltip: text.send,
                    onPressed: isBlank(_text.text) || over || _busy ? null : () => _send(text),
                    icon: const Icon(Icons.send),
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}
