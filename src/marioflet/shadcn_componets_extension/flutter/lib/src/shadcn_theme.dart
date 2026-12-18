import 'package:flet/flet.dart';
import 'package:flutter/widgets.dart';
import 'package:material_ui/material_ui.dart' show Theme;
import 'package:shadcn_ui/shadcn_ui.dart';

/// Applies a shadcn theme whose key colors are taken from the enclosing
/// Material theme, so shadcn controls stay in sync with the Flet page theme.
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
    final baseScheme = ShadColorScheme.fromName(
      control.getString("color_scheme", "zinc")!,
      brightness: brightness,
    );
    final primary = materialScheme.primary;
    final colorScheme = baseScheme.copyWith(
      primary: primary,
      primaryForeground: materialScheme.onPrimary,
      ring: primary,
      border: materialScheme.outlineVariant,
      input: materialScheme.outlineVariant,
    );
    final radius = control.getBorderRadius("radius") ??
        const BorderRadius.all(Radius.circular(10));

    return LayoutControl(
      control: control,
      child: ShadTheme(
        data: ShadThemeData(
          brightness: brightness,
          colorScheme: colorScheme,
          radius: radius,
        ),
        child: control.buildWidget("content") ?? const SizedBox.shrink(),
      ),
    );
  }
}
