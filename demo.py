"""Локальный запуск планировщика на временной демонстрационной базе."""

import argparse
import os
import secrets
from pathlib import Path
from tempfile import TemporaryDirectory

import django
from django.conf import settings
from django.core.management import call_command


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000, help="Локальный порт (по умолчанию 8000)")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("Номер порта должен быть от 1 до 65535.")

    os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"
    with TemporaryDirectory(prefix="polytech-demo-") as directory:
        settings.DATABASES = {
            "default": {
                "ENGINE": "django.db.backends.sqlite3",
                "NAME": Path(directory) / "demo.sqlite3",
            }
        }
        settings.DEBUG = True
        settings.ALLOWED_HOSTS = ["127.0.0.1"]
        settings.SECRET_KEY = secrets.token_urlsafe(32)
        django.setup()

        from django.contrib.auth import get_user_model
        from django.db import connections

        from planner.scheduler import run_distribution

        try:
            call_command("migrate", interactive=False, verbosity=0)
            call_command("seed_demo")
            run_distribution()
            password = secrets.token_urlsafe(12)
            get_user_model().objects.create_user("demo", password=password, is_staff=True)

            url = f"http://127.0.0.1:{args.port}"
            print(f"Форма заявки: {url}/")
            print(f"Вход для сотрудника: {url}/staff/login/")
            print(f"Логин: demo   Пароль: {password}", flush=True)
            call_command("runserver", f"127.0.0.1:{args.port}", use_reloader=False)
        except KeyboardInterrupt:
            pass
        finally:
            connections.close_all()


if __name__ == "__main__":
    main()
