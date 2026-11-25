import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../l10n/gen/app_localizations.dart';
import 'outside.dart';

final _link = RegExp(r'\bhttps?://[^\s<>]+', caseSensitive: false);

/// The text of a post or comment as its author wrote it; `http://` and `https://` links are words
/// one can tap, which open the warning of [leaveFor] (HM-COMM-116). With [lines], the text folds
/// after that many lines with "Xem thêm" (12.5, `ui.feed.card.collapsed_lines`).
class LinkedText extends ConsumerStatefulWidget {
  const LinkedText(this.text, {super.key, this.lines});

  final String text;
  final int? lines;

  @override
  ConsumerState<LinkedText> createState() => _LinkedTextState();
}

class _LinkedTextState extends ConsumerState<LinkedText> {
  final _taps = <TapGestureRecognizer>[];
  bool _open = false;

  @override
  void dispose() {
    for (final tap in _taps) {
      tap.dispose();
    }
    super.dispose();
  }

  TextSpan _spans(TextStyle style, Color linkColor) {
    for (final tap in _taps) {
      tap.dispose();
    }
    _taps.clear();
    final spans = <InlineSpan>[];
    var at = 0;
    for (final match in _link.allMatches(widget.text)) {
      spans.add(TextSpan(text: widget.text.substring(at, match.start)));
      final link = Uri.tryParse(match.group(0)!);
      final tap = TapGestureRecognizer()
        ..onTap = link == null ? null : () => leaveFor(context, ref, link);
      _taps.add(tap);
      spans.add(
        TextSpan(
          text: match.group(0),
          style: TextStyle(color: linkColor, decoration: TextDecoration.underline),
          recognizer: tap,
        ),
      );
      at = match.end;
    }
    spans.add(TextSpan(text: widget.text.substring(at)));
    return TextSpan(style: style, children: spans);
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final style = theme.textTheme.bodyMedium!;
    final spans = _spans(style, theme.colorScheme.secondary);
    final lines = _open ? null : widget.lines;
    return LayoutBuilder(
      builder: (context, size) {
        final painter = TextPainter(
          text: spans,
          maxLines: lines,
          textDirection: Directionality.of(context),
        )..layout(maxWidth: size.maxWidth);
        final folded = lines != null && painter.didExceedMaxLines;
        painter.dispose();
        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text.rich(spans, maxLines: lines, overflow: folded ? TextOverflow.ellipsis : null),
            if (folded)
              TextButton(
                style: TextButton.styleFrom(padding: EdgeInsets.zero),
                onPressed: () => setState(() => _open = true),
                child: Text(AppLocalizations.of(context).seeMore),
              ),
          ],
        );
      },
    );
  }
}
