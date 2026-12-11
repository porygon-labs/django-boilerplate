# Product

<!-- impeccable:product-schema 1 -->

> Facts marked *(inferred)* come from the repository and the owner's request, not from an interview. Confirm or correct them.

## Platform

web

## Users

- **Primary:** Django developers who clone this boilerplate to start a new product. They want a working project in minutes and will replace the sample module with their own. *(inferred)*
- **Secondary:** staff of the product built on top of it, who sign in to the admin to manage data, and invited users who set their first password from an email link. *(inferred)*

## Product Purpose

A production-ready Django starter: environment-based configuration, Unfold admin, PostgreSQL or SQLite, local or S3 storage, cache and email backends, Docker and bare-metal deployment, and a module generator. Success means a new developer runs one command after cloning and has a working admin, without editing settings first.

## Positioning

Deliberate defaults with no speculative architecture to remove. It ships infrastructure, not product decisions (APIs, background jobs, social auth stay with the application).

## Operating Context

- Developers work in a terminal and an editor, run `make setup` and `make run`, and open the admin at `http://127.0.0.1:8000/`.
- End users meet three surfaces: the Unfold admin, the account pages under `/accounts/` (set or reset a password), and transactional email.

## Capabilities and Constraints

- Django 6.1, Python 3.14, uv, Unfold admin, WhiteNoise for static files.
- No frontend build step. CSS and JS ship as static files served by WhiteNoise.
- The admin look is owned by Unfold and configured through `UNFOLD["COLORS"]` in settings; the design system must feed the same tokens to it.
- The boilerplate has no public marketing site and no customers; nothing on its pages may claim otherwise.

## Brand Commitments

- **No purple or violet anywhere in the palette.** (owner's explicit requirement)
- Product name is configurable through `SITE_NAME`; templates must not hardcode a brand.

## Evidence on Hand

- README.md, wiki/, docs/ describe the stack and setup.
- No logo, testimonials, metrics, or screenshots exist. Do not fabricate them.

## Product Principles

1. Clone, run, work: no step should require reading settings.py first.
2. Defaults are safe for development and refuse to run insecurely in production.
3. Everything the app renders inherits one token set, so renaming or recoloring is a one-file change.
4. Ship only what a new project actually uses; every component in the system has a real page using it.

## Accessibility & Inclusion

WCAG 2.2 AA for text contrast, focus visibility, and keyboard use on every shipped page. *(inferred: no stricter standard was given)*
