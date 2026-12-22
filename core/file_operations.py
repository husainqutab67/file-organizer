
import os
import hashlib
import shutil
from pathlib import Path
from PIL import Image


CATEGORIES = {
    "Images": [
        ".jpg", ".jpeg", ".png", ".webp",
        ".bmp", ".gif", ".tiff"
    ],
    "Videos": [
        ".mp4", ".mkv", ".mov", ".avi",
        ".webm", ".wmv"
    ],
    "Documents": [
        ".pdf", ".doc", ".docx", ".txt",
        ".xlsx", ".xls", ".ppt", ".pptx", ".csv"
    ],
    "Audio": [
        ".mp3", ".wav", ".aac", ".flac",
        ".ogg", ".m4a"
    ],
    "Archives": [
        ".zip", ".rar", ".7z", ".tar", ".gz"
    ],
    "Code": [
        ".py", ".js", ".html", ".css",
        ".java", ".cpp", ".c", ".php"
    ]
}


def get_category(file_path):

    extension = Path(file_path).suffix.lower()

    for category, extensions in CATEGORIES.items():

        if extension in extensions:
            return category

    return "Others"


def get_file_hash(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b""
        ):
            sha256.update(chunk)

    return sha256.hexdigest()


def get_available_path(folder, filename):

    folder = Path(folder)
    original = Path(filename)

    candidate = folder / original.name

    counter = 1

    while candidate.exists():

        candidate = folder / (
            f"{original.stem}_{counter}"
            f"{original.suffix}"
        )

        counter += 1

    return candidate


def convert_image_to_png(source, destination):

    with Image.open(source) as image:

        image.load()

        if image.mode in ("RGBA", "LA"):
            converted = image.convert("RGBA")
        elif "transparency" in image.info:
            converted = image.convert("RGBA")
        else:
            converted = image.convert("RGB")

        converted.save(
            destination,
            format="PNG",
            optimize=True
        )


def move_file(source, destination):

    source = Path(source)
    destination = Path(destination)

    if not source.is_file():
        raise FileNotFoundError(source)

    destination.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if destination.exists():
        raise FileExistsError(destination)

    shutil.move(
        str(source),
        str(destination)
    )

    return str(destination)
