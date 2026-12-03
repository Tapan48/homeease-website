import io

from PIL import Image

from common.images import FlattenOnWhite, ToRGB


def test_to_rgb_converts_cmyk_and_keeps_rgb():
    cmyk = Image.new("CMYK", (2, 2))
    rgba = Image.new("RGBA", (2, 2))

    assert ToRGB().process(cmyk).mode == "RGB"
    assert ToRGB().process(rgba) is rgba


def test_cmyk_image_can_be_saved_as_webp_after_conversion():
    buffer = io.BytesIO()

    ToRGB().process(Image.new("CMYK", (2, 2))).save(buffer, format="WEBP")

    assert buffer.getvalue()


def test_flatten_on_white_removes_transparency():
    transparent = Image.new("RGBA", (2, 2), (0, 0, 0, 0))

    flat = FlattenOnWhite().process(transparent)

    assert flat.mode == "RGB"
    assert flat.getpixel((0, 0)) == (255, 255, 255)


def test_flatten_on_white_handles_palette_grey_and_rgb():
    palette = Image.new("P", (2, 2))
    palette.info["transparency"] = 0
    grey = Image.new("L", (2, 2), 128)
    rgb = Image.new("RGB", (2, 2))

    assert FlattenOnWhite().process(palette).mode == "RGB"
    assert FlattenOnWhite().process(grey).mode == "RGB"
    assert FlattenOnWhite().process(rgb) is rgb
