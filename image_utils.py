from pathlib import Path
from uuid import uuid4
from io import BytesIO
import base64

from PIL import Image, ImageOps

import os
from PIL import Image
import uuid

COVER_FOLDER = "data/story_covers"

def save_cover_image(uploaded_file):
    if uploaded_file is None:
        return ""

    os.makedirs(COVER_FOLDER, exist_ok=True)

    ext = uploaded_file.name.split(".")[-1]
    file_name = f"{uuid.uuid4()}.{ext}"
    file_path = os.path.join(COVER_FOLDER, file_name)

    image = Image.open(uploaded_file)
    image.save(file_path)

    return file_path

# Image storage directory
IMAGE_DIR = (
    Path(__file__).resolve().parent
    / "data"
    / "character_images"
)

IMAGE_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# Validate and resize an uploaded image
def prepare_image(uploaded_file):

    if uploaded_file.size > 5 * 1024 * 1024:
        raise ValueError("Image must be smaller than 5 MB.")

    with Image.open(
        BytesIO(uploaded_file.getvalue())
    ) as image:

        if image.format not in ["JPEG", "PNG"]:
            raise ValueError("Only JPG and PNG are supported.")

        if image.width * image.height > 20000000:
            raise ValueError("Image resolution is too large.")

        image = ImageOps.exif_transpose(image)

        image = image.convert("RGB")

        image = ImageOps.fit(
            image,
            (400, 400)
        )

        return image


# Save character image
def save_character_image(uploaded_file):

    image = prepare_image(uploaded_file)

    filename = str(uuid4()) + ".jpg"

    image_path = IMAGE_DIR / filename

    image.save(
        image_path,
        format="JPEG",
        quality=90
    )

    return filename


# Find a saved image
def get_image_path(filename):

    if not filename:
        return None

    image_path = IMAGE_DIR / Path(filename).name

    if image_path.is_file():
        return image_path

    return None


# Delete a saved image
def delete_character_image(filename):

    image_path = get_image_path(filename)

    if image_path:
        image_path.unlink(missing_ok=True)


# Convert image to Base64 for the graph
def get_image_data_uri(filename):

    image_path = get_image_path(filename)

    if not image_path:
        return None

    encoded_image = base64.b64encode(
        image_path.read_bytes()
    ).decode("utf-8")

    return "data:image/jpeg;base64," + encoded_image
# Story cover image storage
COVER_DIR = (
    Path(__file__).resolve().parent
    / "data"
    / "story_covers"
)

COVER_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# Save story cover image
def save_cover_image(uploaded_file):

    if uploaded_file is None:
        return ""

    filename = str(uuid4()) + ".jpg"

    image_path = COVER_DIR / filename

    with Image.open(uploaded_file) as image:

        image = ImageOps.exif_transpose(image)

        image = image.convert("RGB")

        image = ImageOps.fit(
            image,
            (400, 600)
        )

        image.save(
            image_path,
            format="JPEG",
            quality=90
        )

    return str(Path("data") / "story_covers" / filename)
