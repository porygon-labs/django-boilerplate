import os
import subprocess
import sys
from pathlib import Path

from django.template import Context, Template
from django.test import SimpleTestCase, override_settings

from modules.core.tailwind_palette import TAILWIND_PALETTE
from modules.core.theme import (
    STEPS,
    ThemeError,
    brand_scale,
    in_gamut,
    load_theme,
    parse_color,
    parse_theme_css,
    to_hex,
)

FIXTURES = Path(__file__).resolve().parent / "fixtures"
V4 = str(FIXTURES / "tailwind_v4_theme.css")
V3 = str(FIXTURES / "tailwind_v3_theme.css")


def contrast(hex_a, hex_b):
    def luminance(hex_color):
        channels = [int(hex_color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    high, low = sorted((luminance(hex_a), luminance(hex_b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


class ColorParsingTests(SimpleTestCase):
    def test_every_tailwind_theme_color_format_is_read(self):
        blue = (0.623, 0.214, 259.8)
        for value in [
            "oklch(0.623 0.214 259.815)",
            "oklch(62.3% 0.214 259.815)",
            "#3b82f6",
            "rgb(59, 130, 246)",
            "rgb(59 130 246)",
            "hsl(217.2 91.2% 59.8%)",
            "217.2 91.2% 59.8%",
        ]:
            color = parse_color(value)
            self.assertIsNotNone(color, value)
            self.assertAlmostEqual(color[0], blue[0], delta=0.01, msg=value)
            self.assertAlmostEqual(color[2], blue[2], delta=1.5, msg=value)

    def test_unknown_values_return_none(self):
        self.assertIsNone(parse_color("var(--primary)"))
        self.assertIsNone(parse_color("banana"))


class ThemeFileTests(SimpleTestCase):
    def test_reads_root_and_dark_blocks_and_ignores_theme_inline(self):
        light, dark = parse_theme_css(Path(V4).read_text())

        self.assertEqual(light["radius"], "0.5rem")
        self.assertEqual(dark["primary"], "oklch(0.6731 0.1624 144.2083)")
        self.assertNotIn("color-background", light)

    def test_default_theme_loads(self):
        theme = load_theme()

        self.assertIn("--primary:", theme.stylesheet())
        self.assertIn("@media (prefers-color-scheme: dark)", theme.stylesheet())

    def test_pasted_v4_theme_overrides_and_keeps_missing_defaults(self):
        theme = load_theme(V4)

        self.assertEqual(theme.light["primary"], "oklch(0.5234 0.1347 144.1672)")
        self.assertEqual(theme.light["font-sans"], "Montserrat, sans-serif")
        self.assertIn("success", theme.light)  # not in the paste, kept from the default
        self.assertEqual(theme.light["sidebar"], theme.light["primary"])  # derived from the paste

    def test_v3_bare_hsl_triplets_become_valid_css(self):
        theme = load_theme(V3)

        self.assertEqual(theme.light["primary"], "hsl(346.8 77.2% 49.8%)")
        self.assertEqual(theme.email_colors()["background"], "#ffffff")

    def test_admin_and_email_follow_the_theme(self):
        theme = load_theme(V4)
        primary_hue = parse_color(theme.light["primary"])[2]

        unfold = theme.unfold_colors()
        self.assertEqual(tuple(unfold["primary"]), STEPS)
        self.assertAlmostEqual(parse_color(unfold["primary"]["600"])[2], primary_hue, delta=1)
        self.assertEqual(theme.email_colors()["primary"], to_hex(parse_color(theme.light["primary"])))
        self.assertEqual(theme.unfold_radius(), "calc(0.5rem - 2px)")

    def test_unreadable_colors_and_injection_are_rejected(self):
        bad = FIXTURES / "bad_theme.css"
        for body in ["--primary: var(--blue);", "--primary: red</style><script>;"]:
            bad.write_text(f":root {{ {body} }}")
            self.addCleanup(bad.unlink, missing_ok=True)
            load_theme.cache_clear()
            with self.assertRaises(ThemeError):
                load_theme(str(bad))


class BrandColorTests(SimpleTestCase):
    SAMPLES = ["237", "0", "90", "#e11d48", "#16a34a", "#ca8a04", "emerald", "rose", "amber"]

    def test_tailwind_names_use_the_exact_palette(self):
        self.assertEqual(brand_scale("emerald"), TAILWIND_PALETTE["emerald"])
        self.assertEqual(brand_scale("Sky")["500"], TAILWIND_PALETTE["sky"]["500"])

    def test_generated_scales_stay_inside_srgb(self):
        for sample in ["237", "0", "90", "#e11d48", "#ca8a04"]:
            for value in brand_scale(sample).values():
                self.assertTrue(in_gamut(parse_color(value)), (sample, value))

    def test_primary_button_text_stays_readable_for_any_brand(self):
        for sample in self.SAMPLES:
            colors = load_theme("", sample).email_colors()
            self.assertGreaterEqual(
                contrast(colors["primary"], colors["primary-foreground"]), 4.5, sample
            )

    def test_brand_color_overrides_a_theme_file(self):
        theme = load_theme(V4, "rose")

        self.assertEqual(theme.light["primary"], TAILWIND_PALETTE["rose"]["700"])
        self.assertEqual(theme.unfold_colors()["primary"], TAILWIND_PALETTE["rose"])

    def test_invalid_brand_color_names_the_choices(self):
        with self.assertRaisesRegex(ThemeError, "Tailwind color name"):
            brand_scale("blurple")


class ThemeTemplateTagTests(SimpleTestCase):
    @override_settings(THEME=load_theme("", "emerald"), THEME_FONT_URL="https://fonts.example/css")
    def test_theme_style_writes_variables_and_font(self):
        html = Template("{% load ds %}{% theme_style %}").render(Context())

        self.assertIn('<link rel="stylesheet" href="https://fonts.example/css">', html)
        self.assertIn(f"--primary:{TAILWIND_PALETTE['emerald']['700']};", html)

    @override_settings(THEME=load_theme("", "emerald"))
    def test_theme_color_for_email(self):
        html = Template('{% load ds %}{% theme_color "primary" %}').render(Context())

        self.assertRegex(html, r"^#[0-9a-f]{6}$")


class ThemeSettingTests(SimpleTestCase):
    def load(self, **environment):
        return subprocess.run(
            [sys.executable, "-c", "from django.conf import settings; "
             "print(settings.UNFOLD['COLORS']['primary']['500'])"],
            capture_output=True, env={**os.environ, **environment}, text=True,
        )

    def test_admin_follows_brand_color(self):
        result = self.load(BRAND_COLOR="emerald")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), TAILWIND_PALETTE["emerald"]["500"])

    def test_theme_file_setting(self):
        result = self.load(THEME_FILE=V4, BRAND_COLOR="")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertAlmostEqual(parse_color(result.stdout.strip())[2], 144.2, delta=1)

    def test_invalid_brand_color_stops_startup(self):
        result = self.load(BRAND_COLOR="blurple")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("BRAND_COLOR must be", result.stderr)
