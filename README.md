# Harbor bulletin · Wagtail on Gregale

A small Wagtail 8 site with editable bulletin pages. Gunicorn serves Django, WhiteNoise serves the editor assets, PostgreSQL stores the pages and a private S3-compatible bucket holds uploaded files. Keep the deployed app private.

[Setup guide](https://gregale.dev/articles/deploy-wagtail-on-gregale)

## Local editing

Use Python 3.13. The helper selects local SQLite and filesystem storage. For a local editor session, keep one generated secret in the current shell.

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements.txt
export DJANGO_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(50))')"
./local.sh migrate --noinput
./local.sh collectstatic --noinput
./local.sh test harbor
./local.sh createsuperuser
./local.sh runserver 127.0.0.1:8000
```

Sign in at `http://127.0.0.1:8000/admin/`, add a Bulletin page under the homepage and publish it. Refresh the homepage to see the link. Local uploads and users stay local.

## Deploy a private test site

This requires Gregale capacity for an app, a new managed PostgreSQL database and a private bucket. Check [plan limits](https://gregale.dev/docs/plans) first. Install the Gregale CLI, sign in and review the commands before provisioning anything.

```sh
APP=bulletin-$(date +%s)
BUCKET=$APP-media
gregale deploy --name "$APP" --require-authn --create-only
gregale add postgres --app "$APP" --class development --scale-to-zero --with-migrations
gregale add bucket "$BUCKET" --app "$APP" --prefix MEDIA
{
  python -c 'import secrets; print("DJANGO_SECRET_KEY=" + secrets.token_urlsafe(50))'
  echo "DJANGO_ALLOWED_HOSTS=$APP.gregale.app"
  echo "CHECK_MEDIA=write"
} | gregale env set --app "$APP" --from-stdin
gregale deploy --name "$APP" --source=worktree --require-authn --rollout immediate --wait --timeout 10m
```

The release task runs migrations with the migration binding. The web process uses the pooled application connection. Keep `LOCAL_DEMO` unset in the hosted app. App authentication protects every route, including the editor. No editor account is provisioned on the hosted app. Plan access and provision staff accounts separately before using this for a team.

## Verify media across releases

Use only on an empty test site. In write mode, the startup check stores one small GIF through Wagtail if it does not exist. Read mode needs that database row and exactly the original bytes in storage. It also checks the homepage, editor redirect and stylesheet before Gunicorn starts.

```sh
gregale env set --app "$APP" CHECK_MEDIA=read
# Make a harmless content change in harbor/templates/wagtailcore/page.html.
gregale deploy --name "$APP" --source=worktree --require-authn --rollout immediate --wait --timeout 10m
```

Use `gregale bucket list "$APP"` and `gregale bucket objects list "$APP" BUCKET_ID` to compare the object before and after. Remove `CHECK_MEDIA` from ongoing deployments with `gregale env unset --app "$APP" CHECK_MEDIA`. Keep `DJANGO_SECRET_KEY` stable.

After a disposable trial, identify your own test resources. Remove the sample object, empty bucket, test app with its bindings and new database. The app, database and bucket have separate lifecycles.
