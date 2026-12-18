"""Curated UI layer for marioflet apps.

Use it as a single namespace for building shadcn-style interfaces::

    import marioflet as mf

    mf.ShadcnTheme(
        content=mf.Column(
            [
                mf.Input(label="Name", placeholder="My service"),
                mf.Button("Save", leading=mf.LucideIcons.CHECK),
            ],
            spacing=12,
        )
    )

Shadcn components and enums come from ``flet-shadcn-ui``; the theme and
squircle container are marioflet's own drawing extensions. A small set of
Flet layout and primitive controls is re-exported as well, so app code rarely
needs to import ``flet`` directly.
"""

from __future__ import annotations

from dataclasses import field
from inspect import isawaitable

# Flet layout and primitive controls that shadcn does not provide
from flet import Alignment
from flet import Border
from flet import BorderRadius
from flet import BorderSide
from flet import BoxFit
from flet import Colors
from flet import Column
from flet import Container
from flet import Control
from flet import CrossAxisAlignment
from flet import Event
from flet import FontWeight
from flet import GridView as _FletGridView
from flet import Icon
from flet import Image
from flet import KeyboardType
from flet import ListView as _FletListView
from flet import MainAxisAlignment
from flet import Padding
from flet import Page
from flet import ProgressRing
from flet import Row
from flet import ScrollMode
from flet import Stack
from flet import Text as _FletText
from flet import TextAlign
from flet import TextOverflow
from flet import TextStyle
from flet import Theme as PageTheme
from flet import ThemeMode
from flet import control as _flet_control
from flet import run as _flet_run

# Shadcn components and enums (flet-shadcn-ui)
from flet_shadcn_ui import Accordion
from flet_shadcn_ui import AccordionItem
from flet_shadcn_ui import Alert
from flet_shadcn_ui import AlertVariant
from flet_shadcn_ui import Avatar
from flet_shadcn_ui import Badge
from flet_shadcn_ui import BadgeVariant
from flet_shadcn_ui import Breadcrumb
from flet_shadcn_ui import BreadcrumbEllipsis
from flet_shadcn_ui import BreadcrumbItem
from flet_shadcn_ui import Button
from flet_shadcn_ui import ButtonSize
from flet_shadcn_ui import ButtonVariant
from flet_shadcn_ui import Calendar
from flet_shadcn_ui import Card
from flet_shadcn_ui import Checkbox
from flet_shadcn_ui import ColorScheme
from flet_shadcn_ui import ContextMenu
from flet_shadcn_ui import DatePicker
from flet_shadcn_ui import DateRangePicker
from flet_shadcn_ui import Dialog as _FletDialog
from flet_shadcn_ui import DialogVariant
from flet_shadcn_ui import IconButton
from flet_shadcn_ui import Input
from flet_shadcn_ui import InputOTP
from flet_shadcn_ui import LucideIcons
from flet_shadcn_ui import Menubar
from flet_shadcn_ui import MenubarItem
from flet_shadcn_ui import MenuItem
from flet_shadcn_ui import Popover
from flet_shadcn_ui import Progress
from flet_shadcn_ui import Radio
from flet_shadcn_ui import RadioGroup
from flet_shadcn_ui import ResizablePanel
from flet_shadcn_ui import ResizablePanelGroup
from flet_shadcn_ui import Select
from flet_shadcn_ui import SelectOption
from flet_shadcn_ui import Separator
from flet_shadcn_ui import Sheet as _FletSheet
from flet_shadcn_ui import SheetSide
from flet_shadcn_ui import Slider
from flet_shadcn_ui import Sonner
from flet_shadcn_ui import Switch
from flet_shadcn_ui import Tab
from flet_shadcn_ui import Table
from flet_shadcn_ui import TableCell
from flet_shadcn_ui import TableColumn
from flet_shadcn_ui import TableRow
from flet_shadcn_ui import Tabs
from flet_shadcn_ui import Textarea as _FletTextarea
from flet_shadcn_ui import TimePicker
from flet_shadcn_ui import Toast
from flet_shadcn_ui import ToastVariant
from flet_shadcn_ui import Tooltip

# Marioflet's own shadcn-style drawing extensions
from marioflet.shadcn_componets_extension import ShadcnTheme
from marioflet.shadcn_componets_extension import SquircleContainer

