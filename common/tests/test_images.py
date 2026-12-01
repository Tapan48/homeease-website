import io

from PIL import Image

from common.images import ToRGB


def test_to_rgb_converts_cmyk_and_keeps_rgb():
    cmyk = Image.new("CMYK", (2, 2))
    rgba = Image.new("RGBA", (2, 2))

    assert ToRGB().process(cmyk).mode == "RGB"
    assert ToRGB().process(rgba) is rgba


def test_cmyk_image_can_be_saved_as_webp_after_conversion():
    buffer = io.BytesIO()

    ToRGB().process(Image.new("CMYK", (2, 2))).save(buffer, format="WEBP")

    assert buffer.getvalue()
