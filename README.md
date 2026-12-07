# Retail Shelf Planogram Compliance

**An ORB-based open-set product-recognition prototype with a manual planogram checker.** This Python and Streamlit project compares a product image with Coffee reference images, flags unfamiliar images as Unknown, checks a manually entered shelf sequence, and stores new SKU images separately.

> This is a research prototype. It does not detect products or read a planogram from a shelf photograph.

## At a glance

| Item | Details |
|---|---|
| Known category | Coffee |
| Unknown category used in evaluation | Tea |
| Recognition method | ORB features, Hamming KNN matching, Lowe ratio test |
| Application reference gallery | 54 Coffee images in `data/reference_coffee/` |
| Demo queries | Four held-out Coffee and Tea images in `data/sample_test_images/` |
| Interface | Streamlit, runs locally |

## What the application does

- **Recognize a product image:** score the query against individual Coffee reference images and show the best five matches.
- **Reject unknown products:** classify a query below the recognition threshold as Unknown.
- **Check a planogram sequence:** compare manually entered expected and actual filename orders and show position mismatches.
- **Save a new SKU image:** store an upload separately; it does not automatically join the active reference gallery.

### Sample images

Upload these from `data/sample_test_images/` in the **SKU Recognition & Top-5** tab. They are held-out examples from the local cell 39 evaluation. The sample gallery includes correct predictions and errors so the demo shows both expected behavior and limitations.

| Sample | Ground truth | App prediction | ORB score at threshold 44 |
|---|---|---|---:|
| `known_coffee_correct_59.jpg` | Known Coffee | Known Coffee | 156 |
| `unknown_tea_correct_82.jpg` | Unknown Tea | Unknown Tea | 16 |
| `unknown_tea_false_positive_8.jpg` | Unknown Tea | Known Coffee (false positive) | 74 |
| `known_coffee_false_negative_82.jpg` | Known Coffee | Unknown Tea (false negative) | 13 |

<p>
  <img src="data/sample_test_images/known_coffee_correct_59.jpg" alt="Coffee test image classified as Known Coffee" width="210">
  <img src="data/sample_test_images/unknown_tea_correct_82.jpg" alt="Tea test image classified as Unknown Tea" width="210">
  <img src="data/sample_test_images/unknown_tea_false_positive_8.jpg" alt="Tea test image incorrectly classified as Known Coffee" width="210">
  <img src="data/sample_test_images/known_coffee_false_negative_82.jpg" alt="Coffee test image incorrectly classified as Unknown Tea" width="210">
</p>

The gallery, threshold (44), ORB features, Hamming matcher, and ratio test now match the frozen evaluation. The app converts uploaded color images to grayscale before resizing; the notebook decoded files directly as grayscale, so raw match counts can differ slightly even when predictions agree. Sample scores above are from the app pipeline. Scores count good matches; **they are not probabilities or confidence percentages**.

### Saved image-matching and planogram results

In **SKU Recognition & Top-5**, press **Save image-matching result** to record an accepted or rejected ORB match. The app appends a row to `results/image_matching/image_matches.csv`, writes the full Top-5 result and threshold to a JSON record, and copies the uploaded query image to `results/image_matching/queries/`. You can optionally enter the true label; the app then calculates accuracy and a confusion table from labeled saved checks. The tab shows recent history and offers CSV and JSON downloads. `MATCHED` means the score met the threshold; `MISMATCHED` means it was rejected as Unknown.

The `results/image_matching/examples/` folder contains ORB outputs for one included Coffee demo image accepted as Known Coffee and one Coffee demo image rejected as Unknown, with the query images and Top-5 records. These demonstrate both outcomes; do not add them as extra benchmark observations.

<table>
  <tr>
    <td><img src="results/image_matching/examples/known_coffee_correct_59.jpg" alt="Coffee image accepted as Known Coffee" width="260"></td>
    <td><img src="results/image_matching/examples/known_coffee_false_negative_82.jpg" alt="Coffee image rejected as Unknown" width="260"></td>
  </tr>
  <tr>
    <td><strong>MATCHED</strong>: Known Coffee, score 156 (threshold 44), best reference <code>63.jpg</code>.</td>
    <td><strong>MISMATCHED</strong>: Known Coffee rejected as Unknown, score 13, best reference <code>26.jpg</code>.</td>
  </tr>
</table>

Each press of **Check planogram** separately saves the expected/observed sequence comparison to `results/planogram_checks.csv` and a detailed JSON record. The illustrative files under `results/examples/` show planogram output formatting; they are not empirical measurements. See [results/README.md](results/README.md) for both result formats.

