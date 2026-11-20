import 'package:flutter/material.dart';

/// Semantic colour tokens (P-E §E.6). One dark theme (DEC-052, 01 §1.6.5); a light theme only needs
/// another set of these values. Deep red carries white text; on dark surfaces red text and icons use
/// the lighter red. No club crest, kit colours or brand assets (AGENTS.md, DEC-011).
///
/// Contrast (WCAG 1.4.3): white on [brandPrimary] 6.6:1; [brandOnDark] on [bgBase] 8.3:1;
/// [textSecondary] on [bgBase] 10:1.
abstract final class HangMuColors {
  static const bgBase = Color(0xFF121212);
  static const bgRaised = Color(0xFF1E1E1E);
  static const surfaceCard = Color(0xFF262626);
  static const textPrimary = Color(0xFFF5F5F5);
  static const textSecondary = Color(0xFFBDBDBD);
  static const brandPrimary = Color(0xFFB71C1C);
  static const brandOnPrimary = Color(0xFFFFFFFF);
  static const brandOnDark = Color(0xFFFF8A80);
  static const statusError = Color(0xFFFF6E6E);
  static const borderSubtle = Color(0xFF3A3A3A);
}

ThemeData hangMuTheme() {
  const scheme = ColorScheme(
    brightness: Brightness.dark,
    primary: HangMuColors.brandPrimary,
    onPrimary: HangMuColors.brandOnPrimary,
    secondary: HangMuColors.brandOnDark,
    onSecondary: HangMuColors.bgBase,
    error: HangMuColors.statusError,
    onError: HangMuColors.bgBase,
    surface: HangMuColors.bgBase,
    onSurface: HangMuColors.textPrimary,
    surfaceContainerLow: HangMuColors.bgRaised,
    surfaceContainerHighest: HangMuColors.surfaceCard,
    onSurfaceVariant: HangMuColors.textSecondary,
    outline: HangMuColors.borderSubtle,
  );
  return ThemeData(
    colorScheme: scheme,
    useMaterial3: true,
    scaffoldBackgroundColor: HangMuColors.bgBase,
  );
}
