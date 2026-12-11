# Configuration

A fresh clone runs without editing `app/settings.py` or `.env`.
Every setting reads from the environment and has a development default, so configuration is only needed to change behavior or to deploy.

## How Values Are Read

1. Real environment variables win.
2. Then `.env` in the project root, or the file named by `DJANGO_ENV_FILE`.
3. Then the default in `app/settings.py`.

`make setup` copies `.env.example` to `.env` when it is missing.
Running `manage.py` in a terminal does the same on a fresh clone; containers and CI, which pass settings through the environment, are never affected.

## Development Defaults

| What | Default | Why it needs no setup |
| --- | --- | --- |
| Database | SQLite at `db.sqlite3` | No server to install |
| `SECRET_KEY` | Generated once into `.secret_key` | Random, gitignored, survives restarts |
| Email | `console` | Messages print in the terminal running `make run` |
| Cache | `dummy` | Nothing to run |
| Storage | Local `media/` folder | Nothing to run |
| Debug toolbar | On when `DEBUG=True` and the `dev` dependency group is installed | Skipped cleanly without it |

## Production Safety

With `DEBUG=False`:

- Django refuses to start without `SECRET_KEY`, and prints the command that generates one.
- HTTPS redirects, secure cookies, and HSTS turn on.
- `/design/` returns 404.

Run `make deploy-check` before deploying.

## Reference

### Core

| Variable | Default | Notes |
| --- | --- | --- |
| `DEBUG` | `False` | `.env.example` sets `True` for development |
| `SECRET_KEY` | empty | Required when `DEBUG=False` |
| `SITE_NAME` | `Django Boilerplate` | Admin titles, page titles, the collar |
| `THEME_FILE` | `theme.css` | Tailwind / shadcn/ui theme (`:root` and `.dark` variables), relative to the project root. Optional; the default theme fills the gaps. See [Design System](design-system.md) |
| `BRAND_COLOR` | empty | Primary color only: a Tailwind color name (`emerald`), a quoted hex color (`"#16a34a"`), or an OKLCH hue (`237`). Empty uses the theme's |
| `THEME_FONT_URL` | empty | Stylesheet URL for web fonts the theme names, such as a Google Fonts URL |
| `SITE_URL` | `http://127.0.0.1:8000` | Absolute links in email |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated |
| `CSRF_TRUSTED_ORIGINS` | empty | Comma-separated, with scheme |
| `TIME_ZONE` | `UTC` | |
| `ADMIN_EMAIL` | empty | Receives error reports when `DEBUG=False` |

### Database

| Variable | Default | Notes |
| --- | --- | --- |
| `DB_BACKEND` | `sqlite`, or `postgres` when `POSTGRES_DB_NAME` is set | `sqlite` or `postgres` |
| `SQLITE_PATH` | `db.sqlite3` | Relative to the project root |
| `POSTGRES_DB_NAME` | empty | Required for `postgres` |
| `POSTGRES_USER` | `postgres` | |
| `POSTGRES_PASSWORD` | empty | |
| `POSTGRES_HOST` | `127.0.0.1` | Compose sets `db` for the `web` container |
| `POSTGRES_PORT` | `5432` | |

Existing `.env` files that set `POSTGRES_DB_NAME` but not `DB_BACKEND` keep using PostgreSQL.

### Email

See [Email](email.md).

| Variable | Default |
| --- | --- |
| `EMAIL_BACKEND` | `console` (`console`, `dummy`, or `smtp`) |
| `EMAIL_HOST`, `EMAIL_PORT` | `localhost`, `1025` |
| `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | empty |
| `EMAIL_USE_TLS`, `EMAIL_USE_SSL` | `False` (not both) |
| `DEFAULT_FROM_EMAIL` | `webmaster@localhost` |

### Cache

See [Cache](cache.md).

| Variable | Default |
| --- | --- |
| `CACHE_BACKEND` | `dummy` (`dummy`, `locmem`, or `redis`) |
| `CACHE_URL` | empty; required for `redis` |

### Storage

| Variable | Default | Notes |
| --- | --- | --- |
| `STORAGE_PROVIDER` | `local` | `local` or `s3` |
| `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_STORAGE_BUCKET_NAME` | empty | Required for `s3` |
| `AWS_S3_ENDPOINT_URL` | empty | Blank for AWS; set for R2 or MinIO |

### Docker Compose Production

| Variable | Notes |
| --- | --- |
| `DOMAIN` | Used by the Nginx template |
| `TLS_CERT_DIR` | Directory holding the certificate and key |

## Add a Setting

1. Add it to `environ.Env(...)` in `app/settings.py` with a type and a development default.
2. Add it to `.env.example` with a comment.
3. Add it to the table above.
4. If it has no safe default in production, raise `ImproperlyConfigured` when `DEBUG=False` and it is missing, as `SECRET_KEY` does.