## Research evaluation

The latest local execution of the notebook's final evaluation cell (cell 39) used 54 reference Coffee images, 59 validation images, and 60 held-out test images. The exact split and hashes are recorded in the adjacent `Research_Evaluation_Results/` package.

| Test metric | Result |
|---|---:|
| Accuracy | **88.33%** |
| Macro precision | **0.8977** |
| Macro recall | **0.8214** |
| Macro F1 | **0.8478** |
| Weighted F1 | **0.8772** |
| Balanced accuracy | **0.8214** |
| ROC-AUC | **0.8333** |
| PR-AUC | **0.8236** |
| Average precision | **0.8192** |
| Validation-selected threshold | **44** (validation balanced accuracy **91.67%**) |

Confusion matrix, with rows and columns ordered `[Unknown Tea, Known Coffee]`:

| Actual \ Predicted | Unknown Tea | Known Coffee |
|---|---:|---:|
| Unknown Tea | 41 | 1 |
| Known Coffee | 6 | 12 |

These are from a fresh local execution using the notebook's split procedure and ORB scoring. The saved notebook output reports 90% test accuracy at threshold 35; it was not exactly reproduced because the original Colab split membership was not saved and `os.listdir()` ordering varies. The frozen local split is provided for reproducibility. The separate `Research_Evaluation_Results.zip` deliverable contains the full tables, curves, confidence intervals, threshold analysis, and scripts.

The Streamlit **Experiment Results & Limitations** tab displays the frozen local evaluation. The notebook's saved historical output (93.22% validation balanced accuracy and 90% test accuracy at threshold 35) is retained in the research report as a separate, unreproduced historical result. A supplementary 5-fold/4-fold nested threshold analysis over the combined validation and test query pool also selected 44 in every outer fold (pooled out-of-fold accuracy 91.60%, balanced accuracy 86.90%). Because it reuses those 119 queries, it is a threshold stability check rather than independent confirmation.

### Evaluation figures

These figures come from the frozen local test run. The separate research package includes the remaining figures and source tables.

![Test confusion matrix](assets/research_confusion_matrix.png)

![ROC curve](assets/research_roc_curve.png)

![Precision-recall curve](assets/research_precision_recall_curve.png)

### ORB configuration

- ORB feature count: 1,500
- Input: grayscale, resized to 400 Ã— 400
- Matcher: Brute-force Hamming, KNN `k=2`, `crossCheck=False`
- Lowe ratio test: `m.distance < 0.75 Ã— n.distance`
- Score: maximum number of good matches against a Coffee reference image
- Missing descriptors: score 0
- Application default threshold: 44 good matches
- Local research threshold: 44, selected using validation data only

The ORB feature extraction and matching method in the application is unchanged. The research result is a small two-category product-image evaluation; it does not establish general retail performance.

## Run locally

Use Python 3.10 or newer. From this folder in PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Open the local Streamlit URL shown in the terminal (usually `http://localhost:8501`). The 54 Coffee reference images and sample queries are included in this project folder.

## Project layout

```text
app.py                         Streamlit application
config/settings.py             Paths and ORB/application defaults
src/orb_engine.py              ORB ranking and open-set recognition
src/planogram_checker.py       Manual sequence comparison
src/sku_storage.py             Separate new-SKU image storage
data/reference_coffee/         Active application reference gallery
data/sample_test_images/       Held-out demo queries, with expected labels
data/new_skus/                 Saved uploads; not active references
results/                       Saved image matches, planogram checks, and examples
notebooks/                     Notebook note; source notebook is separate
```

## Scope and limitations

- The unknown class is Tea; this does not test broad open-set recognition across many unknown categories.
- Test support is small (42 Tea and 18 Coffee images), so scores have substantial uncertainty.
- ORB matching is sensitive to viewpoint, lighting, blur, occlusion, and packaging changes.
- Top-5 ranks reference images; no same-SKU multi-view labels were available for Top-5 retrieval accuracy or mAP.
- Planogram checking compares manually entered sequences. There is no automatic shelf detection, product counting, bounding-box localization, or image-based planogram parsing.
- The primary benchmark is a small frozen local split; nested cross-validation is included as a supplementary threshold stability analysis, not a replacement for broader external testing.

## Dataset note

The included sample and reference images come from the GroZi grocery-products dataset. Its archive README says the dataset is for academic research, prohibits commercial use, and notes that the images are copyrighted by their respective owners. Do not treat this project bundle as a license for other uses.

