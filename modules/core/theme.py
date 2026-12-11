"""Brand color: one setting drives the primary scale for the site, the admin, and email.

BRAND_COLOR accepts a hex color ("#0e7490") or an OKLCH hue in degrees ("237").
From it this module builds an 11-step scale (50 to 950) with fixed lightness steps,
so contrast stays the same whatever the hue: white text on step 700 is always
readable. Chroma is reduced where needed to keep every step inside sRGB.

Pure Python with no Django imports, so app/settings.py can use it.
"""

import math
import re
from functools import lru_cache

STEPS = ("50", "100", "200", "300", "400", "500", "600", "700", "800", "900", "950")
LIGHTNESS = (0.974, 0.942, 0.886, 0.805, 0.695, 0.595, 0.505, 0.435, 0.37, 0.31, 0.22)
CHROMA = (0.013, 0.03, 0.058, 0.095, 0.125, 0.135, 0.125, 0.108, 0.088, 0.068, 0.048)
REFERENCE_CHROMA = 0.135  # chroma of step 500; a hex input scales the curve relative to it

DEFAULT_BRAND_COLOR = "237"  # blue-cyan, the boilerplate's own color

HEX = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


class BrandColorError(ValueError):
    pass


def _srgb_to_linear(channel):
    return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4


def _linear_to_srgb(channel):
    return 12.92 * channel if channel <= 0.0031308 else 1.055 * channel ** (1 / 2.4) - 0.055


def _oklch_to_linear_rgb(lightness, chroma, hue):
    a = chroma * math.cos(math.radians(hue))
    b = chroma * math.sin(math.radians(hue))
    l_ = (lightness + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (lightness - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (lightness - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (
        4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
        -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
        -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_,
    )


def _in_gamut(rgb):
    return all(-0.0001 <= channel <= 1.0001 for channel in rgb)


def _hex_to_oklch(value):
    digits = HEX.match(value).group(1)
    if len(digits) == 3:
        digits = "".join(d * 2 for d in digits)
    r, g, b = (_srgb_to_linear(int(digits[i : i + 2], 16) / 255) for i in (0, 2, 4))
    l_ = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m_ = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s_ = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    lightness = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return lightness, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


def parse_brand_color(value):
    """Return (hue, chroma_factor) for a hex color or a hue in degrees."""
    value = str(value).strip()
    if HEX.match(value):
        _, chroma, hue = _hex_to_oklch(value)
        if chroma < 0.02:
            raise BrandColorError(
                f"BRAND_COLOR {value} is gray, so it has no hue to build a scale from. "
                "Pick a color, or give a hue in degrees such as 237."
            )
        return hue, max(0.4, min(1.4, chroma / REFERENCE_CHROMA))
    try:
        hue = float(value)
    except ValueError:
        raise BrandColorError(
            f"BRAND_COLOR must be a hex color like #0e7490 or a hue like 237, not {value!r}."
        ) from None
    return hue % 360, 1.0


def brand_scale(value=DEFAULT_BRAND_COLOR):
    """Map each step to its color as (lightness, chroma, hue)."""
    hue, factor = parse_brand_color(value)
    scale = {}
    for step, lightness, base_chroma in zip(STEPS, LIGHTNESS, CHROMA):
        chroma = base_chroma * factor
        while chroma > 0 and not _in_gamut(_oklch_to_linear_rgb(lightness, chroma, hue)):
            chroma -= 0.002
        scale[step] = (lightness, max(chroma, 0.0), hue)
    return scale


def to_css(color):
    lightness, chroma, hue = color
    return f"oklch({lightness * 100:.1f}% {chroma:.3f} {hue:.1f})"


def to_hex(color):
    rgb = _oklch_to_linear_rgb(*color)
    return "#" + "".join(
        f"{round(max(0.0, min(1.0, _linear_to_srgb(max(0.0, c)))) * 255):02x}" for c in rgb
    )


@lru_cache
def css_scale(value=DEFAULT_BRAND_COLOR):
    """{"50": "oklch(...)", ...}: the format UNFOLD["COLORS"]["primary"] expects."""
    return {step: to_css(color) for step, color in brand_scale(value).items()}


@lru_cache
def hex_scale(value=DEFAULT_BRAND_COLOR):
    """{"50": "#f0f9ff", ...}: for email, which supports neither oklch() nor variables."""
    return {step: to_hex(color) for step, color in brand_scale(value).items()}
