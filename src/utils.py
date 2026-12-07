from pathlib import Path
import cv2
import numpy as np

from config.settings import DATA_DIR, REFERENCE_DIR, TEST_IMAGE_DIR, NEW_SKU_DIR, ASSETS_DIR, RESULTS_DIR


def ensure_project_folders() -> None:
    for folder in (DATA_DIR, REFERENCE_DIR, TEST_IMAGE_DIR, NEW_SKU_DIR, ASSETS_DIR, RESULTS_DIR):
        folder.mkdir(parents=True, exist_ok=True)


def decode_uploaded_image(image_bytes: bytes):
    array = np.frombuffer(image_bytes, dtype=np.uint8)
    return cv2.imdecode(array, cv2.IMREAD_COLOR)


def image_to_rgb(image: np.ndarray) -> np.ndarray:
    if image.ndim == 2:
        return cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
