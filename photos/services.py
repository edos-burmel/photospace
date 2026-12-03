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

    with Image.open(image_field) as image:
        image = ImageOps.exif_transpose(image)
        if image.mode != "RGB":
            image = image.convert("RGB")
        image.thumbnail(max_size, Image.Resampling.LANCZOS)

        buffer = BytesIO()
        image.save(buffer, format="JPEG", quality=85, optimize=True)
        buffer.seek(0)

        image_bytes = buffer.getvalue()
        return ContentFile(image_bytes, name="thumbnail.jpg")
