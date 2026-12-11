# Design System

Every page the boilerplate renders shares one set of tokens and components: the account pages, the error pages, transactional email, and the Unfold admin.
Feature templates you add pick them up by extending `base.html`.

![Design system reference page in light mode](assets/design-system/reference-light.webp)

The live reference is at <http://127.0.0.1:8000/design/> while `DEBUG=True`.
It shows the tokens, every component state, and the infrastructure settings the running process uses.

## Make It Yours

Starting a new app from this repository? Two lines in `.env` rebrand everything:

```dotenv
SITE_NAME="Acme Inventory"
BRAND_COLOR="#16a34a"
```

`BRAND_COLOR` takes a hex color (quote it, because of the `#`) or an OKLCH hue in degrees such as `237`.
From it, `modules/core/theme.py` builds the full 50 to 950 scale and feeds the same values to the site's CSS, the Unfold admin, and email.
Lightness is fixed per step, so contrast holds for any color: white text on the primary button stays above 7:1.
Colors that would fall outside sRGB are softened automatically, and an invalid value stops startup with a message that says what to write instead.

![The design reference page with BRAND_COLOR set to green](assets/design-system/brand-example-site.webp)

![The admin sign-in with the same brand color](assets/design-system/brand-example-admin.webp)

Commit both lines to the fork's `.env.example` so every developer and deployment gets the brand.
Grays have no hue, so `BRAND_COLOR` rejects them; for a monochrome look, edit the scales in `tokens.css` instead.

## Where It Lives

| Path | Holds |
| --- | --- |
| `.env` → `SITE_NAME`, `BRAND_COLOR` | Product name and brand color. |
| `modules/core/theme.py` | Builds the brand scale from `BRAND_COLOR`. |
| `modules/core/static/core/css/tokens.css` | Colors, type, space, radius, motion. `--brand-*` holds the default scale, overridden per request. |
| `modules/core/static/core/css/app.css` | Element defaults, layout helpers, and components, in cascade layers. |
| `modules/core/static/core/js/forms.js` | Keeps ARIA in step with field validation; shows a busy state on submit. |
| `modules/core/templates/base.html` | Page shell: head, collar, messages, `content` block. |
| `modules/core/templates/components/` | Field, form errors, messages, icon. |
| `modules/core/templatetags/ds.py` | `{% widget %}`, `{% icon %}`, `{% brand_style %}`, and `{% brand_hex %}` tags. |
| `app/settings.py` → `UNFOLD["COLORS"]` | Slate for the admin's neutrals; `primary` comes from `BRAND_COLOR`. |
| `DESIGN.md` | Machine-readable tokens and rules for AI agents and design tools. |

No build step: the CSS and JavaScript ship as static files served by WhiteNoise.

## Color

The palette is restrained: a near-neutral slate ground, the brand color for anything you can act on, and three state inks.
The default brand is hue 237 (blue-cyan), so the default palette has **no purple or violet**.

![Color scales](assets/design-system/color.webp)

| Scale | Role | Key steps |
| --- | --- | --- |
| Slate (hue 240) | Ground, surfaces, text, borders | `--slate-50` ground, `--slate-600` muted text, `--slate-900` text |
| Brand (from `BRAND_COLOR`, default hue 237) | Primary buttons, links, focus, selection, collar | `--brand-700` button, `--brand-900` collar |
| Woodland (hue 152) | Success | `--color-success`, `--color-success-soft` |
| Contour (hue 70 to 85) | Warning | `--color-warning`, `--color-warning-soft` |
| Road (hue 27) | Danger and errors | `--color-danger`, `--color-danger-soft` |

Templates use the semantic roles, never the raw scales: `--color-text`, `--color-text-muted`, `--color-surface`, `--color-border`, `--color-border-strong`, `--color-accent`, `--color-link`, `--color-focus`, and the state pairs above.
Each role switches between light and dark with `light-dark()`, following the visitor's system setting.

| Pair | Contrast |
| --- | --- |
| Body text on ground | 7:1 |
| White on primary button | above 7:1 for any `BRAND_COLOR` |
| Field border on surface (light, dark) | 4.7:1, 3.7:1 |
| State ink on its tint | 5.4:1 or more |

In Windows High Contrast and other forced-color modes, roles map to system colors.

## Dark Mode

![Design system reference page in dark mode](assets/design-system/reference-dark.webp)

Dark mode needs no extra markup.
`<meta name="color-scheme" content="light dark">` and `color-scheme: light dark` on `:root` also theme scrollbars and native form controls.

## Type

System fonts only: nothing to download, and native rendering on every platform.
The scale is fixed at a 1.2 ratio, because product screens read at one size on every display.

![Type scale](assets/design-system/type.webp)

| Token | Size | Use |
| --- | --- | --- |
| `--text-3xl` | 2.07rem | Rare: a single page title that needs extra weight |
| `--text-2xl` | 1.73rem | `h1` |
| `--text-xl` | 1.44rem | `h2` |
| `--text-lg` | 1.2rem | `h3`, lede paragraphs |
| `--text-md` | 1rem | Body |
| `--text-sm` | 0.83rem | Hints, table cells, status marks |

Paragraphs cap at 60ch, headings balance their lines, and tables use tabular numerals.

