"""Project-wide test fixtures."""

import io

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image


@pytest.fixture(autouse=True)
def _media_in_tmp(settings, tmp_path):
    """Keep uploaded test files out of the repo's media/ folder."""
    settings.MEDIA_ROOT = tmp_path / "media"


@pytest.fixture
def image_file():
    """make(name) -> a tiny valid PNG upload."""

    def make(name="photo.png"):
        buffer = io.BytesIO()
        Image.new("RGB", (4, 4), "teal").save(buffer, format="PNG")
        return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")

    return make


@pytest.fixture
def admin_client_logged_in(client, django_user_model):
    user = django_user_model.objects.create_superuser("admin", "admin@example.com", "pass12345")
    client.force_login(user)
    return client


@pytest.fixture(autouse=True)
def _reset_rate_limits():
    """Each test starts with a fresh enquiry rate-limit counter."""
    from django.core.cache import caches

    caches["ratelimit"].clear()
