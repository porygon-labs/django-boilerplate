"""Theme: one Tailwind/shadcn-style stylesheet drives the site, the admin, and email.

The theme is a CSS file with the variables shadcn/ui and Tailwind themes use
(--background, --foreground, --primary, --radius, ...) in a ``:root`` block and a
``.dark`` block. Paste one from any Tailwind theme generator, or edit the default
in ``modules/core/themes/default.css``. Colors may be oklch(), hsl(), bare Tailwind v3
triplets ("220 14% 96%"), rgb(), or hex.

BRAND_COLOR optionally swaps the primary color on top of the theme. It accepts a
Tailwind palette name ("emerald"), a hex color ("#e11d48"), or an OKLCH hue ("237").

From the theme this module derives:
- the stylesheet served on every page, with dark mode following the system setting
  and a ``.dark`` / ``.light`` class on <html> forcing either;
- the 50 to 950 scales Unfold needs for its primary and neutral colors;
- hex values for email, which supports neither oklch() nor CSS variables.

Pure Python with no Django imports, so app/settings.py can use it.
"""

import math
import re
from functools import lru_cache
from pathlib import Path

from modules.core.tailwind_palette import TAILWIND_PALETTE

DEFAULT_THEME_FILE = Path(__file__).resolve().parent / "themes" / "default.css"

STEPS = ("50", "100", "200", "300", "400", "500", "600", "700", "800", "900", "950")
# Generated scales use fixed lightness per step, so contrast is the same for any hue.
LIGHTNESS = (0.974, 0.942, 0.886, 0.805, 0.695, 0.595, 0.505, 0.435, 0.37, 0.31, 0.22)
CHROMA = (0.013, 0.03, 0.058, 0.095, 0.125, 0.135, 0.125, 0.108, 0.088, 0.068, 0.048)
NEUTRAL_LIGHTNESS = (0.984, 0.964, 0.926, 0.868, 0.708, 0.556, 0.452, 0.376, 0.282, 0.214, 0.146)
NEUTRAL_CHROMA = (0.15, 0.25, 0.35, 0.5, 0.75, 0.9, 1.0, 1.0, 0.9, 0.85, 0.7)  # x base chroma

# Keys that do not hold colors pass through untouched.
NON_COLOR_PREFIXES = ("radius", "font-", "shadow", "spacing", "tracking", "letter-spacing")

# Where BRAND_COLOR lands: theme key -> (light step, dark step) of the brand scale.
BRAND_KEYS = {
    "primary": ("700", "400"),
    "primary-foreground": ("white", "950"),
    "ring": ("600", "300"),
    "accent": ("50", "950"),
    "accent-foreground": ("900", "100"),
    "sidebar": ("900", None),
    "sidebar-foreground": ("50", None),
    "sidebar-primary": ("700", "400"),
    "sidebar-primary-foreground": ("white", "950"),
    "sidebar-ring": ("600", "300"),
}

# A pasted theme without sidebar variables gets them from its own colors, not the default's.
SIDEBAR_FALLBACK = {
    "sidebar": "primary",
    "sidebar-foreground": "primary-foreground",
    "sidebar-primary": "primary",
    "sidebar-primary-foreground": "primary-foreground",
    "sidebar-accent": "accent",
    "sidebar-accent-foreground": "accent-foreground",
    "sidebar-border": "border",
    "sidebar-ring": "ring",
}

HEX = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
NUMBER = r"(-?\d*\.?\d+)"
BARE_HSL = re.compile(rf"^{NUMBER}(?:deg)?\s+{NUMBER}%\s+{NUMBER}%$")
BLOCK = re.compile(r"(:root|\.dark)\s*\{([^{}]*)\}")
DECLARATION = re.compile(r"--([\w-]+)\s*:\s*([^;]+);")


class ThemeError(ValueError):
    pass


# ---------- color math ----------

