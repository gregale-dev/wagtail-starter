from django.test import TestCase
from wagtail.models import Site
from .models import BulletinPage


class BulletinChecks(TestCase):
    def test_wagtail_renders_a_published_bulletin(self):
        home = Site.objects.get(is_default_site=True).root_page
        post = BulletinPage(title="West pier", slug="west-pier", message="Open on Sunday.")
        home.add_child(instance=post)
        post.save_revision().publish()
        self.assertContains(self.client.get("/"), "West pier")
        self.assertContains(self.client.get("/west-pier/"), "Open on Sunday.")
        self.assertEqual(self.client.get("/not-here/").status_code, 404)

    def test_private_editor(self):
        response = self.client.get("/admin/")
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith("/admin/login/"))

    def test_internal_health_probe(self):
        self.assertEqual(self.client.get("/healthz", HTTP_HOST="internal:8080").content, b"ok")
