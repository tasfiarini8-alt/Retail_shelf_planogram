# Retail Shelf Planogram Compliance with ORB-Based SKU Recognition

A local Windows Streamlit application based on the improved ORB workflow from the project notebook.

## Features

1. **SKU Recognition & Top-5** — compares an uploaded query image against individual Coffee reference images using ORB descriptors, Hamming-distance KNN matching, and Lowe's ratio test.
2. **Planogram Compliance** — compares manually entered expected and actual filename sequences and reports position-wise mismatches.
3. **Save New SKU** — saves an uploaded image separately in `data/new_skus/`.
4. **Experiment Results & Limitations** — displays the notebook-reported metrics and the current system limitations.

## Important: add the dataset images

The ZIP contains the project code and empty data folders, not the GroZi image dataset.

Copy the 54 Coffee reference images used by the notebook into:

```text
data/reference_coffee/
```

You can also put optional sample images into:

```text
data/sample_test_images/
```

The application will show a helpful message if the reference folder is empty.

This bundle includes Coffee training images 1–54, selected in numeric order from `Training/Food/Coffee`. The original notebook was not included with the project, so this selection cannot be confirmed as the exact 54-image list used for its reported experiment. Do not mix validation/test images into the reference gallery when evaluating the model.

## Windows setup

Install Python 3.10 or newer. Open PowerShell in this project folder and run:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks activation, run this once in that PowerShell window:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

The app should open in your browser, usually at `http://localhost:8501`.

## Project structure

```text
Retail_Planogram_Project/
├── app.py
├── requirements.txt
├── README.md
├── .streamlit/
│   └── config.toml
├── config/
│   ├── __init__.py
│   └── settings.py
├── src/
│   ├── __init__.py
│   ├── orb_engine.py
│   ├── planogram_checker.py
│   ├── sku_storage.py
│   └── utils.py
├── notebooks/
│   └── README.md
├── data/
│   ├── reference_coffee/
│   ├── sample_test_images/
│   └── new_skus/
└── assets/
```

## ORB configuration

- ORB feature count: 1500
- Image resize: 400 × 400
- Lowe's ratio: 0.75
- Default decision threshold: 35 good matches

The recognition score is a count of good descriptor matches. It is **not** a calibrated probability or confidence percentage.

## Notebook-reported experiment results

- Reference Coffee images: 54
- Validation images: 59
- Test images: 60
- Validation balanced accuracy: 93.22%
- Test accuracy: 90.00%
- Macro F1-score: 0.88
- Confusion matrix: `[[40, 2], [4, 14]]` with class order `[Unknown Tea, Known Coffee]`

These values are copied from the inspected notebook output and are presented as notebook-reported results. They are not independently reproduced by the Streamlit app. The app's Top-5 ranking is an application feature that computes per-reference-image scores; it is not a separate metric reported by the notebook.

## Scope and limitations

- This prototype recognizes Coffee-like known images against an unknown Tea class as in the notebook experiment.
- Planogram compliance is a manual sequence comparison, not automatic shelf-image understanding.
- No object detection, bounding-box localization, or automatic product counting is implemented.
- New SKU images are stored separately and do not automatically become active reference images.
- The small experimental dataset and test split do not establish production-level performance.

## Original notebook

Place an unchanged copy of the original Colab notebook in `notebooks/` if you want it bundled with this local project. The notebook is intentionally not recreated or modified by this application scaffold.
