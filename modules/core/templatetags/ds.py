"""Template helpers for the design system (see DESIGN.md)."""

from django import template
from django.conf import settings
from django.utils.html import format_html
from django.utils.safestring import mark_safe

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
def theme_style():
    """The theme's variables for this page, plus the web font stylesheet when one is set."""
    font = (
        format_html('<link rel="stylesheet" href="{}">', settings.THEME_FONT_URL)
        if settings.THEME_FONT_URL
        else ""
    )
    return format_html("{}<style>{}</style>", font, mark_safe(settings.THEME.stylesheet()))


@register.simple_tag
def theme_color(name):
    """A light-mode theme color as hex, for email clients that support neither oklch() nor variables."""
    return settings.THEME.email_colors()[name]
