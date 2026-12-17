"""Check Wagtail's database and storage on a disposable installation."""
import base64
import hashlib
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.test import Client
from wagtail.images import get_image_model

# A synthetic one-pixel GIF. The comparison below reads back the original file.
SAMPLE = base64.b64decode("R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw==")
TITLE = "Harbor media persistence check"


class Command(BaseCommand):
    help = "Store a tiny image once, then verify it without writing."

    def add_arguments(self, parser):
        parser.add_argument("mode", choices=["write", "read"])

    def handle(self, *args, **options):
        client = Client(HTTP_HOST=settings.ALLOWED_HOSTS[0])
        if b"Harbor bulletin" not in client.get("/").content:
            raise CommandError("The Wagtail home page did not render")
        if client.get("/admin/").status_code != 302:
            raise CommandError("Expected a redirect to the editor login")

        css = client.get("/static/wagtailadmin/css/core.css")
        try:
            if css.status_code != 200 or not css["Content-Type"].startswith("text/css"):
                raise CommandError("The admin stylesheet was not served")
        finally:
            css.close()

        image_model = get_image_model()
        record = image_model.objects.filter(title=TITLE).first()
        if record is None and options["mode"] == "write":
            record = image_model.objects.create(
                title=TITLE,
                file=ContentFile(SAMPLE, name="harbor-check.gif"),
            )
        if record is None:
            raise CommandError("No saved image. Run the write check on a new test site first.")
        with record.file.open("rb") as obj:
            data = obj.read(len(SAMPLE) + 1)
        if data != SAMPLE:
            raise CommandError("The saved image bytes differ")
        self.stdout.write(f"Verified media {options['mode']} id={record.pk} sha256={hashlib.sha256(data).hexdigest()}")
