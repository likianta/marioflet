"""Design tokens for marioflet's shadcn-style UI.

The values follow Forui preset ``fcbbbd`` (see ``upstream/forui``):

- base color: Mist
- primary color: Blue
- display/body font: Inter
- icon library: Lucide
- corner radius: Large

All lengths are expressed in pt. Flet and Flutter use device-independent
logical pixels, which correspond 1:1 to the pt values used by Forui's generated
theme, so ``pt()`` does not apply a CSS-style 4/3 scaling. Always build lengths
from these tokens instead of writing bare pixel numbers.
"""

from __future__ import annotations

from dataclasses import dataclass

# ---------------------------------------------------------------------------
# units


def pt(value: float) -> float:
    """Marks a design-token length in pt (1 pt = 1 Flet logical unit)."""
    return float(value)


# ---------------------------------------------------------------------------
# radius / borders

# One shared radius token for both widgets and panels (cards, dialogs, ...).
# Forui's "Large" preset has md = 14pt; we use it for everything instead of
# keeping separate widget-radius and panel-radius tokens.
RADIUS = pt(14)
BORDER_WIDTH = pt(1)

# ---------------------------------------------------------------------------
# spacing (4pt grid)

SPACE_1 = pt(4)
SPACE_2 = pt(8)
SPACE_3 = pt(12)
SPACE_4 = pt(16)
SPACE_5 = pt(20)
SPACE_6 = pt(24)
SPACE_8 = pt(32)

# ---------------------------------------------------------------------------
# sizes (Forui FSizes, desktop)

FIELD_HEIGHT_XS = pt(24)
FIELD_HEIGHT_SM = pt(32)
FIELD_HEIGHT_MD = pt(36)
FIELD_HEIGHT_LG = pt(40)
ICON_BUTTON_SIZE = FIELD_HEIGHT_MD
ITEM_HEIGHT = pt(30)
TILE_HEIGHT = pt(48)
CALENDAR_SIZE = pt(32)

ICON_SIZE_SM = pt(16)
ICON_SIZE_MD = pt(20)

# ---------------------------------------------------------------------------
# typography (Forui FTypeface, desktop)

FONT_FAMILY = "Inter"
FONT_FAMILY_FALLBACK = ("Segoe UI",)

FONT_SIZE_XS3 = pt(8)
FONT_SIZE_XS2 = pt(10)
FONT_SIZE_XS = pt(12)
FONT_SIZE_SM = pt(14)
FONT_SIZE_MD = pt(16)
FONT_SIZE_LG = pt(18)
FONT_SIZE_XL = pt(20)
FONT_SIZE_XL2 = pt(22)
FONT_SIZE_XL3 = pt(30)
FONT_SIZE_XL4 = pt(36)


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
    primary="#1447E6",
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
    ring="#1447E6",
    selection="#B4D7FF",
)

DARK_COLORS = ColorTokens(
    background="#090B0C",
    foreground="#F9FBFB",
    card="#161B1D",
    card_foreground="#F9FBFB",
    popover="#161B1D",
    popover_foreground="#F9FBFB",
    primary="#193CB8",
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
    ring="#193CB8",
    selection="#355172",
)
