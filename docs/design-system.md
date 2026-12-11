# Design System

Every page the boilerplate renders shares one set of tokens and components: the account pages, the error pages, transactional email, and the Unfold admin.
Feature templates you add pick them up by extending `base.html`.

![Design system reference page in light mode](assets/design-system/reference-light.webp)

The live reference is at <http://127.0.0.1:8000/design/> while `DEBUG=True`.
It shows the tokens, every component state, and the infrastructure settings the running process uses.

## Where It Lives

| Path | Holds |
| --- | --- |
| `modules/core/static/core/css/tokens.css` | Colors, type, space, radius, motion. The only place values are defined. |
| `modules/core/static/core/css/app.css` | Element defaults, layout helpers, and components, in cascade layers. |
| `modules/core/static/core/js/forms.js` | Keeps ARIA in step with field validation; shows a busy state on submit. |
| `modules/core/templates/base.html` | Page shell: head, collar, messages, `content` block. |
| `modules/core/templates/components/` | Field, form errors, messages, icon. |
| `modules/core/templatetags/ds.py` | `{% widget %}` and `{% icon %}` tags. |
| `app/settings.py` → `UNFOLD["COLORS"]` | The same slate and water scales for the admin. |
| `DESIGN.md` | Machine-readable tokens and rules for AI agents and design tools. |

No build step: the CSS and JavaScript ship as static files served by WhiteNoise.

## Color

The palette is restrained: a near-neutral slate ground, water blue for anything you can act on, and three state inks.
Every hue sits between 25° and 245°, so there is **no purple or violet**.

![Color scales](assets/design-system/color.webp)

| Scale | Role | Key steps |
| --- | --- | --- |
| Slate (hue 240) | Ground, surfaces, text, borders | `--slate-50` ground, `--slate-600` muted text, `--slate-900` text |
| Water (hue 232 to 241) | Primary buttons, links, focus, selection, collar | `--water-700` button, `--water-900` collar |
| Woodland (hue 152) | Success | `--color-success`, `--color-success-soft` |
| Contour (hue 70 to 85) | Warning | `--color-warning`, `--color-warning-soft` |
| Road (hue 27) | Danger and errors | `--color-danger`, `--color-danger-soft` |

Templates use the semantic roles, never the raw scales: `--color-text`, `--color-text-muted`, `--color-surface`, `--color-border`, `--color-border-strong`, `--color-accent`, `--color-link`, `--color-focus`, and the state pairs above.
Each role switches between light and dark with `light-dark()`, following the visitor's system setting.

| Pair | Contrast |
| --- | --- |
| Body text on ground | 7:1 |
| White on primary button | 7.7:1 |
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

1. Edit the scales in `tokens.css`.
2. Copy the slate and water values into `UNFOLD["COLORS"]` in `app/settings.py` so the admin matches.
3. Update the hex copies in `templates/email/*.html`: email clients do not support CSS variables or `oklch()`.
4. Open `/design/` in light and dark mode and check contrast.

Keep the rules in `DESIGN.md` in step: take every value from a token, pair every state color with an icon, shape, or words, and keep purple and violet out of the palette.

## Refresh the Screenshots

The images in `docs/assets/design-system/` are captures of `/design/`, the account pages, and the admin sign-in at 1280×800 and 390×844, in light and dark mode, without the debug toolbar.
Retake them when the tokens or components change.
