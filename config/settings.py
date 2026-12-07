from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
REFERENCE_DIR = DATA_DIR / "reference_coffee"
TEST_IMAGE_DIR = DATA_DIR / "sample_test_images"
NEW_SKU_DIR = DATA_DIR / "new_skus"
ASSETS_DIR = PROJECT_ROOT / "assets"

APP_TITLE = "Retail Shelf Planogram Compliance"

ORB_NFEATURES = 1500
IMAGE_SIZE = (400, 400)
LOWE_RATIO = 0.75
DEFAULT_THRESHOLD = 35

# These are reported outputs from the inspected notebook, not app-recomputed metrics.
EXPERIMENT_RESULTS = {
    "Validation balanced accuracy": "93.22%",
    "Test accuracy": "90.00%",
    "Macro F1-score": "0.88",
    "Decision threshold": "35",
}
