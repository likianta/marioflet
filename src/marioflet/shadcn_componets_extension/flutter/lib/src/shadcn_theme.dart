import 'package:flet/flet.dart';
import 'package:flutter/widgets.dart';
import 'package:material_ui/material_ui.dart' show Theme;
import 'package:shadcn_ui/shadcn_ui.dart';

import 'tokens.dart';

/// A superellipse border that still preserves [padding].
///
/// [ShadRoundedSuperellipseBorder] drops padding in its constructor, which
/// would shrink inputs and buttons. This subclass keeps the same border
/// geometry while exposing the padding through an overridden getter so
/// [ShadDecorator] can inset child content as usual.
class _PaddedSuperellipseBorder extends ShadRoundedSuperellipseBorder {
  const _PaddedSuperellipseBorder({
    super.canMerge,
    super.side,
    super.radius,
    EdgeInsetsGeometry? padding,
  }) : _padding = padding;

  final EdgeInsetsGeometry? _padding;

  @override
  EdgeInsetsGeometry? get padding => _padding;

  @override
  ShadBorder merge(ShadBorder? other) {
    if (other == null) return this;
    if (!other.canMerge) return other;
    if (other is ShadRoundedSuperellipseBorder) {
      return _PaddedSuperellipseBorder(
        side: other.side ?? side,
        radius: other.radius ?? radius,
        padding: other.padding ?? _padding,
        canMerge: other.canMerge,
      );
    }
    if (_isUniform(other)) {
      return _PaddedSuperellipseBorder(
        side: other.top,
        radius: other.radius ?? radius,
        padding: other.padding ?? _padding,
        canMerge: other.canMerge,
      );
    }
    return copyWith(
      top: top?.merge(other.top) ?? other.top,
      right: right?.merge(other.right) ?? other.right,
      bottom: bottom?.merge(other.bottom) ?? other.bottom,
      left: left?.merge(other.left) ?? other.left,
      radius: other.radius ?? radius,
      offset: other.offset,
    );
  }

  @override
  ShadBorder copyWith({
    EdgeInsetsGeometry? padding,
    ShadBorderSide? top,
    ShadBorderSide? right,
    ShadBorderSide? bottom,
    ShadBorderSide? left,
    BorderRadiusGeometry? radius,
    double? offset,
  }) {
    return ShadBorder(
      canMerge: canMerge,
      top: top ?? this.top,
      right: right ?? this.right,
      bottom: bottom ?? this.bottom,
      left: left ?? this.left,
      padding: padding ?? _padding,
      radius: radius ?? this.radius,
      offset: offset ?? this.offset,
    );
  }
}

bool _isUniform(ShadBorder border) {
  final top = border.top;
  return top != null &&
      top == border.right &&
      top == border.bottom &&
      top == border.left;
}

ShadBorder? _superBorder(ShadBorder? border) {
  if (border == null) return border;
  if (border is ShadRoundedSuperellipseBorder) return border;
  if (!_isUniform(border)) return border;
  return _PaddedSuperellipseBorder(
    side: border.top,
    radius: border.radius,
    padding: border.padding,
    canMerge: border.canMerge,
  );
}

ShadDecoration? _superDecoration(
  ShadDecoration? decoration, {
  required Color ring,
  required BorderRadius radius,
}) {
  if (decoration == null || decoration.shape == BoxShape.circle) {
    return decoration;
  }
  final border = _superBorder(decoration.border);
  final focused =
      _superBorder(decoration.focusedBorder) ??
      (border == null
          ? null
          : _PaddedSuperellipseBorder(
              side: ShadBorderSide(color: ring, width: 2),
              radius: radius,
              padding: border.padding,
            ));
  return decoration.copyWith(
    border: border,
    focusedBorder: focused,
    errorBorder: _superBorder(decoration.errorBorder),
    secondaryBorder: _superBorder(decoration.secondaryBorder),
    secondaryFocusedBorder: _superBorder(decoration.secondaryFocusedBorder),
    secondaryErrorBorder: _superBorder(decoration.secondaryErrorBorder),
  );
}

