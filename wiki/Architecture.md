# Architecture

## Boundary

This repository provides production infrastructure and conventions without prescribing application-specific architecture.

It includes:

- Django settings driven by environment variables, each with a working development default.
- SQLite for zero-setup development and PostgreSQL for production.
- Gunicorn and Nginx deployment.
- Local and S3-compatible file storage.
- Django-native cache and email backend selection.
- Package-based feature modules.
- Health checks, structured logging, tests, and CI.
- A design system: CSS tokens, components, and base templates shared by the account pages, error pages, email, and the admin.

It deliberately does not include APIs, task queues, domain service layers, repositories, social authentication, or frontend frameworks without a product requirement.
The design system is plain CSS and a few lines of JavaScript with no build step; adopt a frontend framework only when the product needs one.

## Provider Independence

Feature code uses Django interfaces rather than provider clients:

- `django.core.cache.cache` instead of Redis calls.
- `django.core.mail` instead of provider SDKs.
- Django storage APIs instead of direct S3 calls.
- Django ORM instead of database-specific access spread through modules.

Environment configuration selects implementations at the settings boundary.
Feature modules must not branch on infrastructure selectors such as `CACHE_BACKEND` or `EMAIL_BACKEND`.

## Module Layout

Product features live under `modules/`.
Large Django modules can split models, views, admin registrations, and tests into packages while retaining Django's normal discovery rules.

Use one file per cohesive concept, not automatically one file per class.
Add abstraction only when multiple concrete use cases establish a stable boundary.

## Shared UI

`modules/core` owns the design system: `static/core/css/tokens.css` defines every value, `static/core/css/app.css` the components, and `templates/base.html` the page shell.
Feature templates extend `base.html` and reuse components rather than defining their own colors or sizes.
See [Design System](Design-System).

## Runtime Topology

Local host development runs Django directly with SQLite; PostgreSQL, Redis, and Mailpit run through Compose when you opt in with `make setup-docker`.
Local production simulation and production run Django with Gunicorn behind Nginx.

In production, PostgreSQL remains authoritative.
Redis cache entries are optional accelerators and must never be the only copy of application data.

## Related Pages

- [Quick Start](Quick-Start)
- [Configuration](Configuration)
- [Design System](Design-System)
- [Extending the Boilerplate](Extending-the-Boilerplate)
- [Deployment](Deployment)
- [Cache](Cache)
- [Email](Email)
