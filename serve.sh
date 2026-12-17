#!/bin/sh
set -eu
if [ -n "${CHECK_MEDIA:-}" ]; then
    python manage.py verify_media "$CHECK_MEDIA"
fi
exec gunicorn harbor.wsgi:application --bind "0.0.0.0:${PORT:-8080}" --workers 1 --threads 2
