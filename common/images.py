"""Renditions of uploaded photos, generated on first use by django-imagekit."""

from imagekit.models import ImageSpecField
from PIL import Image
from pilkit.processors import ResizeToFill, ResizeToFit, Transpose

CARD_WIDTH = 640
LARGE_WIDTH = 1400
# Link-preview size recommended by Facebook/WhatsApp/LinkedIn.
OG_WIDTH, OG_HEIGHT = 1200, 630


class ToRGB:
    """WebP can't store CMYK or palette images (common in phone/scanner JPEGs and PNGs)."""

    def process(self, img):
        return img if img.mode in ("RGB", "RGBA") else img.convert("RGB")


class FlattenOnWhite:
    """JPEG has no transparency: put transparent images on a white background."""

    def process(self, img):
        if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
            rgba = img.convert("RGBA")
            background = Image.new("RGB", rgba.size, "white")
            background.paste(rgba, mask=rgba.getchannel("A"))
            return background
        return img.convert("RGB") if img.mode != "RGB" else img


def webp(source, width):
    """A WebP copy of `source`, at most `width` px wide, rotated upright from phone EXIF data."""
    return ImageSpecField(
        source=source,
        processors=[Transpose(), ToRGB(), ResizeToFit(width=width, upscale=False)],
        format="WEBP",
        options={"quality": 80},
    )


def og_image(source):
    """A 1200x630 JPEG of `source`, cropped to fill, for WhatsApp/Facebook link previews."""
    return ImageSpecField(
        source=source,
        processors=[Transpose(), FlattenOnWhite(), ResizeToFill(OG_WIDTH, OG_HEIGHT)],
        format="JPEG",
        options={"quality": 85},
    )
