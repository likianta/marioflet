"""Design tokens for marioflet's shadcn-style UI.

The values follow Forui preset ``fcbbbd`` (see ``upstream/forui``):

- base color: Mist
- primary color: Blue (light ``#0969da``, dark ``#193cb8``)
- display/body font: platform UI font (Windows: Microsoft YaHei UI;
  other platforms: system default)
- icon library: Lucide
- corner radius: 14 (the Large preset's button radius)

Lengths are expressed in pt, which is the same thing as Flutter/Flet logical
pixels (dp). They are stored as plain numbers; no unit conversion is applied.
"""

from __future__ import annotations

import sys
from collections.abc import Sequence
from dataclasses import dataclass

# ---------------------------------------------------------------------------
# radius / borders

# One shared radius token for both widgets and panels (cards, sheets, ...).
# Forui buttons use `borderRadius.md`; on the Large preset that is 14.
RADIUS = 14
BORDER_WIDTH = 1

# ---------------------------------------------------------------------------
# spacing (4pt grid)

SPACE_1 = 4
SPACE_2 = 8
SPACE_3 = 12
SPACE_4 = 16
SPACE_5 = 20
SPACE_6 = 24
SPACE_8 = 32

# ---------------------------------------------------------------------------
# sizes (Forui FSizes, desktop)

FIELD_HEIGHT_XS = 24
FIELD_HEIGHT_SM = 32
FIELD_HEIGHT_MD = 36
FIELD_HEIGHT_LG = 40
ICON_BUTTON_SIZE = FIELD_HEIGHT_MD
ITEM_HEIGHT = 30
TILE_HEIGHT = 48
CALENDAR_SIZE = 32

ICON_SIZE_SM = 16
ICON_SIZE_MD = 20

# ---------------------------------------------------------------------------
# scrollbar (thumb thickness and gap between thumb and track)

SCROLLBAR_THICKNESS = 8
SCROLLBAR_GAP = 1
SCROLLBAR_WIDTH = SCROLLBAR_THICKNESS + SCROLLBAR_GAP * 2
# Gap between scrollable content and the scrollbar (Forui size_xs2).
SCROLLBAR_CONTENT_GAP = 10
SCROLLBAR_GUTTER = SCROLLBAR_WIDTH + SCROLLBAR_CONTENT_GAP

# ---------------------------------------------------------------------------
# typography (Forui FTypeface, desktop)

FONT_SIZE_XS3 = 8
FONT_SIZE_XS2 = 10
FONT_SIZE_XS = 12
FONT_SIZE_SM = 14
FONT_SIZE_MD = 16
FONT_SIZE_LG = 18
FONT_SIZE_XL = 20
FONT_SIZE_XL2 = 22
FONT_SIZE_XL3 = 30
FONT_SIZE_XL4 = 36

# ---------------------------------------------------------------------------
# fonts

_IS_WINDOWS = sys.platform.startswith("win")
_IS_MACOS = sys.platform == "darwin"

_ui_font_override: str | None = None
_ui_fallbacks_override: tuple[str, ...] | None = None
_mono_font_override: str | None = None
_mono_fallbacks_override: tuple[str, ...] | None = None


def _platform_ui_font() -> str:
    # Windows gets Microsoft YaHei UI; other platforms keep the system default
    # (empty family).
    return "Microsoft YaHei UI" if _IS_WINDOWS else ""


def _platform_ui_fallbacks() -> tuple[str, ...]:
    if _IS_WINDOWS:
        return ("Microsoft YaHei UI", "Segoe UI")
    return ()


def _platform_mono_font() -> str:
    if _IS_WINDOWS:
        return "Consolas"
    if _IS_MACOS:
        return "Menlo"
    return "DejaVu Sans Mono"


def _platform_mono_fallbacks() -> tuple[str, ...]:
    if _IS_WINDOWS:
        return ("Consolas", "Cascadia Mono")
    if _IS_MACOS:
        return ("Menlo", "Monaco", "Courier New")
    return ("DejaVu Sans Mono", "Liberation Mono", "Courier New")


def _unique_families(
    families: Sequence[str], *, exclude: str
) -> list[str]:
    out: list[str] = []
    for family in families:
        family = family.strip()
        if not family or family == exclude or family in out:
            continue
        out.append(family)
    return out


