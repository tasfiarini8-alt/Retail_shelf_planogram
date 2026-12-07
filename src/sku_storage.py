from pathlib import Path
import re
import cv2
import numpy as np


def save_new_sku(image_bytes: bytes, sku_name: str, destination_dir: Path, original_filename: str = "") -> Path:
    name = re.sub(r"[^A-Za-z0-9_-]+", "_", sku_name.strip()).strip("_")
    if not name:
        raise ValueError("Please enter a valid SKU name.")
    image_array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(image_array, cv2.IMREAD_UNCHANGED)
    if image is None:
        raise ValueError("The uploaded file is not a valid supported image.")

    suffix = Path(original_filename).suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png", ".bmp"}:
        suffix = ".jpg"

    destination_dir = Path(destination_dir)
    destination_dir.mkdir(parents=True, exist_ok=True)
    output_path = destination_dir / f"{name}{suffix}"

    counter = 1
    while output_path.exists():
        output_path = destination_dir / f"{name}_{counter}{suffix}"
        counter += 1

    success = cv2.imwrite(str(output_path), image)
    if not success:
        raise OSError("OpenCV could not write the uploaded image.")
    return output_path
