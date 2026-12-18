"""Custom drawn controls that complement ``flet-shadcn-ui``."""

from __future__ import annotations

from typing import Optional

import flet as ft
from flet_shadcn_ui import ColorScheme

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
    """A ``shad.Theme`` replacement that follows the Flet page color scheme.

    The shadcn color scheme preset still supplies surfaces and muted colors,
    while ``primary``/``ring``/``input``/``border`` come from the Material
    theme: primary and ring use ``colorScheme.primary`` and outlines use
    ``colorScheme.outlineVariant`` (the same color as Flet containers).
    """

    content: ft.Control
    color_scheme: ColorScheme | str = "zinc"
    brightness: ft.Brightness | None = None
    radius: ft.BorderRadiusValue | None = None
