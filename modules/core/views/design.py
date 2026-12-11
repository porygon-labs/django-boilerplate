from django import forms
from django.conf import settings
from django.http import Http404
from django.shortcuts import render


class SampleForm(forms.Form):
    """Exercises every field state on the design reference page. Nothing is saved."""

    email = forms.EmailField(
        label="Email address",
        help_text="Format: you@example.com",
        widget=forms.EmailInput(attrs={"autocomplete": "email"}),
    )
    project = forms.CharField(
        label="Project name",
        initial="shop",
        help_text="Lowercase letters, digits, and underscores.",
        widget=forms.TextInput(attrs={"pattern": "[a-z_][a-z0-9_]*"}),
    )
    notes = forms.CharField(label="Notes", required=False, widget=forms.Textarea(attrs={"rows": 3}))
    notify = forms.BooleanField(label="Email me when the build finishes", required=False)

    def clean_email(self):
        email = self.cleaned_data["email"]
        if email.endswith("@example.com"):
            raise forms.ValidationError("Use a real address, not an example.com one.")
        return email


SCALES = {
    "slate": "Survey slate: neutral ground, text, borders",
    "brand": "Brand: primary actions, links, focus, selection (BRAND_COLOR)",
}
STEPS = ["50", "100", "200", "300", "400", "500", "600", "700", "800", "900", "950"]
STATES = [
    ("woodland", "success", "Success, on"),
    ("contour", "warning", "Warning"),
    ("road", "danger", "Danger, error"),
]


def configuration():
    """The infrastructure this process is running with, as legend rows."""
    database = settings.DATABASES["default"]["ENGINE"].rsplit(".", 1)[-1]
    return [
        ("DEBUG", str(settings.DEBUG), "warning" if settings.DEBUG else "on",
         "Development mode" if settings.DEBUG else "Production mode"),
        ("DB_BACKEND", settings.DB_BACKEND, "on", f"Django engine: {database}"),
        ("CACHE_BACKEND", settings.CACHE_BACKEND, "off" if settings.CACHE_BACKEND == "dummy" else "on",
         "Caching disabled" if settings.CACHE_BACKEND == "dummy" else "Caching enabled"),
        ("EMAIL_BACKEND", settings.EMAIL_BACKEND.rsplit(".", 2)[-2], "info", "Where outgoing mail goes"),
        ("STORAGE_PROVIDER", settings.STORAGE_PROVIDER, "on", "Uploaded media storage"),
    ]


def design_system(request):
    """Living reference for the design system. Available only when DEBUG=True."""
    if not settings.DEBUG:
        raise Http404
    form = SampleForm(request.POST or None)
    if request.method == "POST":
        form.is_valid()
    return render(request, "core/design_system.html", {
        "form": form,
        "scales": [(name, purpose, STEPS) for name, purpose in SCALES.items()],
        "states": STATES,
        "configuration": configuration(),
        "type_steps": ["3xl", "2xl", "xl", "lg", "md", "sm"],
    })
