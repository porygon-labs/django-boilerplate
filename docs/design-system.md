# Design System

Every page the boilerplate renders shares one set of tokens and components: the account pages, the error pages, transactional email, and the Unfold admin.
Feature templates you add pick them up by extending `base.html`.

![Design system reference page in light mode](assets/design-system/reference-light.webp)

The live reference is at <http://127.0.0.1:8000/design/> while `DEBUG=True`.
It shows the tokens, every component state, and the infrastructure settings the running process uses.

## Make It Yours

The design system speaks the Tailwind / shadcn/ui theme format: the same `--background`, `--foreground`, `--primary`, `--radius` variables in a `:root` block and a `.dark` block.
Whatever you pick below, the site, the Unfold admin, and email all follow it.
Starting a new app from this repository takes one of three levels of effort.

### 1. Name

```dotenv
SITE_NAME="Acme Inventory"
```

Used in page titles, the admin, and the collar at the top of every page.

### 2. One color

```dotenv
BRAND_COLOR=emerald
```

`BRAND_COLOR` swaps the primary color family (primary, ring, accent, sidebar) and keeps the rest of the theme. It accepts:

- a Tailwind color name, using Tailwind's exact palette: `red`, `orange`, `amber`, `yellow`, `lime`, `green`, `emerald`, `teal`, `cyan`, `sky`, `blue`, `indigo`, `violet`, `purple`, `fuchsia`, `pink`, `rose`, `slate`, `gray`, `zinc`, `neutral`, `stone`, `mauve`, `olive`, `mist`, `taupe`;
- a hex color, quoted because of the `#`: `BRAND_COLOR="#16a34a"`;
- an OKLCH hue in degrees: `BRAND_COLOR=237`.

The primary button uses step 700 in light mode and 400 in dark mode, so text on it stays readable for every option.

![The design reference page with a green BRAND_COLOR](assets/design-system/brand-example-site.webp)

### 3. A full theme

Generate a theme with any Tailwind theme tool, such as [tweakcn](https://tweakcn.com/editor/theme) or the [shadcn/ui themes](https://ui.shadcn.com/themes) page, and save its CSS as `theme.css` in the project root.
Paste the whole export: the `:root` and `.dark` blocks are read, and everything else (`@import`, `@theme inline`, `@layer base`) is ignored.

```css
:root {
  --background: oklch(0.9711 0.0074 80.7211);
  --foreground: oklch(0.3000 0.0358 30.2042);
  --primary: oklch(0.5234 0.1347 144.1672);
  --primary-foreground: oklch(1.0000 0 0);
  --font-sans: Montserrat, sans-serif;
  --radius: 0.5rem;
  /* ... */
}

.dark {
  --background: oklch(0.2683 0.0279 150.7681);
  --primary: oklch(0.6731 0.1624 144.2083);
  /* ... */
}
```

![A pasted Tailwind theme on the design reference page](assets/design-system/theme-tailwind-light.webp)

![The same theme in the admin, dark mode](assets/design-system/theme-tailwind-admin-dark.webp)

What to know:

- **Formats:** oklch() (0 to 1 or percent lightness), hsl(), rgb(), hex, and Tailwind v3 bare triplets such as `220 14% 96%` all work, in Tailwind v3 or v4 exports.
- **Missing variables** keep the values from `modules/core/themes/default.css`, so a partial theme works. Sidebar colors left out follow the theme's own primary. `--success` and `--warning` are not part of shadcn/ui; the defaults stay unless you add them.
- **Dark mode** follows the visitor's system setting. `class="dark"` or `class="light"` on `<html>` forces one, the same convention shadcn/ui uses.
- **Fonts** named in `--font-sans` must be loaded. Set `THEME_FONT_URL` to a stylesheet URL, for example `https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700&display=swap`, or self-host them. Without a URL, the browser falls back to the next font in the list.
- **Another file name:** `THEME_FILE=themes/acme.css` (relative to the project root).
- **`BRAND_COLOR` wins** over the theme file for the primary family when both are set.
- **Mistakes stop startup** with a message naming the variable, so a typo never ships silently.

Commit `theme.css` and your `.env.example` changes in the fork so every developer and deployment gets the same look.

## Where It Lives

| Path | Holds |
| --- | --- |
| `theme.css` (optional, project root) | Your theme, in Tailwind / shadcn/ui format. |
| `modules/core/themes/default.css` | The default theme; fills in anything `theme.css` leaves out. |
| `modules/core/theme.py` | Reads the theme, applies `BRAND_COLOR`, and derives the admin scales and email colors. |
| `modules/core/tailwind_palette.py` | Tailwind's color palette, for `BRAND_COLOR=emerald` and friends. |
| `modules/core/static/core/css/tokens.css` | Type scale, spacing, motion, and values derived from the theme (radius steps, hover and tint colors). |
| `modules/core/static/core/css/app.css` | Element defaults, layout helpers, and components, in cascade layers. |
| `modules/core/static/core/js/forms.js` | Keeps ARIA in step with field validation; shows a busy state on submit. |
| `modules/core/templates/base.html` | Page shell: head, theme, collar, messages, `content` block. |
| `modules/core/templates/components/` | Field, form errors, messages, icon. |
| `modules/core/templatetags/ds.py` | `{% widget %}`, `{% icon %}`, `{% theme_style %}`, and `{% theme_color %}` tags. |
| `app/settings.py` → `UNFOLD` | Admin colors and radius, generated from the theme. |
| `DESIGN.md` | Machine-readable tokens and rules for AI agents and design tools. |

No build step: the CSS and JavaScript ship as static files served by WhiteNoise, and the theme's variables are written into each page.

## Color

Components use the theme variables directly, with shadcn/ui meanings:

![Theme colors on the reference page](assets/design-system/color.webp)

| Variable | Used for |
| --- | --- |
| `--background`, `--foreground` | Page ground and body text |
| `--card` | Panels, tables, fields |
| `--muted`, `--muted-foreground` | Sunken surfaces (table headers, code), hints and secondary text |
| `--primary`, `--primary-foreground` | Primary buttons, links, selection, checkboxes |
| `--accent`, `--accent-foreground` | Info alerts and subtle highlights |
| `--destructive` | Errors, danger buttons |
| `--success`, `--warning` | Success and warning alerts and status marks (extensions to shadcn/ui) |
| `--border`, `--input` | Dividers; field and control borders |
| `--ring` | Focus outlines |
| `--sidebar`, `--sidebar-foreground` | The collar at the top of the page |
| `--radius` | Base radius; `--radius-sm`, `-md`, `-lg`, `-xl` derive from it like Tailwind's |
| `--font-sans`, `--font-mono` | Body and code type |
| `--shadow-lg` | Overlays |

`tokens.css` derives `--primary-hover` and the `--success-soft`, `--warning-soft`, and `--destructive-soft` tints by mixing theme colors, so a theme never needs to define them.
The admin's 50 to 950 `primary` and `base` scales are generated from `--primary` and `--muted-foreground` (or taken straight from Tailwind's palette when `BRAND_COLOR` names one).
Email gets hex copies of the light-mode colors.

