import os
import subprocess
import sys

from django.template import Context, Template
from django.test import SimpleTestCase, override_settings

from modules.core.theme import (
    STEPS,
    BrandColorError,
    _in_gamut,
    _oklch_to_linear_rgb,
    brand_scale,
    css_scale,
    hex_scale,
    parse_brand_color,
)


def contrast_with_white(hex_color):
    channels = [int(hex_color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    luminance = 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]
    return 1.05 / (luminance + 0.05)


class BrandScaleTests(SimpleTestCase):
    SAMPLES = ["237", "0", "90", "150", "#e11d48", "#16a34a", "#ca8a04", "#f97316", "#0e7490"]

    def test_hue_and_hex_inputs_are_understood(self):
        self.assertEqual(parse_brand_color("237"), (237.0, 1.0))
        hue, _ = parse_brand_color("#e11d48")
        self.assertAlmostEqual(hue, 17, delta=2)

    def test_scale_has_every_step_inside_srgb(self):
        for sample in self.SAMPLES:
            scale = brand_scale(sample)
            self.assertEqual(tuple(scale), STEPS)
            for color in scale.values():
                self.assertTrue(_in_gamut(_oklch_to_linear_rgb(*color)), (sample, color))

    def test_white_text_on_primary_button_stays_readable_for_any_brand(self):
        for sample in self.SAMPLES:
            self.assertGreaterEqual(contrast_with_white(hex_scale(sample)["700"]), 4.5, sample)

    def test_invalid_and_gray_values_are_rejected(self):
        for value in ["blue", "#12345", "#777777"]:
            with self.assertRaises(BrandColorError):
                parse_brand_color(value)

    def test_formats(self):
        self.assertRegex(css_scale("237")["500"], r"^oklch\(\d+\.\d% \d\.\d{3} \d+\.\d\)$")
        self.assertRegex(hex_scale("237")["500"], r"^#[0-9a-f]{6}$")


class BrandTemplateTagTests(SimpleTestCase):
    @override_settings(BRAND_COLOR="#e11d48")
    def test_brand_style_overrides_the_scale(self):
        html = Template("{% load ds %}{% brand_style %}").render(Context())

        self.assertTrue(html.startswith("<style>:root{--brand-50:oklch("))
        self.assertIn(f"--brand-700:{css_scale('#e11d48')['700']};", html)

    @override_settings(BRAND_COLOR="#e11d48")
    def test_brand_hex_for_email(self):
        html = Template("{% load ds %}{% brand_hex 700 %}").render(Context())

        self.assertEqual(html, hex_scale("#e11d48")["700"])


class BrandSettingTests(SimpleTestCase):
    def load(self, value):
        environment = {**os.environ, "BRAND_COLOR": value}
        return subprocess.run(
            [sys.executable, "-c", "from django.conf import settings; "
             "print(settings.UNFOLD['COLORS']['primary']['700'])"],
            capture_output=True, env=environment, text=True,
        )

    def test_admin_follows_brand_color(self):
        result = self.load("#16a34a")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), css_scale("#16a34a")["700"])

    def test_invalid_brand_color_stops_startup_with_a_hint(self):
        result = self.load("blue")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("BRAND_COLOR must be a hex color", result.stderr)
