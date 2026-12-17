from django.db import models
from wagtail.admin.panels import FieldPanel
from wagtail.models import Page


class BulletinPage(Page):
    message = models.TextField()
    content_panels = Page.content_panels + [FieldPanel("message")]
    parent_page_types = ["wagtailcore.Page"]
    subpage_types = []
