import 'package:flutter/widgets.dart';
import 'package:shadcn_ui/shadcn_ui.dart';

/// Design tokens for marioflet's shadcn-style theme.
///
/// Mirrors `marioflet/tokens.py`. Values follow Forui preset `fcbbbd`
/// (Mist base + Blue primary + Inter + Lucide + Large radius). All lengths
/// are in pt, which map 1:1 to Flutter logical pixels (same as Forui's
/// generated theme).
const double kMfRadius = 14;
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

const String kMfFontFamily = 'Inter';
const List<String> kMfFontFamilyFallback = ['Segoe UI'];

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
  primary: Color(0xFF1447E6),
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
  ring: Color(0xFF1447E6),
  selection: Color(0xFFB4D7FF),
);

const ShadColorScheme kMfDarkColorScheme = ShadColorScheme(
  background: Color(0xFF090B0C),
  foreground: Color(0xFFF9FBFB),
  card: Color(0xFF161B1D),
  cardForeground: Color(0xFFF9FBFB),
  popover: Color(0xFF161B1D),
  popoverForeground: Color(0xFFF9FBFB),
  primary: Color(0xFF193CB8),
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
  ring: Color(0xFF193CB8),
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
  FontWeight fontWeight = FontWeight.w400,
  FontStyle fontStyle = FontStyle.normal,
  double letterSpacing = 0,
}) {
  return TextStyle(
    fontSize: fontSize,
    fontWeight: fontWeight,
    fontStyle: fontStyle,
    letterSpacing: letterSpacing,
    fontFamily: kMfFontFamily,
    fontFamilyFallback: kMfFontFamilyFallback,
    leadingDistribution: TextLeadingDistribution.even,
  );
}

ShadTextTheme mfTextTheme() {
  return ShadTextTheme(
    family: kMfFontFamily,
    h1Large: _mfTextStyle(
      fontSize: kMfFontSizeXl4,
      fontWeight: FontWeight.w800,
      letterSpacing: -0.4,
    ),
    h1: _mfTextStyle(
      fontSize: kMfFontSizeXl3,
      fontWeight: FontWeight.w800,
      letterSpacing: -0.4,
    ),
    h2: _mfTextStyle(
      fontSize: kMfFontSizeXl2,
      fontWeight: FontWeight.w600,
      letterSpacing: -0.4,
    ),
    h3: _mfTextStyle(
      fontSize: kMfFontSizeXl,
      fontWeight: FontWeight.w600,
      letterSpacing: -0.4,
    ),
    h4: _mfTextStyle(
      fontSize: kMfFontSizeLg,
      fontWeight: FontWeight.w600,
      letterSpacing: -0.4,
    ),
    p: _mfTextStyle(fontSize: kMfFontSizeMd),
    blockquote: _mfTextStyle(
      fontSize: kMfFontSizeMd,
      fontStyle: FontStyle.italic,
    ),
    table: _mfTextStyle(
      fontSize: kMfFontSizeMd,
      fontWeight: FontWeight.w700,
    ),
    list: _mfTextStyle(fontSize: kMfFontSizeMd),
    lead: _mfTextStyle(fontSize: kMfFontSizeXl),
    large: _mfTextStyle(
      fontSize: kMfFontSizeLg,
      fontWeight: FontWeight.w600,
    ),
    small: _mfTextStyle(
      fontSize: kMfFontSizeSm,
      fontWeight: FontWeight.w500,
    ),
    muted: _mfTextStyle(fontSize: kMfFontSizeSm),
  );
}
