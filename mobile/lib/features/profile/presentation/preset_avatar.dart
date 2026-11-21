import 'package:flutter/material.dart';

/// Stand-in art for the preset avatars (`media.avatar.preset_ids`) until the designer's set of 24
/// illustrations arrives (ASM-210, DEC-061 mục 5, DEC-064 item 14): a colour and a football motif
/// picked by the preset number. No crest, kit or real player (AGENTS.md). Unknown ids get a plain
/// circle, so a new preset added by admins never breaks a screen.
class PresetAvatar extends StatelessWidget {
  const PresetAvatar(this.presetId, {this.size = 40, super.key});

  final String? presetId;
  final double size;

  static const _colours = [
    Color(0xFF6D4C41),
    Color(0xFF00695C),
    Color(0xFF283593),
    Color(0xFF6A1B9A),
    Color(0xFF2E7D32),
    Color(0xFF455A64),
  ];
  static const _motifs = [Icons.sports_soccer, Icons.stadium, Icons.flag, Icons.campaign];

  @override
  Widget build(BuildContext context) {
    final number = int.tryParse(presetId?.split('-').last ?? '');
    return Semantics(
      label: 'Avatar',
      image: true,
      child: CircleAvatar(
        radius: size / 2,
        backgroundColor: number == null
            ? Theme.of(context).colorScheme.surfaceContainerHighest
            : _colours[number % _colours.length],
        child: number == null
            ? null
            : Icon(
                _motifs[(number ~/ _colours.length) % _motifs.length],
                size: size * 0.55,
                color: Colors.white,
              ),
      ),
    );
  }
}