# Design tokens (pt == logical pixels; forui preset fcbbbd)
from marioflet.tokens import BORDER_WIDTH
from marioflet.tokens import CALENDAR_SIZE
from marioflet.tokens import DARK_COLORS
from marioflet.tokens import FIELD_HEIGHT_LG
from marioflet.tokens import FIELD_HEIGHT_MD
from marioflet.tokens import FIELD_HEIGHT_SM
from marioflet.tokens import FIELD_HEIGHT_XS
from marioflet.tokens import FONT_SIZE_LG
from marioflet.tokens import FONT_SIZE_MD
from marioflet.tokens import FONT_SIZE_SM
from marioflet.tokens import FONT_SIZE_XL
from marioflet.tokens import FONT_SIZE_XL2
from marioflet.tokens import FONT_SIZE_XL3
from marioflet.tokens import FONT_SIZE_XL4
from marioflet.tokens import FONT_SIZE_XS
from marioflet.tokens import FONT_SIZE_XS2
from marioflet.tokens import FONT_SIZE_XS3
from marioflet.tokens import ICON_BUTTON_SIZE
from marioflet.tokens import ICON_SIZE_MD
from marioflet.tokens import ICON_SIZE_SM
from marioflet.tokens import ITEM_HEIGHT
from marioflet.tokens import LIGHT_COLORS
from marioflet.tokens import RADIUS
from marioflet.tokens import SCROLLBAR_CONTENT_GAP
from marioflet.tokens import SCROLLBAR_GAP
from marioflet.tokens import SCROLLBAR_GUTTER
from marioflet.tokens import SCROLLBAR_THICKNESS
from marioflet.tokens import SCROLLBAR_WIDTH
from marioflet.tokens import SPACE_1
from marioflet.tokens import SPACE_2
from marioflet.tokens import SPACE_3
from marioflet.tokens import SPACE_4
from marioflet.tokens import SPACE_5
from marioflet.tokens import SPACE_6
from marioflet.tokens import SPACE_8
from marioflet.tokens import TILE_HEIGHT
from marioflet.tokens import ColorTokens
from marioflet.tokens import mono_font
from marioflet.tokens import mono_font_fallbacks
from marioflet.tokens import set_fonts
from marioflet.tokens import ui_font
from marioflet.tokens import ui_font_fallbacks

# `mf.Theme` is marioflet's theme wrapper, which follows the Flet page's
# primary color. Use `mf.PageTheme` when configuring `page.theme` itself.
Theme = ShadcnTheme


class Text(_FletText):
    """Flet Text that uses marioflet's configured UI font and fallback chain."""

    def init(self) -> None:
        if self.font_family is None:
            family = ui_font()
            if family:
                self.font_family = family
        if self.font_family_fallback is None:
            fallbacks = ui_font_fallbacks()
            if fallbacks:
                self.font_family_fallback = fallbacks


class MonoText(_FletText):
    """Flet Text that uses marioflet's configured monospace font."""

    def init(self) -> None:
        if self.font_family is None:
            family = mono_font()
            if family:
                self.font_family = family
        if self.font_family_fallback is None:
            fallbacks = mono_font_fallbacks()
            if fallbacks:
                self.font_family_fallback = fallbacks


@_flet_control("ListView")
class ListView(_FletListView):
    """ListView whose scrollbar defaults to marioflet's always-visible style."""

    def init(self) -> None:
        if self.scroll is None:
            self.scroll = ScrollMode.ALWAYS


@_flet_control("GridView")
class GridView(_FletGridView):
    """GridView whose scrollbar defaults to marioflet's always-visible style."""

    def init(self) -> None:
        if self.scroll is None:
            self.scroll = ScrollMode.ALWAYS


@_flet_control("ShadTextarea")
class Textarea(_FletTextarea):
    """Shadcn textarea with optional monospace text (``mono=True``)."""

    mono: bool = False
    font_family: str = ""
    font_family_fallback: list[str] = field(default_factory=list)

    def init(self) -> None:
        if self.mono and not self.font_family:
            self.font_family = mono_font()
            self.font_family_fallback = mono_font_fallbacks()


# ---------------------------------------------------------------------------
# startup window geometry

_window_config: dict[str, object] = {}


def configure_window(
    *,
    width: float | None = None,
    height: float | None = None,
    min_width: float | None = None,
    min_height: float | None = None,
    center: bool = True,
) -> None:
    """Declares the startup window size/position before ``mf.run(main)``.

    Sizes are logical pixels (pt). The shared marioflet client starts hidden,
    and this configuration is applied in Flet's ``before_main`` hook, i.e.
    before the window is shown for the first time, so it opens in one step at
    the configured size and position instead of flashing a default window.
    """
    _window_config.clear()
    _window_config.update(
        width=width,
        height=height,
        min_width=min_width,
        min_height=min_height,
        center=center,
    )


