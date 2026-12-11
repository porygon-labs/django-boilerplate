---
name: Django Boilerplate
description: Survey-sheet design system for a production Django starter. Restrained slate and water, no purple.
colors:
  slate-50: "oklch(98.4% 0.003 240)"
  slate-100: "oklch(96.4% 0.005 240)"
  slate-300: "oklch(86.8% 0.012 240)"
  slate-500: "oklch(55.6% 0.022 240)"
  slate-600: "oklch(45.2% 0.024 240)"
  slate-900: "oklch(21.4% 0.02 240)"
  slate-950: "oklch(14.6% 0.016 240)"
  water-50: "oklch(97.4% 0.013 232)"
  water-300: "oklch(80.5% 0.095 232)"
  water-400: "oklch(69.5% 0.125 233)"
  water-700: "oklch(43.5% 0.108 238)"
  water-800: "oklch(37% 0.088 239)"
  water-900: "oklch(31% 0.068 240)"
  woodland-600: "oklch(48% 0.11 152)"
  contour-600: "oklch(50% 0.1 70)"
  road-600: "oklch(50% 0.17 27)"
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
  lg: "12px"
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
    backgroundColor: "{colors.water-700}"
    textColor: "#ffffff"
    rounded: "{rounded.md}"
    padding: "0.5rem 1rem"
    height: "2.5rem"
  button-primary-hover:
    backgroundColor: "{colors.water-800}"
  input:
    backgroundColor: "#ffffff"
    textColor: "{colors.slate-900}"
    rounded: "{rounded.md}"
    padding: "0.5rem 0.75rem"
    height: "2.75rem"
  panel:
    backgroundColor: "#ffffff"
    rounded: "{rounded.lg}"
    padding: "1.5rem"
  collar:
    backgroundColor: "{colors.water-900}"
    textColor: "{colors.water-50}"
---

# Design system

Source of truth: `modules/core/static/core/css/tokens.css` (tokens) and `modules/core/static/core/css/app.css` (base and components). The admin reads the same slate and water scales from `UNFOLD["COLORS"]` in `app/settings.py`. Live reference: `/design/` when `DEBUG=True`.

## Overview

An Operate surface: people land here to do a task (set a password, manage data), so the system is familiar and quiet. Its world is the survey map sheet: a slate ground, water for anything you can act on, and state inks named after map features. The world shows up in four places only: palette, the collar band at the top of each page, status marks shaped like map-legend keys, and tabular numerals.

## Colors

Restrained strategy: neutrals plus one accent. **Every hue stays between 25° and 245°: no purple or violet, ever.**

- **Slate** (hue 240, near-neutral): ground, surfaces, text, borders.
- **Water** (hue 232 to 241): primary buttons, links, focus rings, selection, the collar. Nowhere decorative.
- **Woodland** (success), **contour** (warning), **road** (danger): state only, each with a `-soft` tint for alert backgrounds.

Semantic roles (`--color-text`, `--color-accent`, `--color-border-strong`, …) switch between light and dark with `light-dark()`, following the visitor's system setting. Forced-colors mode maps roles to system colors. Measured contrast: body text 7:1, white on primary button 7.7:1, field borders 4.7:1 (light) and 3.7:1 (dark).

Email cannot use variables or `oklch()`; `templates/email/*.html` carry hex copies of slate and water.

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

- Do take every color, size, and duration from a token. Don't write hex or px values in templates.
- Do use one primary button per view.
- Do pair every state color with an icon, a shape, or words.
- Don't add purple, violet, or indigo hues, gradients, glow, or glass.
- Don't put a label above a heading, or a colored stripe down one side of a box.
- Don't use emoji or Unicode glyphs as icons; add a path to `components/icon.html`.
- Don't animate for decoration. Transitions are 120 to 180ms and only show a state change.
