from io import BytesIO

from django.core.files.base import ContentFile
from PIL import Image, ImageOps


def generate_thumbnail(image_field, max_size=(600, 600)):
    """
    Generate a thumbnail for the given image field.

    :param image_field: The image field to generate a thumbnail for.
    :param max_size: A tuple specifying the maximum width and height of the thumbnail.
    :return: A ContentFile containing the thumbnail image.
    """

    if hasattr(image_field, "seek"):
        image_field.seek(0)

    try:
        with Image.open(image_field) as image:
            image = ImageOps.exif_transpose(image)
            if image.mode in ("RGBA", "LA") or (
                image.mode == "P" and "transparency" in image.info
            ):
                image = image.convert("RGBA")
                background = Image.new("RGB", image.size, (255, 255, 255))
                background.paste(image, mask=image.getchannel("A"))
                image = background
            elif image.mode != "RGB":
                image = image.convert("RGB")
            image.thumbnail(max_size, Image.Resampling.LANCZOS)

            buffer = BytesIO()
            image.save(buffer, format="JPEG", quality=85, optimize=True)

            image_bytes = buffer.getvalue()
            return ContentFile(image_bytes, name="thumbnail.jpg")

    finally:
        if hasattr(image_field, "seek"):
            image_field.seek(0)