## Space, Radius, Elevation

- Space follows a 4px step: `--space-1` (0.25rem) to `--space-8` (4rem).
- Radius: `--radius-sm` 4px for chips, `--radius-md` 6px for buttons, fields, and alerts (the admin uses the same), `--radius-lg` 12px for panels and tables.
- Surfaces separate with a 1px border. `--shadow-raised` is for overlays only.

## Components

### Collar

The band at the top of every page: site name (`SITE_NAME`), a Development mark when `DEBUG=True`, and an optional `nav` block.

### Buttons

![Button variants and states](assets/design-system/buttons.webp)

```html
<button type="submit" class="button button--primary">Save changes</button>
<a class="button" href="...">Cancel</a>
<button type="button" class="button button--danger">Delete module</button>
<button type="button" class="button button--quiet">Show details</button>
```

Add `button--block` for full width.
Use one primary button per view.
`forms.js` sets `aria-busy="true"` on the submit button while a valid form submits, which shows a spinner.

### Form Fields

![Form fields](assets/design-system/forms.webp)

Render any Django form field with the shared component:

```django
<form method="post" class="form panel">
  {% csrf_token %}
  {% include "components/form_errors.html" %}
  {% for field in form %}{% include "components/field.html" %}{% endfor %}
  <button type="submit" class="button button--primary">Save</button>
</form>
```

The hint sits above the input so a phone keyboard never covers it.
Client-side errors appear only after the user leaves a field or submits (`:user-invalid`).
Server errors render with an icon and text, and the field is marked `aria-invalid="true"` with the message in `aria-describedby`.

![Form with a server-side error](assets/design-system/forms-errors.webp)

To render only the widget in a custom layout, load the tags and use `{% widget field %}`.

### Alerts and Messages

![Alerts](assets/design-system/alerts.webp)

```django
{% load ds %}
<div class="alert alert--warning">{% icon "warning" "Warning" %}<p>DEBUG is on.</p></div>
```

Variants: `alert--info` (default), `alert--success`, `alert--warning`, `alert--error`.
Django messages render this way automatically through `base.html`.

### Status Marks

![Status marks](assets/design-system/keys.webp)

```html
<span class="key key--on">Running</span>
<span class="key key--off">Stopped</span>
<span class="key key--info">Queued</span>
<span class="key key--warning">Degraded</span>
<span class="key key--danger">Failed</span>
```

Borrowed from map legends: each state has its own shape, so the mark still reads in grayscale, for color-blind users, and in forced colors.

### Tables

![Table with status marks](assets/design-system/configuration.webp)

```html
<div class="table-wrap">
  <table class="table">
    <thead><tr><th scope="col">Setting</th><th scope="col">Value</th></tr></thead>
    <tbody><tr><td><code>DB_BACKEND</code></td><td>sqlite</td></tr></tbody>
  </table>
</div>
```

`table-wrap` scrolls horizontally on narrow screens.

### Icons

```django
{% load ds %}
{% icon "error" "Error" %}   {# meaningful: announced as "Error" #}
{% icon "arrow-left" %}      {# decorative: hidden from screen readers #}
```

Available: `error`, `success`, `warning`, `info`, `arrow-left`.
Add more as SVG paths in `components/icon.html` with the same 24px grid and 2px stroke.

## Pages Using It

| Page | Template |
| --- | --- |
| Set a password from an invitation link | `accounts/password_set.html` |
| Password saved | `accounts/password_set_done.html` |
| Page not found | `404.html` |
| Server error | `500.html` (self-contained, no context processors) |
| Design reference | `core/design_system.html` |

![Set password page](assets/design-system/password-set-light.webp)

![Set password page in dark mode](assets/design-system/password-set-dark.webp)

The admin uses the same palette through Unfold:

![Admin sign-in](assets/design-system/admin-login-light.webp)

On a phone, layouts collapse to one column and tables scroll:

<img src="assets/design-system/reference-mobile.webp" alt="Design reference page on a phone" width="320">

## Use It in a Feature

```django
{% extends "base.html" %}
{% block title %}Products{% endblock %}
{% block content %}
<h1>Products</h1>
...
{% endblock %}
```

`{% block page_class %} page--narrow{% endblock %}` gives a single 30rem column for one-task pages.
Layout helpers: `.stack` (vertical rhythm), `.cluster` (wrapping row), `.grid-auto` (responsive grid), `.panel` (bordered surface).

## Change the Look

- **Brand color:** set `BRAND_COLOR`. Nothing else to edit.
- **Neutrals, state colors, type, space:** edit `tokens.css`. If you change the slate scale, copy it into `UNFOLD["COLORS"]["base"]` in `app/settings.py` too, and update the slate hex values in `templates/email/*.html` (email clients support neither CSS variables nor `oklch()`).

Then open `/design/` in light and dark mode and check contrast.
Keep the rules in `DESIGN.md` in step: take every value from a token, and pair every state color with an icon, shape, or words.

## Refresh the Screenshots

The images in `docs/assets/design-system/` are captures of `/design/`, the account pages, and the admin sign-in at 1280×800 and 390×844, in light and dark mode, without the debug toolbar.
Retake them when the tokens or components change.
