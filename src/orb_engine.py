from pathlib import Path
from typing import Any
import cv2
import numpy as np

from config.settings import ORB_NFEATURES, IMAGE_SIZE, LOWE_RATIO, DEFAULT_THRESHOLD


class ORBRecognizer:
    """Image-to-reference ORB matcher following the notebook's improved pipeline."""

    def __init__(self, reference_dir: Path, threshold: int = DEFAULT_THRESHOLD):
        self.reference_dir = Path(reference_dir)
        self.threshold = int(threshold)
        self.orb = cv2.ORB_create(nfeatures=ORB_NFEATURES)
        self.matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)

    @staticmethod
    def _prepare_gray(image: np.ndarray) -> np.ndarray:
        if image is None:
            raise ValueError("Input image is empty or could not be decoded.")
        if image.ndim == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        elif image.ndim == 2:
            gray = image
        else:
            raise ValueError("Unsupported image shape.")
        return cv2.resize(gray, IMAGE_SIZE)

    def _descriptors(self, image: np.ndarray):
        gray = self._prepare_gray(image)
        _keypoints, descriptors = self.orb.detectAndCompute(gray, None)
        return descriptors

    def _score(self, query_descriptors, reference_descriptors) -> int:
        if query_descriptors is None or reference_descriptors is None:
            return 0
        if len(query_descriptors) == 0 or len(reference_descriptors) == 0:
            return 0
        pairs = self.matcher.knnMatch(query_descriptors, reference_descriptors, k=2)
        good_matches = [
            match for pair in pairs
            if len(pair) == 2
            for match, second in [pair]
            if match.distance < LOWE_RATIO * second.distance
        ]
        return len(good_matches)

    def rank_matches(self, query_image: np.ndarray) -> list[dict[str, Any]]:
        if not self.reference_dir.exists():
            return []

        query_descriptors = self._descriptors(query_image)
        results = []
        image_extensions = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}

        for image_path in sorted(self.reference_dir.iterdir()):
            if not image_path.is_file() or image_path.suffix.lower() not in image_extensions:
                continue
            reference_image = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
            if reference_image is None:
                continue
            reference_descriptors = self._descriptors(reference_image)
            score = self._score(query_descriptors, reference_descriptors)
            results.append({"filename": image_path.name, "score": int(score)})

        results.sort(key=lambda item: (-item["score"], item["filename"].lower()))
        for index, item in enumerate(results, start=1):
            item["rank"] = index
        return results

    def predict(self, query_image: np.ndarray) -> dict[str, Any]:
        ranked = self.rank_matches(query_image)
        if not ranked:
            return {"label": "Unknown", "best_match": None, "score": 0, "top5": []}
        best = ranked[0]
        label = "Known Coffee" if best["score"] >= self.threshold else "Unknown"
        return {
            "label": label,
            "best_match": best["filename"],
            "score": best["score"],
            "top5": ranked[:5],
        }
