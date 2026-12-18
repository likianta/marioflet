import 'package:flet/flet.dart';
import 'package:material_ui/material_ui.dart';

/// A container with continuous (superellipse) corners.
class SquircleContainerControl extends StatelessWidget {
  final Control control;

  const SquircleContainerControl({super.key, required this.control});

  @override
  Widget build(BuildContext context) {
    debugPrint("SquircleContainer build: ${control.id}");

    final bgColor = control.getColor("bgcolor", context);
    final borderRadius =
        control.getBorderRadius("border_radius") ?? BorderRadius.zero;
    final border = control.getBorder("border", Theme.of(context),
        defaultSideColor: Colors.black);
    final padding = control.getPadding("padding");
    final alignment = control.getAlignment("alignment");
    final content = control.buildWidget("content");
    final clickable = control.hasEventHandler("click") && !control.disabled;

    final BorderSide side;
    if (border == null) {
      side = BorderSide.none;
    } else if (border.isUniform) {
      side = border.top;
    } else {
      // RoundedSuperellipseBorder only supports a uniform side; match the
      // most visually prominent edge instead of dropping the border.
      side = border.top.style != BorderStyle.none
          ? border.top
          : border.bottom;
    }

    final shape = RoundedSuperellipseBorder(
      borderRadius: borderRadius,
      side: side,
    );

    Widget child = Material(
      color: bgColor ?? const Color(0x00000000),
      shape: shape,
      clipBehavior: borderRadius == BorderRadius.zero
          ? Clip.none
          : Clip.antiAlias,
      child: InkWell(
        customBorder: RoundedSuperellipseBorder(borderRadius: borderRadius),
        onTap: clickable ? () => control.triggerEvent("click") : null,
        child: Container(
          padding: padding,
          alignment: alignment,
          child: content ?? const SizedBox.shrink(),
        ),
      ),
    );

    if (clickable) {
      child = MouseRegion(
        cursor: SystemMouseCursors.click,
        child: child,
      );
    }

    return LayoutControl(control: control, child: child);
  }
}
