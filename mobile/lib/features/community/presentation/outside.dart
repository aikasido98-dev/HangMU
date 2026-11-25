import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';
import 'package:share_plus/share_plus.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../../core/providers.dart';
import '../../../l10n/gen/app_localizations.dart';

part 'outside.g.dart';

/// Opens a link in the browser or its app (HM-COMM-116); tests replace it.
@Riverpod(keepAlive: true)
Future<bool> Function(Uri link) linkOpener(Ref ref) =>
    (link) => launchUrl(link, mode: LaunchMode.externalApplication);

/// The share sheet of the system (HM-COMM-101); tests replace it.
@Riverpod(keepAlive: true)
Future<void> Function(String text) sharer(Ref ref) =>
    (text) async => SharePlus.instance.share(ShareParams(text: text));

/// `https://{APP_DOMAIN}/post/{id}`, or null while the build has no domain (X-02): sharing then
/// stays hidden rather than send a placeholder domain (DEC-065 item 14). The link carries no
/// content of the post (DEC-051).
String? postLink(WidgetRef ref, String postId) {
  final domain = ref.read(appConfigProvider).appDomain;
  return domain.isEmpty ? null : 'https://$domain/post/$postId';
}

/// "Bạn sắp rời Hang MU tới {domain}" before any link of a post or comment opens; the app never
/// previews it and the server never fetches it (DEC-050).
Future<void> leaveFor(BuildContext context, WidgetRef ref, Uri link) async {
  final text = AppLocalizations.of(context);
  final go = await showDialog<bool>(
    context: context,
    builder: (context) => AlertDialog(
      title: Text(text.leaveApp(link.host)),
      actions: [
        TextButton(onPressed: () => Navigator.pop(context, false), child: Text(text.stay)),
        FilledButton(onPressed: () => Navigator.pop(context, true), child: Text(text.goOn)),
      ],
    ),
  );
  if (go ?? false) {
    await ref.read(linkOpenerProvider)(link);
  }
}

Future<void> copyLink(BuildContext context, String link) async {
  final text = AppLocalizations.of(context);
  final messenger = ScaffoldMessenger.of(context);
  await Clipboard.setData(ClipboardData(text: link));
  messenger.showSnackBar(SnackBar(content: Text(text.linkCopied)));
}