ShadThemeData _withSuperellipseTheme(
  ShadThemeData base, {
  required Color ring,
  required BorderRadius radius,
}) {
  ShadDecoration? dec(ShadDecoration? d) =>
      _superDecoration(d, ring: ring, radius: radius);

  ShadButtonTheme? button(ShadButtonTheme? t) =>
      t?.copyWith(decoration: dec(t.decoration));

  final input = base.inputTheme;
  final textarea = base.textareaTheme;
  final inputOtp = base.inputOTPTheme;
  final select = base.selectTheme;
  final popover = base.popoverTheme;
  final tooltip = base.tooltipTheme;
  final contextMenu = base.contextMenuTheme;
  final menubar = base.menubarTheme;
  final sw = base.switchTheme;
  final checkbox = base.checkboxTheme;
  final radio = base.radioTheme;
  final primaryAlert = base.primaryAlertTheme;
  final destructiveAlert = base.destructiveAlertTheme;
  final tabs = base.tabsTheme;
  final calendar = base.calendarTheme;
  final primaryToast = base.primaryToastTheme;
  final destructiveToast = base.destructiveToastTheme;

  return base.copyWith(
    decoration: dec(base.decoration),
    primaryButtonTheme: button(base.primaryButtonTheme),
    secondaryButtonTheme: button(base.secondaryButtonTheme),
    destructiveButtonTheme: button(base.destructiveButtonTheme),
    outlineButtonTheme: button(base.outlineButtonTheme),
    ghostButtonTheme: button(base.ghostButtonTheme),
    linkButtonTheme: button(base.linkButtonTheme),
    inputTheme: input.copyWith(decoration: dec(input.decoration)),
    textareaTheme: textarea.copyWith(decoration: dec(textarea.decoration)),
    inputOTPTheme: inputOtp.copyWith(decoration: dec(inputOtp.decoration)),
    selectTheme: select.copyWith(decoration: dec(select.decoration)),
    popoverTheme: popover.copyWith(decoration: dec(popover.decoration)),
    tooltipTheme: tooltip.copyWith(decoration: dec(tooltip.decoration)),
    contextMenuTheme:
        contextMenu.copyWith(decoration: dec(contextMenu.decoration)),
    menubarTheme: menubar.copyWith(decoration: dec(menubar.decoration)),
    switchTheme: sw.copyWith(decoration: dec(sw.decoration)),
    checkboxTheme: checkbox.copyWith(decoration: dec(checkbox.decoration)),
    radioTheme: radio.copyWith(decoration: dec(radio.decoration)),
    primaryAlertTheme:
        primaryAlert.copyWith(decoration: dec(primaryAlert.decoration)),
    destructiveAlertTheme:
        destructiveAlert.copyWith(decoration: dec(destructiveAlert.decoration)),
    tabsTheme: tabs.copyWith(decoration: dec(tabs.decoration)),
    calendarTheme: calendar.copyWith(decoration: dec(calendar.decoration)),
    primaryToastTheme:
        primaryToast.copyWith(border: _superBorder(primaryToast.border)),
    destructiveToastTheme:
        destructiveToast.copyWith(
            border: _superBorder(destructiveToast.border)),
  );
}

/// Applies marioflet's shadcn-style theme, built from Forui preset `fcbbbd`
/// (Mist base, Blue primary, Lucide icons, Large radius).
///
/// `color_scheme` defaults to `mist`. Any other `flet-shadcn-ui` scheme name
/// falls back to the older behaviour that takes primary/border colors from the
/// enclosing Material theme.
///
/// Font families come from the control's `font_family`/`font_fallbacks` and
/// `mono_font_family`/`mono_font_fallbacks` fields, populated from
/// `mf.set_fonts()` / platform defaults.
///
/// All shadcn borders are converted to superellipse (squircle) shapes using
/// the configured radius. Widgets and panels share one radius token (14).
/// Secondary outward focus rings are disabled: focus is drawn as an inside
/// border instead, which avoids clipping by scroll viewports and keeps control
/// sizes stable while focused.
class ShadcnThemeControl extends StatelessWidget {
  final Control control;

  const ShadcnThemeControl({super.key, required this.control});

