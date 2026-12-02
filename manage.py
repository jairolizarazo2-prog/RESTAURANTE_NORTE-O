#!/usr/bin/env python
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
BACKEND_DIR = BASE_DIR / 'backend'

sys.path.insert(0, str(BACKEND_DIR))

def main():
    os.environ.setdefault(
        'DJANGO_SETTINGS_MODULE',
        'config.settings'
    )

    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "No se pudo importar Django. Verifica el entorno virtual."
        ) from exc

    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()