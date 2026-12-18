"""Custom drawn controls that complement ``flet-shadcn-ui``."""

from __future__ import annotations

from typing import Optional

import flet as ft

__all__ = ["SquircleContainer"]


@ft.control("SquircleContainer")
class SquircleContainer(ft.LayoutControl):
    """A container whose corners use a continuous (superellipse) curve.

    Unlike ``ft.Container(border_radius=...)``, which paints circular arcs,
    this control uses Flutter's ``RoundedSuperellipseBorder`` so the corners
    look like a squircle (as used by forui / iOS).
    """

    content: Optional[ft.Control] = None
    bgcolor: Optional[ft.ColorValue] = None
    border: Optional[ft.Border] = None
    border_radius: Optional[ft.BorderRadiusValue] = None
    padding: Optional[ft.PaddingValue] = None
    alignment: Optional[ft.Alignment] = None
    on_click: Optional[ft.ControlEventHandler] = None
