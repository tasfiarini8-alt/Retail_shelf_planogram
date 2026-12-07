from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
REFERENCE_DIR = DATA_DIR / "reference_coffee"
TEST_IMAGE_DIR = DATA_DIR / "sample_test_images"
NEW_SKU_DIR = DATA_DIR / "new_skus"
ASSETS_DIR = PROJECT_ROOT / "assets"
RESULTS_DIR = PROJECT_ROOT / "results"

APP_TITLE = "Retail Shelf Planogram Compliance"

ORB_NFEATURES = 1500
IMAGE_SIZE = (400, 400)
LOWE_RATIO = 0.75
DEFAULT_THRESHOLD = 44

# Frozen local replay of notebook cell 39; see Research_Evaluation_Results/.
EXPERIMENT_RESULTS = {
    "Validation balanced accuracy": "91.67%",
    "Test accuracy": "88.33%",
    "Macro F1-score": "0.8478",
    "Decision threshold": "44",
}
