import 'package:flutter/widgets.dart';
import 'package:shadcn_ui/shadcn_ui.dart';

/// Design tokens for marioflet's shadcn-style theme.
///
/// Mirrors `marioflet/tokens.py`. Values follow Forui preset `fcbbbd`
/// (Mist base + Blue primary + Lucide + Large radius). All lengths are in pt,
/// which is the same unit as Flutter/Flet logical pixels (dp).
const double kMfRadius = 20;
const double kMfBorderWidth = 1;

const double kMfSpace1 = 4;
const double kMfSpace2 = 8;
const double kMfSpace3 = 12;
const double kMfSpace4 = 16;
const double kMfSpace5 = 20;
const double kMfSpace6 = 24;
const double kMfSpace8 = 32;

const double kMfFieldHeightXs = 24;
const double kMfFieldHeightSm = 32;
const double kMfFieldHeightMd = 36;
const double kMfFieldHeightLg = 40;
const double kMfIconButtonSize = kMfFieldHeightMd;

const double kMfFontSizeXs3 = 8;
const double kMfFontSizeXs2 = 10;
const double kMfFontSizeXs = 12;
const double kMfFontSizeSm = 14;
const double kMfFontSizeMd = 16;
const double kMfFontSizeLg = 18;
const double kMfFontSizeXl = 20;
const double kMfFontSizeXl2 = 22;
const double kMfFontSizeXl3 = 30;
const double kMfFontSizeXl4 = 36;

const ShadColorScheme kMfLightColorScheme = ShadColorScheme(
  background: Color(0xFFFFFFFF),
  foreground: Color(0xFF090B0C),
  card: Color(0xFFFFFFFF),
  cardForeground: Color(0xFF090B0C),
  popover: Color(0xFFFFFFFF),
  popoverForeground: Color(0xFF090B0C),
  primary: Color(0xFF0969DA),
  primaryForeground: Color(0xFFEFF6FF),
  secondary: Color(0xFFF1F3F3),
  secondaryForeground: Color(0xFF161B1D),
  muted: Color(0xFFF1F3F3),
  mutedForeground: Color(0xFF67787C),
  accent: Color(0xFFF1F3F3),
  accentForeground: Color(0xFF161B1D),
  destructive: Color(0xFFE7000B),
  destructiveForeground: Color(0xFFFAFAFA),
  border: Color(0xFFE3E7E8),
  input: Color(0xFFE3E7E8),
  ring: Color(0xFF0969DA),
  selection: Color(0xFFB4D7FF),
);

const ShadColorScheme kMfDarkColorScheme = ShadColorScheme(
  background: Color(0xFF090B0C),
  foreground: Color(0xFFF9FBFB),
  card: Color(0xFF161B1D),
  cardForeground: Color(0xFFF9FBFB),
  popover: Color(0xFF161B1D),
  popoverForeground: Color(0xFFF9FBFB),
  primary: Color(0xFF193CBB),
  primaryForeground: Color(0xFFEFF6FF),
  secondary: Color(0xFF22292B),
  secondaryForeground: Color(0xFFF9FBFB),
  muted: Color(0xFF22292B),
  mutedForeground: Color(0xFF9CA8AB),
  accent: Color(0xFF22292B),
  accentForeground: Color(0xFFF9FBFB),
  destructive: Color(0xFFFF6467),
  destructiveForeground: Color(0xFFFAFAFA),
  border: Color(0x1AFFFFFF),
  input: Color(0x1AFFFFFF),
  ring: Color(0xFF193CBB),
  selection: Color(0xFF355172),
);

const ShadButtonSizesTheme kMfButtonSizes = ShadButtonSizesTheme(
  sm: ShadButtonSizeTheme(
    height: kMfFieldHeightSm,
    padding: EdgeInsets.symmetric(horizontal: 12, vertical: 4),
  ),
  regular: ShadButtonSizeTheme(
    height: kMfFieldHeightMd,
    padding: EdgeInsets.symmetric(horizontal: 16, vertical: 8),
  ),
  lg: ShadButtonSizeTheme(
    height: kMfFieldHeightLg,
    padding: EdgeInsets.symmetric(horizontal: 24, vertical: 8),
  ),
  icon: ShadButtonSizeTheme(
    height: kMfIconButtonSize,
    width: kMfIconButtonSize,
    padding: EdgeInsets.zero,
  ),
);

