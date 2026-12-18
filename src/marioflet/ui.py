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

# Flet layout and primitive controls that shadcn does not provide
from flet import Alignment
from flet import Border
from flet import BorderRadius
from flet import BorderSide
from flet import Colors
from flet import Column
from flet import Container
from flet import Control
from flet import CrossAxisAlignment
from flet import Event
from flet import FontWeight
from flet import GridView
from flet import Icon
from flet import KeyboardType
from flet import ListView
from flet import MainAxisAlignment
from flet import Padding
from flet import Page
from flet import Row
from flet import ScrollMode
from flet import Stack
from flet import Text
from flet import TextOverflow
from flet import TextStyle
from flet import Theme as PageTheme
from flet import ThemeMode
from flet import run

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
from flet_shadcn_ui import Dialog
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
from flet_shadcn_ui import Sheet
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
from flet_shadcn_ui import Textarea
from flet_shadcn_ui import TimePicker
from flet_shadcn_ui import Toast
from flet_shadcn_ui import ToastVariant
from flet_shadcn_ui import Tooltip

# Marioflet's own shadcn-style drawing extensions
from marioflet.shadcn_componets_extension import ShadcnTheme
from marioflet.shadcn_componets_extension import SquircleContainer

# `mf.Theme` is marioflet's theme wrapper, which follows the Flet page's
# primary color. Use `mf.PageTheme` when configuring `page.theme` itself.
Theme = ShadcnTheme

__all__ = [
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
    "Input",
    "InputOTP",
    "KeyboardType",
    "ListView",
    "LucideIcons",
    "MainAxisAlignment",
    "MenuItem",
    "Menubar",
    "MenubarItem",
    "Padding",
    "Page",
    "PageTheme",
    "Popover",
    "Progress",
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
    "TextOverflow",
    "TextStyle",
    "Textarea",
    "Theme",
    "ThemeMode",
    "TimePicker",
    "Toast",
    "ToastVariant",
    "Tooltip",
    "run",
]
