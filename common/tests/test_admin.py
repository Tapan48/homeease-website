from django.contrib import admin
from django.db import models
from unfold.widgets import UnfoldAdminTextInputWidget, UnfoldAdminURLInputWidget

from apps.catalog.models import Product
from common.admin import BaseModelAdmin, thumbnail


def test_registered_admin_keeps_unfold_widgets_and_assumes_https():
    overrides = admin.site._registry[Product].formfield_overrides

    assert overrides[models.URLField]["widget"] is UnfoldAdminURLInputWidget
    assert overrides[models.URLField]["assume_scheme"] == "https"
    assert overrides[models.CharField]["widget"] is UnfoldAdminTextInputWidget


def test_base_admin_warns_about_unsaved_changes():
    assert BaseModelAdmin.warn_unsaved_form is True


def test_thumbnail_without_image():
    assert thumbnail(None) == "—"
