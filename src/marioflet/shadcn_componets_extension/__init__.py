"""Custom drawn controls that complement ``flet-shadcn-ui``."""

from __future__ import annotations

from dataclasses import field

import flet as ft
from flet_shadcn_ui import ColorScheme

from marioflet.tokens import mono_font
from marioflet.tokens import mono_font_fallbacks
from marioflet.tokens import ui_font
from marioflet.tokens import ui_font_fallbacks

__all__ = ["ShadcnTheme", "SquircleContainer"]


@ft.control("SquircleContainer")
class SquircleContainer(ft.LayoutControl):
    """A container whose corners use a continuous (superellipse) curve.

    Unlike ``ft.Container(border_radius=...)``, which paints circular arcs,
    this control uses Flutter's ``RoundedSuperellipseBorder`` so the corners
    look like a squircle (as used by forui / iOS).
    """

    content: ft.Control | None = None
    bgcolor: ft.ColorValue | None = None
    border: ft.Border | None = None
    border_radius: ft.BorderRadiusValue | None = None
    padding: ft.PaddingValue | None = None
    alignment: ft.Alignment | None = None
    on_click: ft.ControlEventHandler | None = None


@ft.control("MarioShadTheme")
class ShadcnTheme(ft.LayoutControl):
    """Marioflet's shadcn-style theme control.

    Defaults to Forui preset ``fcbbbd``: Mist base colors, Blue primary,
    Lucide icons and a single shared Large radius token (20) for widgets and
    panels. Font families come from the active ``mf.set_fonts()`` settings
    (Windows defaults to Microsoft YaHei UI, other platforms to the system
    default; monospace has its own fallback chain). Pass another
    ``flet-shadcn-ui`` color scheme name to use it with the enclosing Flet
    Material theme's primary color.
    """

    content: ft.Control
    color_scheme: ColorScheme | str = "mist"
    brightness: ft.Brightness | None = None
    radius: ft.BorderRadiusValue | None = None
    font_family: str = ""
    font_fallbacks: list[str] = field(default_factory=list)
    mono_font_family: str = ""
    mono_font_fallbacks: list[str] = field(default_factory=list)

    def init(self) -> None:
        if not self.font_family:
            self.font_family = ui_font()
        if not self.font_fallbacks:
            self.font_fallbacks = ui_font_fallbacks()
        if not self.mono_font_family:
            self.mono_font_family = mono_font()
        if not self.mono_font_fallbacks:
            self.mono_font_fallbacks = mono_font_fallbacks()