  @override
  Widget build(BuildContext context) {
    debugPrint("MarioShadTheme build: ${control.id}");

    final materialTheme = Theme.of(context);
    final materialScheme = materialTheme.colorScheme;
    final brightness =
        control.getBrightness("brightness") ?? materialTheme.brightness;
    final schemeName = control.getString("color_scheme", "mist")!;
    final ShadColorScheme colorScheme;
    if (schemeName == "mist") {
      colorScheme = brightness == Brightness.light
          ? kMfLightColorScheme
          : kMfDarkColorScheme;
    } else {
      final baseScheme = ShadColorScheme.fromName(
        schemeName,
        brightness: brightness,
      );
      final primary = materialScheme.primary;
      colorScheme = baseScheme.copyWith(
        primary: primary,
        primaryForeground: materialScheme.onPrimary,
        ring: primary,
        border: materialScheme.outlineVariant,
        input: materialScheme.outlineVariant,
      );
    }
    final radius = control.getBorderRadius("radius") ??
        const BorderRadius.all(Radius.circular(kMfRadius));
    final fontFamily = control.getString("font_family") ?? '';
    final fontFallbacks =
        control.getList("font_fallbacks", (e) => e.toString()) ??
        const <String>[];
    final monoFontFamily = control.getString("mono_font_family") ?? '';
    final monoFontFallbacks =
        control.getList("mono_font_fallbacks", (e) => e.toString()) ??
        const <String>[];

    var base = ShadThemeData(
      brightness: brightness,
      colorScheme: colorScheme,
      radius: radius,
      disableSecondaryBorder: true,
      textTheme: mfTextTheme(
        fontFamily: fontFamily,
        fontFallbacks: fontFallbacks,
        monoFontFamily: monoFontFamily,
        monoFontFallbacks: monoFontFallbacks,
      ),
      buttonSizesTheme: kMfButtonSizes,
      // Shadcn defaults cap dialogs at 512pt, which clips wider content such
      // as the settings sheets and gallery grids; raise the cap and reuse the
      // shared radius token.
      primaryDialogTheme: ShadDialogTheme(
        radius: radius,
        constraints: const BoxConstraints(maxWidth: 1000),
      ),
      alertDialogTheme: ShadDialogTheme(
        radius: radius,
        constraints: const BoxConstraints(maxWidth: 560),
      ),
    );
    // Keep the foreground color stable on hover for ghost/outline buttons
    // (including icon buttons): the variant defaults switch to accentForeground,
    // which changes the icon/text color unexpectedly.
    base = base.copyWith(
      ghostButtonTheme: base.ghostButtonTheme.copyWith(
        hoverForegroundColor: base.ghostButtonTheme.foregroundColor,
        pressedForegroundColor: base.ghostButtonTheme.foregroundColor,
      ),
      outlineButtonTheme: base.outlineButtonTheme.copyWith(
        hoverForegroundColor: base.outlineButtonTheme.foregroundColor,
        pressedForegroundColor: base.outlineButtonTheme.foregroundColor,
      ),
      // Shadcn's default variant hard-codes smaller radii on several
      // components (card 8, progress 16, tabs 4, ...). Route all of them
      // through marioflet's single radius token so cards and controls match.
      cardTheme: base.cardTheme.copyWith(radius: radius),
      progressTheme: base.progressTheme.copyWith(borderRadius: radius),
      tabsTheme: base.tabsTheme.copyWith(
        tabDecoration: base.tabsTheme.tabDecoration?.copyWith(
          border: ShadBorder.all(radius: radius, width: 0),
        ),
      ),
      resizableTheme: base.resizableTheme.copyWith(
        handleDecoration: base.resizableTheme.handleDecoration?.copyWith(
          border: ShadBorder.all(radius: radius, width: 0),
        ),
      ),
    );
    // Set the focused border after construction: the factory merges theme
    // decorations with the variant's default (radius 6, no padding), which
    // would drop the padding and make focused inputs change height.
    base = base.copyWith(
      decoration: base.decoration.copyWith(
        focusedBorder: _PaddedSuperellipseBorder(
          side: ShadBorderSide(color: colorScheme.ring, width: 2),
          radius: radius,
          padding: const EdgeInsets.all(1),
        ),
      ),
    );
    // Keep text inputs on the Forui desktop field height token (md = 36pt) so
    // their height never depends on custom pixels or the focused border width.
    // Tighter vertical padding fits the 36pt field height without overflow.
    final inputHeight =
        base.buttonSizesTheme.regular?.height ?? kMfFieldHeightMd;
    base = base.copyWith(
      inputTheme: base.inputTheme.copyWith(
        padding: const EdgeInsets.symmetric(
          horizontal: kMfSpace3,
          vertical: 7,
        ),
        alignment: Alignment.centerLeft,
        placeholderAlignment: Alignment.centerLeft,
        constraints: BoxConstraints(
          minHeight: inputHeight,
          maxHeight: inputHeight,
        ),
      ),
    );
    final data = _withSuperellipseTheme(
      base,
      ring: colorScheme.ring,
      radius: radius,
    );

    return LayoutControl(
      control: control,
      child: ShadTheme(
        data: data,
        child: control.buildWidget("content") ?? const SizedBox.shrink(),
      ),
    );
  }
}
