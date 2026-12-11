"""Template helpers for the design system (see DESIGN.md)."""

from django import template
from django.conf import settings
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from modules.core.theme import css_scale, hex_scale

register = template.Library()

CHECK_INPUTS = {"checkbox", "radio"}


@register.simple_tag
def widget(bound_field):
    """Render a form field's widget with the design system's classes and ARIA wiring.

    Pairs with components/field.html: the hint is announced with the field, server
    errors mark it invalid, and the client error id lets forms.js link it on blur.
    """
    attrs = {}
    input_type = getattr(bound_field.field.widget, "input_type", None)
    if input_type not in CHECK_INPUTS:
        existing = bound_field.field.widget.attrs.get("class", "")
        attrs["class"] = f"{existing} input".strip()

    described_by = []
    if bound_field.help_text:
        described_by.append(f"{bound_field.auto_id}-hint")
    if bound_field.errors:
        described_by.append(f"{bound_field.auto_id}-errors")
        attrs["aria-invalid"] = "true"
    if described_by:
        attrs["aria-describedby"] = " ".join(described_by)
    attrs["data-error"] = f"{bound_field.auto_id}-client-error"
    return bound_field.as_widget(attrs=attrs)


@register.inclusion_tag("components/icon.html")
def icon(name, label=""):
    """Inline SVG icon. Decorative unless a label is given."""
    return {"name": name, "label": label}


@register.simple_tag
def brand_style():
    """Override the --brand-* scale in tokens.css with the one built from BRAND_COLOR."""
    scale = css_scale(settings.BRAND_COLOR)
    declarations = "".join(f"--brand-{step}:{value};" for step, value in scale.items())
    return format_html("<style>:root{{{}}}</style>", mark_safe(declarations))


@register.simple_tag
def brand_hex(step):
    """A brand step as hex, for email clients that support neither oklch() nor variables."""
    return hex_scale(settings.BRAND_COLOR)[str(step)]
