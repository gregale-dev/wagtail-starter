#!/bin/sh
set -eu
export LOCAL_DEMO=1 DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,testserver
export DJANGO_SECRET_KEY="${DJANGO_SECRET_KEY:-$(python -c 'import secrets; print(secrets.token_urlsafe(48))')}"
exec python manage.py "$@"
