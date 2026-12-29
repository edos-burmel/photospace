import logging
import shutil
import tempfile
import zipfile
from io import BytesIO
from pathlib import Path

from django.core.files.base import ContentFile
from PIL import Image, ImageOps

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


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


def build_photos_zip(photos):
    tmp_file = tempfile.SpooledTemporaryFile(max_size=10 * 1024 * 1024, mode="w+b")

    try:
        with zipfile.ZipFile(tmp_file, "w", compression=zipfile.ZIP_STORED) as myzip:
            added = 0
            skipped = 0

            for photo in photos:
                if not photo.image.name:
                    skipped += 1
                    logger.warning(
                        "Skipping photo with empty image field: gallery_id=%s, photo_id=%s",
                        photo.gallery_id,
                        photo.pk,
                    )
                    continue

                ext = Path(photo.image.name).suffix.lower()
                if ext not in ALLOWED_EXTENSIONS:
                    skipped += 1
                    logger.warning(
                        "Skipping photo with disallowed extension: gallery_id=%s, photo_id=%s, ext=%s, name=%s",
                        photo.gallery_id,
                        photo.pk,
                        ext,
                        photo.image.name,
                    )
                    continue
                entry_name = f"photo-{added + 1:03d}{ext}"
                try:
                    with (
                        photo.image.open("rb") as src,
                        myzip.open(entry_name, mode="w") as dst,
                    ):
                        shutil.copyfileobj(src, dst)
                except FileNotFoundError:
                    skipped += 1
                    logger.warning(
                        "Skipping missing photo file: gallery_id=%s, photo_id=%s, name=%s",
                        photo.gallery_id,
                        photo.pk,
                        photo.image.name,
                    )
                    continue
                added += 1
    except Exception:
        tmp_file.close()
        raise

    tmp_file.seek(0)
    return (tmp_file, added, skipped)
