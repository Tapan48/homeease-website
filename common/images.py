"""WebP renditions of uploaded photos, generated on first use by django-imagekit."""

from imagekit.models import ImageSpecField
from pilkit.processors import ResizeToFit, Transpose

CARD_WIDTH = 640
LARGE_WIDTH = 1400


class ToRGB:
    """WebP can't store CMYK or palette images (common in phone/scanner JPEGs and PNGs)."""

    def process(self, img):
        return img if img.mode in ("RGB", "RGBA") else img.convert("RGB")


def webp(source, width):
    """A WebP copy of `source`, at most `width` px wide, rotated upright from phone EXIF data."""
    return ImageSpecField(
        source=source,
        processors=[Transpose(), ToRGB(), ResizeToFit(width=width, upscale=False)],
        format="WEBP",
        options={"quality": 80},
    )
