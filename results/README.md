# Saved App Results

This folder stores two kinds of outputs: ORB image-matching checks and manual planogram sequence checks.

## ORB image-matching outputs

After uploading a query in **SKU Recognition & Top-5**, press **Save image-matching result**. The app stores:

- `image_matching/image_matches.csv`: append-only summary with verdict, predicted label, optional ground-truth label and correctness, threshold, best reference match and score, Top-5 matches, timestamp, and file paths.
- `image_matching/records/image_match_<run-id>.json`: complete details for each run.
- `image_matching/queries/`: a copy of the uploaded query image linked to its JSON record.
- `image_matching/examples/`: actual ORB outputs for two included demo queries, one accepted and one rejected. They demonstrate output format; they are not additional benchmark samples.

The app displays saved history and provides downloads for the CSV and latest JSON record. `MATCHED` means the best ORB score met the threshold and was accepted as Known Coffee. `MISMATCHED` means the score was below threshold and the image was rejected as Unknown. You may optionally record the true label (`Known Coffee` or `Unknown`) before saving. The app reports accuracy and a ground-truth/prediction table for labeled saved checks; unlabeled checks are excluded from accuracy.

## Planogram sequence-check outputs

Every time **Check planogram** is pressed, the app stores:

- `planogram_checks.csv`: append-only summary for Excel and reports.
- `records/planogram_check_<run-id>.json`: expected and observed sequences, status, timestamp, and position-wise differences.
- `examples/`: illustrative matched and mismatched sequence examples. These are format examples, not measured experiment results.

Run the Streamlit app locally and enter the images/sequences you want to evaluate. Each saved check is stored on the machine running Streamlit. Keep the generated CSV and linked query images with your report materials.