The default theme is slate with a blue-cyan primary and has **no purple or violet**.
Its contrast:

| Pair | Contrast |
| --- | --- |
| Body text on background | 7:1 |
| Primary button text | 7.7:1 |
| Field border on card (light, dark) | 4.7:1, 3.7:1 |
| State color on its tint | 5.4:1 or more |

A theme you paste brings its own contrast. Check it on `/design/` in light and dark mode; many generated themes use a `--input` as faint as `--border`, which makes fields hard to see.

In Windows High Contrast and other forced-color modes, roles map to system colors.

## Dark Mode

![Design system reference page in dark mode](assets/design-system/reference-dark.webp)

Dark mode needs no extra markup: the theme's `.dark` values apply when the system is dark, and `color-scheme` also themes scrollbars and native form controls.

## Type

The default theme uses system fonts: nothing to download, and native rendering on every platform. A theme can name others in `--font-sans` and `--font-mono` (see `THEME_FONT_URL` above).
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
- Radius follows the theme's `--radius` (0.5rem by default): `--radius-sm` for chips, `--radius-md` for buttons, fields, and alerts (the admin uses the same), `--radius-xl` for panels and tables.
- Surfaces separate with a 1px border. `--shadow-lg` is for overlays only.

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

- **Brand color only:** set `BRAND_COLOR`.
- **Everything else:** put a Tailwind-format `theme.css` in the project root, or edit `modules/core/themes/default.css` to change the boilerplate's own default.
- **Type, spacing, motion:** edit `tokens.css`.

Then open `/design/` in light and dark mode and check contrast.
Keep the rules in `DESIGN.md` in step: take every value from a theme variable or token, and pair every state color with an icon, shape, or words.

## Refresh the Screenshots

The images in `docs/assets/design-system/` are captures of `/design/`, the account pages, and the admin sign-in at 1280×800 and 390×844, in light and dark mode, without the debug toolbar.
The `theme-tailwind-*` captures use `modules/core/tests/fixtures/tailwind_v4_theme.css` as `theme.css`; the `brand-example-*` captures use `BRAND_COLOR="#16a34a"`.
Retake them when the tokens or components change.
