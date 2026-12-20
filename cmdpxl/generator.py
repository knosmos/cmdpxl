"""Start a new canvas from a trusted, optional image generator."""

from pathlib import Path
import subprocess
import sys

import cv2


def generate(script, size=32):
    source = Path(script)
    if not source.is_absolute() or not source.is_file():
        raise ValueError("Expected an absolute script path")
    data = subprocess.check_output(
        [sys.executable, "-I", str(source)], cwd=str(source.parent))
    result = data.decode("utf-8").strip()
    if not result:
        return None
    path = Path(result)
    if (not path.is_absolute() or path.parent != source.parent
            or path.is_symlink() or not path.is_file()
            or path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}):
        raise ValueError("Invalid generator result")
    image = cv2.imread(str(path))
    if image is None:
        raise ValueError("Cannot decode generated image")
    height, width = image.shape[:2]
    scale = min(1, size / max(width, height))
    if scale < 1:
        dims = (max(1, round(width * scale)), max(1, round(height * scale)))
        image = cv2.resize(image, dims, interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
