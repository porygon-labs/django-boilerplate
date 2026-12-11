---
name: Django Boilerplate
description: Survey-sheet design system for a production Django starter, themed with Tailwind / shadcn/ui variables. Default palette is slate with a blue-cyan primary and no purple.
colors:
  background: "oklch(98.4% 0.003 240)"
  foreground: "oklch(21.4% 0.02 240)"
  card: "oklch(100% 0 0)"
  muted: "oklch(96.4% 0.005 240)"
  muted-foreground: "oklch(45.2% 0.024 240)"
  primary: "oklch(43.5% 0.094 237.0)"
  primary-foreground: "oklch(100% 0 0)"
  accent: "oklch(97.4% 0.013 237.0)"
  accent-foreground: "oklch(31.0% 0.066 237.0)"
  destructive: "oklch(50% 0.17 27)"
  success: "oklch(48% 0.11 152)"
  warning: "oklch(50% 0.1 70)"
  border: "oklch(86.8% 0.012 240)"
  input: "oklch(55.6% 0.022 240)"
  ring: "oklch(50.5% 0.109 237.0)"
  sidebar: "oklch(31.0% 0.066 237.0)"
  sidebar-foreground: "oklch(97.4% 0.013 237.0)"
typography:
  heading:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, Helvetica Neue, Arial, sans-serif"
    fontSize: "1.728rem"
    fontWeight: 680
    lineHeight: 1.25
    letterSpacing: "-0.015em"
  body:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, Helvetica Neue, Arial, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, Helvetica Neue, Arial, sans-serif"
    fontSize: "0.8333rem"
    fontWeight: 550
    lineHeight: 1.25
  code:
    fontFamily: "ui-monospace, SF Mono, Cascadia Code, Menlo, Consolas, monospace"
    fontSize: "0.9em"
rounded:
  sm: "4px"
  md: "6px"
  lg: "8px"
  xl: "12px"
spacing:
  "1": "0.25rem"
  "2": "0.5rem"
  "3": "0.75rem"
  "4": "1rem"
  "5": "1.5rem"
  "6": "2rem"
  "7": "3rem"
  "8": "4rem"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.primary-foreground}"
    rounded: "{rounded.md}"
    padding: "0.5rem 1rem"
    height: "2.5rem"
  input:
    backgroundColor: "{colors.card}"
    textColor: "{colors.foreground}"
    rounded: "{rounded.md}"
    padding: "0.5rem 0.75rem"
    height: "2.75rem"
  panel:
    backgroundColor: "{colors.card}"
    rounded: "{rounded.xl}"
    padding: "1.5rem"
  collar:
    backgroundColor: "{colors.sidebar}"
    textColor: "{colors.sidebar-foreground}"
---

# Design system

Source of truth: the theme, in Tailwind / shadcn/ui variables: `modules/core/themes/default.css`, overridden by a project `theme.css` and `BRAND_COLOR`. `modules/core/theme.py` turns it into the page stylesheet, the Unfold admin scales, and email hex colors. `tokens.css` holds type, spacing, and motion; `app.css` the components. Live reference: `/design/` when `DEBUG=True`. Human guide: `docs/design-system.md`. The frontmatter above lists the default theme's light values.

## Overview

An Operate surface: people land here to do a task (set a password, manage data), so the system is familiar and quiet. Its world is the survey map sheet: a slate ground, the brand color for anything you can act on, and state inks named after map features. The world shows up in four places only: palette, the collar band at the top of each page, status marks shaped like map-legend keys, and tabular numerals.

## Colors

Restrained strategy: neutrals plus one accent. **The default palette has no purple or violet.** Forks restyle with `BRAND_COLOR` (a Tailwind color name, hex, or hue) or a full `theme.css`.

Components read shadcn/ui-named variables directly:

- **Neutrals** (default: slate, hue 240): `--background`, `--card`, `--muted`, `--foreground`, `--muted-foreground`, `--border`, `--input`.
- **Primary** (default: blue-cyan, hue 237): `--primary`, `--primary-foreground`, `--ring`, `--accent`, and the collar's `--sidebar`. Primary buttons, links, focus rings, selection. Nowhere decorative.
- **States:** `--success` (woodland), `--warning` (contour), `--destructive` (road). `tokens.css` derives `-soft` tints for alert backgrounds by mixing with `--background`.

Light values sit in `:root`, dark values in `.dark`; dark applies under the system setting or a `dark` class on `<html>`. Forced-colors mode maps roles to system colors. Default theme contrast: body text 7:1, primary button text 7.7:1, field borders 4.7:1 (light) and 3.7:1 (dark).

Email cannot use variables or `oklch()`; `templates/email/*.html` use `{% theme_color "primary" %}` and friends, which return hex.

## Typography

System sans for everything, system mono for code: no font download, native rendering, familiar to every user. Fixed scale with a 1.2 ratio (`--text-sm` 0.833rem to `--text-3xl` 2.07rem); product screens do not use fluid type. Headings balance, paragraphs wrap `pretty` and cap at 60ch. Tables use tabular numerals.

## Layout

`.page` caps content at 72rem; `.page--narrow` (30rem) is for single-task pages such as setting a password. Spacing follows a 4px step (`--space-1` to `--space-8`). More space above a heading than below it. Helpers: `.stack`, `.cluster`, `.grid-auto`.

## Elevation & Depth

Flat by default. Surfaces separate with a 1px border (`.panel`, `.table-wrap`), never border plus shadow. `--shadow-raised` exists for overlays only (menus, dialogs).

## Shapes

`--radius-sm` 4px (small chips, code), `--radius-md` 6px (buttons, fields, alerts; matches Unfold), `--radius-lg` 12px (panels, tables). No pills.

## Components

- **Collar** (`.collar`): the top band. Site name, environment mark, nav. Nothing else.
- **Button** (`.button`, `--primary`, `--danger`, `--quiet`, `--block`): default, hover, active, disabled, and busy (`aria-busy="true"` shows a spinner; `forms.js` sets it on submit).
- **Field** (`{% include "components/field.html" %}` with `{% widget field %}` from `{% load ds %}`): label, hint above the input, server errors visible with an icon, client errors only after `:user-invalid`. `forms.js` keeps `aria-invalid` and `aria-describedby` in step.
- **Alert** (`.alert--info|success|warning|error`): icon plus text, never color alone. Django messages render through `components/messages.html`.
- **Status mark** (`.key--on|off|info|warning|danger`): a legend key. Each state has its own shape (filled circle, hollow circle, square, triangle, diamond), so it survives grayscale and forced colors.
- **Table** (`.table-wrap > .table`): sunken header, row dividers, horizontal scroll on narrow screens.
- **Icon** (`{% icon "error" "Error" %}`): inline SVG, 2px stroke; pass a label when it carries meaning.

## Do's and Don'ts

- Do take every color, size, and duration from a theme variable or token. Don't write hex or px values in templates.
- Do use one primary button per view.
- Do pair every state color with an icon, a shape, or words.
- Don't hardcode theme colors anywhere: use `var(--primary)` and the other theme variables, or `{% theme_color %}` in email.
- Do keep theme variable names shadcn/ui-compatible, so any Tailwind theme can replace the default.
- Don't add gradients, glow, or glass. Keep the default palette free of purple and violet.
- Don't put a label above a heading, or a colored stripe down one side of a box.
- Don't use emoji or Unicode glyphs as icons; add a path to `components/icon.html`.
- Don't animate for decoration. Transitions are 120 to 180ms and only show a state change.
