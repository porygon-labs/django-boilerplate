#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import shutil
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def ensure_env_file():
    """On a fresh clone, create .env from .env.example so the first command just works.

    Only runs in an interactive terminal with no explicit configuration, so containers
    and CI, which pass settings through the environment, are never affected.
    """
    env_file = BASE_DIR / ".env"
    example = BASE_DIR / ".env.example"
    if env_file.exists() or not example.exists():
        return
    if "DJANGO_ENV_FILE" in os.environ or "DEBUG" in os.environ or not sys.stdout.isatty():
        return
    shutil.copyfile(example, env_file)
    print("Created .env from .env.example with development defaults.", file=sys.stderr)


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
    ensure_env_file()
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