def set_fonts(
    *,
    ui: str | None = None,
    mono: str | None = None,
    ui_fallbacks: Sequence[str] | None = None,
    mono_fallbacks: Sequence[str] | None = None,
) -> None:
    """Configures the font families used by marioflet components.

    ``ui`` is the default UI font; ``mono`` is the monospace font. Pass ``None``
    to keep an existing override. Fallback chains always end with the platform
    UI font chain, so a missing font on another computer degrades gracefully.
    """
    global _ui_font_override, _ui_fallbacks_override
    global _mono_font_override, _mono_fallbacks_override
    if ui is not None:
        _ui_font_override = ui.strip()
    if mono is not None:
        _mono_font_override = mono.strip()
    if ui_fallbacks is not None:
        _ui_fallbacks_override = tuple(ui_fallbacks)
    if mono_fallbacks is not None:
        _mono_fallbacks_override = tuple(mono_fallbacks)


def ui_font() -> str:
    """Returns the UI font family (empty means Flutter's system default)."""
    if _ui_font_override is not None:
        return _ui_font_override
    return _platform_ui_font()


def ui_font_fallbacks() -> list[str]:
    """Returns the fallback families for the UI font."""
    base: list[str] = []
    if _ui_fallbacks_override is not None:
        base.extend(_ui_fallbacks_override)
    base.extend(_platform_ui_fallbacks())
    return _unique_families(base, exclude=ui_font())


def mono_font() -> str:
    """Returns the monospace font family."""
    if _mono_font_override is not None:
        return _mono_font_override
    return _platform_mono_font()


def mono_font_fallbacks() -> list[str]:
    """Returns the fallback families for monospace text.

    The chain is ordered deliberately:

    1. explicit ``mono_fallbacks``;
    2. platform monospace fonts guaranteed to exist (e.g. Consolas / Menlo);
    3. the UI font and its fallbacks, so CJK glyphs render with the UI face;
    4. the generic ``monospace`` last (never before the UI font).
    """
    base: list[str] = []
    if _mono_fallbacks_override is not None:
        base.extend(_mono_fallbacks_override)
    base.extend(_platform_mono_fallbacks())
    base.append(ui_font())
    base.extend(ui_font_fallbacks())
    base.append("monospace")
    return _unique_families(base, exclude=mono_font())


# ---------------------------------------------------------------------------
# colors


@dataclass(frozen=True)
class ColorTokens:
    background: str
    foreground: str
    card: str
    card_foreground: str
    popover: str
    popover_foreground: str
    primary: str
    primary_foreground: str
    secondary: str
    secondary_foreground: str
    muted: str
    muted_foreground: str
    accent: str
    accent_foreground: str
    success: str
    success_foreground: str
    destructive: str
    destructive_foreground: str
    border: str
    input: str
    ring: str
    selection: str


LIGHT_COLORS = ColorTokens(
    background="#FFFFFF",
    foreground="#090B0C",
    card="#FFFFFF",
    card_foreground="#090B0C",
    popover="#FFFFFF",
    popover_foreground="#090B0C",
    primary="#0969da",
    primary_foreground="#EFF6FF",
    secondary="#F1F3F3",
    secondary_foreground="#161B1D",
    muted="#F1F3F3",
    muted_foreground="#67787C",
    accent="#F1F3F3",
    accent_foreground="#161B1D",
    success="#008236",
    success_foreground="#F0FDF4",
    destructive="#E7000B",
    destructive_foreground="#FAFAFA",
    border="#E3E7E8",
    input="#E3E7E8",
    ring="#0969da",
    selection="#B4D7FF",
)

DARK_COLORS = ColorTokens(
    background="#090B0C",
    foreground="#F9FBFB",
    card="#161B1D",
    card_foreground="#F9FBFB",
    popover="#161B1D",
    popover_foreground="#F9FBFB",
    primary="#193cb8",
    primary_foreground="#EFF6FF",
    secondary="#22292B",
    secondary_foreground="#F9FBFB",
    muted="#22292B",
    muted_foreground="#9CA8AB",
    accent="#22292B",
    accent_foreground="#F9FBFB",
    success="#016630",
    success_foreground="#F0FDF4",
    destructive="#FF6467",
    destructive_foreground="#FAFAFA",
    border="#1AFFFFFF",
    input="#1AFFFFFF",
    ring="#193cb8",
    selection="#355172",
)
