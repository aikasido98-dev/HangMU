import 'package:flutter/material.dart';

/// Material 3 from one seed colour; no club crest, kit or brand assets (AGENTS.md).
ThemeData hangMuTheme() => ThemeData(
  colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFFB71C1C)),
  useMaterial3: true,
);