def _apply_window_config(page: Page) -> None:
    window = page.window
    if "width" in _window_config and _window_config["width"] is not None:
        window.width = _window_config["width"]
    if "height" in _window_config and _window_config["height"] is not None:
        window.height = _window_config["height"]
    if (
        "min_width" in _window_config
        and _window_config["min_width"] is not None
    ):
        window.min_width = _window_config["min_width"]
    if (
        "min_height" in _window_config
        and _window_config["min_height"] is not None
    ):
        window.min_height = _window_config["min_height"]
    if bool(_window_config.get("center", True)):
        window.alignment = Alignment.CENTER
    window.visible = True


def run(main, before_main=None, *args, **kwargs):
    """Runs a marioflet app with startup window geometry applied pre-show."""

    async def _before_main(page: Page) -> None:
        _apply_window_config(page)
        if before_main is not None:
            result = before_main(page)
            if isawaitable(result):
                await result

    return _flet_run(main, before_main=_before_main, *args, **kwargs)


@_flet_control("ShadDialog")
class Dialog(_FletDialog):
    """Shadcn dialog with an optional maximum width (including padding)."""

    max_width: float | None = None


@_flet_control("ShadSheet")
class Sheet(_FletSheet):
    """Shadcn sheet with optional built-in content scrolling.

    Set ``scrollable=False`` when the sheet content manages its own scrolling
    (for example a ``Column(scroll=...)``), so the sheet does not wrap it in a
    second scroll view.
    """

    scrollable: bool | None = None


__all__ = [
    "BORDER_WIDTH",
    "CALENDAR_SIZE",
    "DARK_COLORS",
    "FIELD_HEIGHT_LG",
    "FIELD_HEIGHT_MD",
    "FIELD_HEIGHT_SM",
    "FIELD_HEIGHT_XS",
    "FONT_SIZE_LG",
    "FONT_SIZE_MD",
    "FONT_SIZE_SM",
    "FONT_SIZE_XL",
    "FONT_SIZE_XL2",
    "FONT_SIZE_XL3",
    "FONT_SIZE_XL4",
    "FONT_SIZE_XS",
    "FONT_SIZE_XS2",
    "FONT_SIZE_XS3",
    "ICON_BUTTON_SIZE",
    "ICON_SIZE_MD",
    "ICON_SIZE_SM",
    "ITEM_HEIGHT",
    "LIGHT_COLORS",
    "RADIUS",
    "SCROLLBAR_CONTENT_GAP",
    "SCROLLBAR_GAP",
    "SCROLLBAR_GUTTER",
    "SCROLLBAR_THICKNESS",
    "SCROLLBAR_WIDTH",
    "SPACE_1",
    "SPACE_2",
    "SPACE_3",
    "SPACE_4",
    "SPACE_5",
    "SPACE_6",
    "SPACE_8",
    "TILE_HEIGHT",
    "Accordion",
    "AccordionItem",
    "Alert",
    "AlertVariant",
    "Alignment",
    "Avatar",
    "Badge",
    "BadgeVariant",
    "Border",
    "BorderRadius",
    "BorderSide",
    "BoxFit",
    "Breadcrumb",
    "BreadcrumbEllipsis",
    "BreadcrumbItem",
    "Button",
    "ButtonSize",
    "ButtonVariant",
    "Calendar",
    "Card",
    "Checkbox",
    "ColorScheme",
    "ColorTokens",
    "Colors",
    "Column",
    "Container",
    "ContextMenu",
    "Control",
    "CrossAxisAlignment",
    "DatePicker",
    "DateRangePicker",
    "Dialog",
    "DialogVariant",
    "Event",
    "FontWeight",
    "GridView",
    "Icon",
    "IconButton",
    "Image",
    "Input",
    "InputOTP",
    "KeyboardType",
    "ListView",
    "LucideIcons",
    "MainAxisAlignment",
    "MenuItem",
    "Menubar",
    "MenubarItem",
    "MonoText",
    "Padding",
    "Page",
    "PageTheme",
    "Popover",
    "Progress",
    "ProgressRing",
    "Radio",
    "RadioGroup",
    "ResizablePanel",
    "ResizablePanelGroup",
    "Row",
    "ScrollMode",
    "Select",
    "SelectOption",
    "Separator",
    "ShadcnTheme",
    "Sheet",
    "SheetSide",
    "Slider",
    "Sonner",
    "SquircleContainer",
    "Stack",
    "Switch",
    "Tab",
    "Table",
    "TableCell",
    "TableColumn",
    "TableRow",
    "Tabs",
    "Text",
    "TextAlign",
    "TextOverflow",
    "TextStyle",
    "Textarea",
    "Theme",
    "ThemeMode",
    "TimePicker",
    "Toast",
    "ToastVariant",
    "Tooltip",
    "configure_window",
    "mono_font",
    "mono_font_fallbacks",
    "run",
    "set_fonts",
    "ui_font",
    "ui_font_fallbacks",
]