TextStyle _mfTextStyle({
  required double fontSize,
  required String fontFamily,
  required List<String> fontFallbacks,
  double height = 1.2,
  FontWeight fontWeight = FontWeight.w400,
  FontStyle fontStyle = FontStyle.normal,
  double letterSpacing = 0,
}) {
  return TextStyle(
    fontSize: fontSize,
    height: height,
    fontWeight: fontWeight,
    fontStyle: fontStyle,
    letterSpacing: letterSpacing,
    fontFamily: fontFamily.isEmpty ? null : fontFamily,
    fontFamilyFallback: fontFallbacks.isEmpty ? null : fontFallbacks,
    leadingDistribution: TextLeadingDistribution.even,
  );
}

ShadTextTheme mfTextTheme({
  required String fontFamily,
  required List<String> fontFallbacks,
  required String monoFontFamily,
  required List<String> monoFontFallbacks,
}) {
  TextStyle style({
    required double fontSize,
    required double height,
    FontWeight fontWeight = FontWeight.w400,
    FontStyle fontStyle = FontStyle.normal,
    double letterSpacing = 0,
  }) => _mfTextStyle(
    fontSize: fontSize,
    height: height,
    fontWeight: fontWeight,
    fontStyle: fontStyle,
    letterSpacing: letterSpacing,
    fontFamily: fontFamily,
    fontFallbacks: fontFallbacks,
  );

  // `canMerge: false` keeps the configured font family authoritative instead of
  // inheriting shadcn's bundled Geist family when the UI font is the system
  // default (an empty family).
  return ShadTextTheme.custom(
    canMerge: false,
    family: fontFamily,
    h1Large: style(
      fontSize: kMfFontSizeXl4,
      height: 2.5,
      fontWeight: FontWeight.w800,
      letterSpacing: -0.4,
    ),
    h1: style(
      fontSize: kMfFontSizeXl3,
      height: 2.25,
      fontWeight: FontWeight.w800,
      letterSpacing: -0.4,
    ),
    h2: style(
      fontSize: kMfFontSizeXl2,
      height: 2.0,
      fontWeight: FontWeight.w600,
      letterSpacing: -0.4,
    ),
    h3: style(
      fontSize: kMfFontSizeXl,
      height: 1.75,
      fontWeight: FontWeight.w600,
      letterSpacing: -0.4,
    ),
    h4: style(
      fontSize: kMfFontSizeLg,
      height: 1.75,
      fontWeight: FontWeight.w600,
      letterSpacing: -0.4,
    ),
    p: style(fontSize: kMfFontSizeMd, height: 1.5),
    blockquote: style(
      fontSize: kMfFontSizeMd,
      height: 1.5,
      fontStyle: FontStyle.italic,
    ),
    table: style(
      fontSize: kMfFontSizeMd,
      height: 1.5,
      fontWeight: FontWeight.w700,
    ),
    list: style(fontSize: kMfFontSizeMd, height: 1.5),
    lead: style(fontSize: kMfFontSizeXl, height: 1.75),
    large: style(
      fontSize: kMfFontSizeLg,
      height: 1.75,
      fontWeight: FontWeight.w600,
    ),
    small: style(
      fontSize: kMfFontSizeSm,
      height: 1.25,
      fontWeight: FontWeight.w500,
    ),
    muted: style(fontSize: kMfFontSizeSm, height: 1.25),
    custom: {
      'mono': _mfTextStyle(
        fontSize: kMfFontSizeSm,
        height: 1.25,
        fontFamily: monoFontFamily,
        fontFallbacks: monoFontFallbacks,
      ),
    },
  );
}
