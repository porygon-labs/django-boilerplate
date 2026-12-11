# Quick Start

This path runs Django on the host with live reload and SQLite. Docker is optional.

## Requirements

- Python 3.14
- `mise` or another Python version manager
- `uv`
- Docker Engine with Docker Compose v2 (only for `make setup-docker`)
- macOS, Linux, or Windows with WSL 2

## Start the Project

```sh
make dev
```

`make dev` runs `make setup`, which creates `.env` from `.env.example` when missing, installs Python and dependencies, and creates a SQLite database, then starts the server.
It needs no Docker and no edits: development defaults cover everything, and a random `SECRET_KEY` is generated into the gitignored `.secret_key` file.
Setup is safe to run again.

Want PostgreSQL, Redis, and a Mailpit inbox instead? Run `make setup-docker`, then set `DB_BACKEND=postgres` in `.env`.

On Windows, run these commands inside [WSL 2](https://learn.microsoft.com/windows/wsl/install).
The Makefile uses POSIX shell commands, so it does not run from PowerShell or `cmd`.
Without WSL, call the Django commands directly, for example `uv run python manage.py make_module shop.product`.

Open <http://127.0.0.1:8000/>.

Local services after `make setup-docker`:

| Service | Address | Purpose |
| --- | --- | --- |
| Django | <http://127.0.0.1:8000/> | Application development server |
| PostgreSQL | `127.0.0.1:5432` | Application database |
| Redis | `127.0.0.1:6379` | Shared cache |
| Mailpit | <http://localhost:8025> | Captured development email |
| Adminer | <http://localhost:8080> | Database browser |

## Create an Administrator

```sh
make superuser
```

Stop the local services with `make services-down`, and start them again with `make services`.

## Run Checks

```sh
make test
make check
```

## Look Around

- <http://127.0.0.1:8000/> is the admin.
- <http://127.0.0.1:8000/design/> shows the [Design System](Design-System) and the settings in effect.
- Email prints in the terminal running the server until you choose another backend.

Every setting and its default is listed in [Configuration](Configuration).

## Make It Yours

Starting a new app from this repository? In `.env`:

```dotenv
SITE_NAME="Acme Inventory"
BRAND_COLOR=emerald
```

`BRAND_COLOR` takes any Tailwind color name, a quoted hex color, or a hue.
For a complete look, save a theme from any Tailwind / shadcn/ui theme generator as `theme.css` in the project root.
The site, the admin, and email all follow it. See [Design System](Design-System).

## Next Step

Follow [Extending the Boilerplate](Extending-the-Boilerplate) to build and test a complete Django module.