def _srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _linear_to_srgb(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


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


def _srgb_to_oklch(r, g, b):
    r, g, b = (_srgb_to_linear(max(0.0, min(1.0, c))) for c in (r, g, b))
    l_ = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m_ = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s_ = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    lightness = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b2 = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return lightness, math.hypot(a, b2), math.degrees(math.atan2(b2, a)) % 360


def _hsl_to_srgb(h, s, lightness):
    s, lightness = s / 100, lightness / 100
    a = s * min(lightness, 1 - lightness)

    def channel(n):
        k = (n + h / 30) % 12
        return lightness - a * max(-1, min(k - 3, 9 - k, 1))

    return channel(0), channel(8), channel(4)


def in_gamut(color):
    return all(-0.0001 <= c <= 1.0001 for c in _oklch_to_linear_rgb(*color))


def parse_color(value):
    """Return (lightness 0-1, chroma, hue) for a CSS color string, or None."""
    value = value.strip().lower()
    if value == "white":
        return (1.0, 0.0, 0.0)
    if value == "black":
        return (0.0, 0.0, 0.0)
    if HEX.match(value):
        digits = value[1:]
        if len(digits) == 3:
            digits = "".join(d * 2 for d in digits)
        return _srgb_to_oklch(*(int(digits[i : i + 2], 16) / 255 for i in (0, 2, 4)))
    match = BARE_HSL.match(value)
    if match:
        return _srgb_to_oklch(*_hsl_to_srgb(*map(float, match.groups())))
    function = re.match(r"^(oklch|hsla?|rgba?)\((.*)\)$", value)
    if not function:
        return None
    name, body = function.groups()
    parts = re.split(r"[\s,/]+", body.strip())[:3]
    try:
        if name == "oklch":
            lightness = float(parts[0].rstrip("%")) / (100 if parts[0].endswith("%") else 1)
            hue = 0.0 if parts[2] == "none" else float(parts[2].removesuffix("deg"))
            return (lightness, float(parts[1]), hue % 360)
        if name.startswith("hsl"):
            h, s, lightness = (float(p.rstrip("%").removesuffix("deg")) for p in parts)
            return _srgb_to_oklch(*_hsl_to_srgb(h, s, lightness))
        return _srgb_to_oklch(
            *(float(p.rstrip("%")) / (100 if p.endswith("%") else 255) for p in parts)
        )
    except (ValueError, IndexError):
        return None


def to_css(color):
    lightness, chroma, hue = color
    chroma = math.floor(chroma * 1000) / 1000  # round down so the written value stays in gamut
    return f"oklch({lightness * 100:.1f}% {chroma:.3f} {hue:.1f})"


def to_hex(color):
    rgb = _oklch_to_linear_rgb(*color)
    return "#" + "".join(
        f"{round(max(0.0, min(1.0, _linear_to_srgb(max(0.0, c)))) * 255):02x}" for c in rgb
    )


# ---------- scales ----------

def _fit(lightness, chroma, hue):
    """Lower chroma until the color fits in sRGB."""
    while chroma > 0 and not in_gamut((lightness, chroma, hue)):
        chroma -= 0.002
    return (lightness, max(chroma, 0.0), hue)


def generated_scale(hue, factor=1.0):
    return {s: to_css(_fit(lt, c * factor, hue)) for s, lt, c in zip(STEPS, LIGHTNESS, CHROMA)}


def neutral_scale(hue, chroma):
    chroma = min(chroma, 0.03)
    return {
        s: to_css(_fit(lt, chroma * k, hue))
        for s, lt, k in zip(STEPS, NEUTRAL_LIGHTNESS, NEUTRAL_CHROMA)
    }


def scale_from_color(color):
    """A 50-950 scale around a color: neutral for grays, generated otherwise."""
    lightness, chroma, hue = color
    if chroma < 0.02:
        return neutral_scale(hue, chroma)
    # Compare against the step with the closest lightness, so the color's own step keeps its chroma.
    nearest = min(range(len(STEPS)), key=lambda i: abs(LIGHTNESS[i] - lightness))
    return generated_scale(hue, max(0.4, min(1.4, chroma / CHROMA[nearest])))


def brand_scale(value):
    """Scale for BRAND_COLOR: a Tailwind palette name, a hex color, or a hue in degrees."""
    value = str(value).strip()
    if value.lower() in TAILWIND_PALETTE:
        return dict(TAILWIND_PALETTE[value.lower()])
    if HEX.match(value):
        return scale_from_color(parse_color(value))
    try:
        return generated_scale(float(value) % 360)
    except ValueError:
        names = ", ".join(sorted(TAILWIND_PALETTE))
        raise ThemeError(
            f"BRAND_COLOR must be a Tailwind color name ({names}), a hex color like "
            f'"#0e7490", or a hue like 237, not {value!r}.'
        ) from None


# ---------- theme files ----------

def parse_theme_css(text):
    """Read the :root and .dark variables from a Tailwind/shadcn theme stylesheet."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    light, dark = {}, {}
    for selector, body in BLOCK.findall(text):
        target = light if selector == ":root" else dark
        target.update((key, value.strip()) for key, value in DECLARATION.findall(body))
    return light, dark


def _normalize(key, value):
    """Wrap Tailwind v3 bare HSL triplets ("220 14% 96%") so browsers can read them."""
    if not key.startswith(NON_COLOR_PREFIXES) and BARE_HSL.match(value):
        return f"hsl({value})"
    return value


def _apply_brand(light, dark, value):
    scale = brand_scale(value)

    def pick(step):
        return "#ffffff" if step == "white" else scale[step]

    for key, (light_step, dark_step) in BRAND_KEYS.items():
        if light_step:
            light[key] = pick(light_step)
        if dark_step:
            dark[key] = pick(dark_step)
    return scale


class Theme:
    def __init__(self, light, dark, primary_scale=None):
        for key, value in [*light.items(), *dark.items()]:
            if any(char in value for char in "<>{}"):
                raise ThemeError(f"--{key} contains characters a CSS value cannot hold: {value!r}")
        self.light = {k: _normalize(k, v) for k, v in light.items()}
        self.dark = {k: _normalize(k, v) for k, v in dark.items()}
        self.primary_scale = primary_scale

    def color(self, key, mode="light"):
        values = self.light if mode == "light" else {**self.light, **self.dark}
        return parse_color(values[key]) if key in values else None

    def stylesheet(self):
        """CSS for every page: dark values apply under the system setting or a .dark class."""
        light = "".join(f"--{k}:{v};" for k, v in self.light.items())
        dark = "".join(f"--{k}:{v};" for k, v in self.dark.items())
        return (
            f":root{{{light}}}"
            f"@media (prefers-color-scheme: dark){{:root:not(.light){{{dark}}}}}"
            f":root.dark{{color-scheme:dark;{dark}}}"
            ":root.light{color-scheme:light}"
        )

    def unfold_colors(self):
        """Primary and neutral 50-950 scales for UNFOLD["COLORS"]."""
        neutral = self.color("muted-foreground") or self.color("foreground")
        return {
            "primary": dict(self.primary_scale or scale_from_color(self.color("primary"))),
            "base": neutral_scale(neutral[2], neutral[1]),
        }

    def unfold_radius(self):
        """Unfold's control radius, the same as --radius-md (--radius minus 2px)."""
        return f"calc({self.light.get('radius', '0.5rem')} - 2px)"

    def email_colors(self):
        """Light-mode hex values for email templates."""
        names = ("background", "card", "foreground", "muted-foreground", "border",
                 "primary", "primary-foreground")
        return {name: to_hex(self.color(name)) for name in names if self.color(name)}


@lru_cache
def load_theme(theme_file="", brand_color=""):
    """The default theme, overlaid with theme_file when it exists, then BRAND_COLOR."""
    light, dark = parse_theme_css(DEFAULT_THEME_FILE.read_text(encoding="utf-8"))
    if theme_file and Path(theme_file).is_file():
        custom_light, custom_dark = parse_theme_css(Path(theme_file).read_text(encoding="utf-8"))
        if not custom_light:
            raise ThemeError(f"{theme_file} has no :root {{ ... }} block with theme variables.")
        for defaults, custom in ((light, custom_light), (dark, custom_dark)):
            defaults.update(custom)
            for key, source in SIDEBAR_FALLBACK.items():
                if key not in custom and source in custom:
                    defaults[key] = custom[source]
    scale = _apply_brand(light, dark, brand_color) if str(brand_color).strip() else None
    theme = Theme(light, dark, scale)
    for mode in ("light", "dark"):
        for key in ("background", "foreground", "card", "muted-foreground", "border",
                    "primary", "primary-foreground"):
            if theme.color(key, mode) is None:
                values = theme.light if mode == "light" else {**theme.light, **theme.dark}
                raise ThemeError(
                    f"--{key} in the {mode} theme is not a color I can read: {values.get(key)!r}. "
                    "Use oklch(), hsl(), rgb(), hex, or a Tailwind v3 triplet like 220 14% 96%."
                )
    return theme
