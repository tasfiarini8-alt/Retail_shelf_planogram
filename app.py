from pathlib import Path
import streamlit as st
import pandas as pd

from config.settings import (
    APP_TITLE, REFERENCE_DIR, NEW_SKU_DIR, TEST_IMAGE_DIR,
    DEFAULT_THRESHOLD, EXPERIMENT_RESULTS, RESULTS_DIR
)
from src.orb_engine import ORBRecognizer
from src.planogram_checker import compare_planogram
from src.result_storage import save_image_match_result, save_planogram_result
from src.sku_storage import save_new_sku
from src.utils import decode_uploaded_image, image_to_rgb, ensure_project_folders

st.set_page_config(page_title=APP_TITLE, page_icon="🛒", layout="wide")
ensure_project_folders()

st.title("🛒 Retail Shelf Planogram Compliance")
st.caption("ORB-based SKU recognition, manual planogram sequence checking, and separate new-SKU image storage.")

with st.sidebar:
    st.header("Project settings")
    threshold = st.number_input(
        "Recognition threshold",
        min_value=0,
        max_value=500,
        value=int(DEFAULT_THRESHOLD),
        step=1,
        help="A best-match score below this value is classified as Unknown."
    )
    st.info(
        "Add your 54 Coffee reference images to "
        f"`{REFERENCE_DIR.as_posix()}`. The app does not download the dataset automatically."
    )

tab_recognition, tab_planogram, tab_new_sku, tab_results = st.tabs([
    "1. SKU Recognition & Top-5",
    "2. Planogram Compliance",
    "3. Save New SKU",
    "4. Experiment Results & Limitations",
])

with tab_recognition:
    st.subheader("Recognize a product image")
    st.write("Upload one product image. The app compares it with each image in the Coffee reference gallery using the notebook's improved ORB matching approach.")
    uploaded = st.file_uploader("Upload query image", type=["jpg", "jpeg", "png", "bmp"], key="query_image")
    if uploaded:
        query_bytes = uploaded.getvalue()
        query_image = decode_uploaded_image(query_bytes)
        if query_image is None:
            st.error("The uploaded file could not be read as an image.")
        else:
            left, right = st.columns([1, 2])
            with left:
                st.image(image_to_rgb(query_image), caption="Uploaded query image", use_container_width=True)
            recognizer = ORBRecognizer(REFERENCE_DIR, threshold=int(threshold))
            with right:
                if not REFERENCE_DIR.exists() or not any(REFERENCE_DIR.iterdir()):
                    st.warning("The Coffee reference folder is empty. Add reference images before running recognition.")
                else:
                    with st.spinner("Extracting ORB features and comparing images..."):
                        results = recognizer.rank_matches(query_image)
                    if not results:
                        st.warning("No usable ORB descriptors were found in the reference images or query image.")
                    else:
                        best = results[0]
                        if best["score"] >= int(threshold):
                            st.success(f"Prediction: Known Coffee — best match: {best['filename']} (score: {best['score']})")
                        else:
                            st.warning(f"Prediction: Unknown — best Coffee match: {best['filename']} (score: {best['score']})")
                        st.markdown("**Top-5 reference matches**")
                        top_df = pd.DataFrame(results[:5])[["rank", "filename", "score"]]
                        st.dataframe(top_df, hide_index=True, use_container_width=True)
                        st.caption("Scores are counts of good ORB descriptor matches after Lowe's ratio test. They are similarity scores, not probabilities.")
                        ground_truth_label = st.selectbox(
                            "Ground-truth label for evaluation (optional)",
                            ["Not recorded", "Known Coffee", "Unknown"],
                            help="If you know the true class, record it to calculate accuracy on labeled saved checks.",
                            key="image_match_ground_truth",
                        )
                        if st.button("Save image-matching result", type="secondary", key="save_image_match_result"):
                            try:
                                st.session_state["latest_image_match_record"] = save_image_match_result(
                                    query_bytes=query_bytes,
                                    query_filename=uploaded.name,
                                    best_match=best,
                                    top_matches=results,
                                    threshold=int(threshold),
                                    reference_count=len(results),
                                    results_dir=RESULTS_DIR,
                                    ground_truth_label=ground_truth_label,
                                )
                            except OSError as exc:
                                st.error(f"The recognition ran, but its result could not be saved: {exc}")
                            else:
                                st.success("Image-matching result and query image saved in `results/image_matching/`.")
    else:
        st.info("Upload a query image to begin. Reference images are read from `data/reference_coffee/`.")

    st.markdown("### Example image-matching outcomes")
    example_col1, example_col2 = st.columns(2)
    with example_col1:
        st.image(
            str(RESULTS_DIR / "image_matching" / "examples" / "known_coffee_correct_59.jpg"),
            caption="MATCHED · Known Coffee accepted · score 156 / threshold 44 · best reference 63.jpg",
            use_container_width=True,
        )
    with example_col2:
        st.image(
            str(RESULTS_DIR / "image_matching" / "examples" / "known_coffee_false_negative_82.jpg"),
            caption="MISMATCHED · Known Coffee rejected as Unknown · score 13 / threshold 44 · best reference 26.jpg",
            use_container_width=True,
        )

    latest_match = st.session_state.get("latest_image_match_record")
    if latest_match:
        st.caption(
            f"Latest saved image match: **{latest_match['outcome']}** · "
            f"{latest_match['query_filename']} → {latest_match['best_match']} "
            f"(score {latest_match['best_match_score']}, threshold {latest_match['threshold']})"
        )
        download_col1, download_col2 = st.columns(2)
        with download_col1:
            st.download_button(
                "Download latest match record (JSON)",
                data=latest_match["json_path"].read_bytes(),
                file_name=latest_match["json_path"].name,
                mime="application/json",
                key=f"download_image_match_json_{latest_match['run_id']}",
            )
        with download_col2:
            st.download_button(
                "Download all image matches (CSV)",
                data=latest_match["csv_path"].read_bytes(),
                file_name="image_matches.csv",
                mime="text/csv",
                key=f"download_image_matches_csv_{latest_match['run_id']}",
            )

    image_matches_csv = RESULTS_DIR / "image_matching" / "image_matches.csv"
    if image_matches_csv.exists():
        match_history = pd.read_csv(image_matches_csv)
        st.markdown("**Saved image-matching history**")
        st.dataframe(
            match_history[["timestamp_utc", "outcome", "query_filename", "predicted_label", "ground_truth_label", "is_correct", "best_match", "best_match_score", "threshold"]],
            hide_index=True,
            use_container_width=True,
        )
        labeled = match_history[match_history["ground_truth_label"].isin(["Known Coffee", "Unknown"])]
        if not labeled.empty:
            correct = labeled["is_correct"].astype(str).str.lower().eq("true")
            metric_col1, metric_col2 = st.columns(2)
            metric_col1.metric("Accuracy on labeled saved checks", f"{correct.mean():.1%}")
            metric_col2.metric("Labeled checks", str(len(labeled)))
            st.markdown("**Ground truth vs. prediction**")
            st.dataframe(
                pd.crosstab(labeled["ground_truth_label"], labeled["predicted_label"]),
                use_container_width=True,
            )
        st.download_button(
            "Download image-matching history (CSV)",
            data=image_matches_csv.read_bytes(),
            file_name="image_matches.csv",
            mime="text/csv",
            key="download_all_image_matches_history",
        )

with tab_planogram:
    st.subheader("Check product order against an expected planogram")
    st.warning("This feature compares manually entered product filename sequences. It does not detect products or their positions automatically from a shelf photograph.")
    st.info(f"Each check is saved to `{(RESULTS_DIR / 'planogram_checks.csv').relative_to(RESULTS_DIR.parent)}` with a detailed JSON record in `results/records/`.")
    col1, col2 = st.columns(2)
    with col1:
        expected_text = st.text_area(
            "Expected product sequence",
            value="46.jpg, 90.jpg, 9.jpg",
            help="Enter filenames from left to right, separated by commas or new lines."
        )
    with col2:
        actual_text = st.text_area(
            "Actual product sequence",
            value="46.jpg, 9.jpg, 90.jpg",
            help="Enter the observed filenames from left to right."
        )
    if st.button("Check planogram", type="primary"):
        result = compare_planogram(expected_text, actual_text)
        try:
            st.session_state["latest_planogram_record"] = save_planogram_result(result, RESULTS_DIR)
        except OSError as exc:
            st.error(f"The check ran, but its result could not be saved: {exc}")
            st.session_state.pop("latest_planogram_record", None)

    latest_record = st.session_state.get("latest_planogram_record")
    if latest_record:
        st.caption(
            f"Saved as `{latest_record['record_file']}` · "
            f"Run ID: `{latest_record['run_id']}` · UTC: `{latest_record['timestamp_utc']}`"
        )
        if latest_record["compliant"]:
            st.success("MATCHED — actual sequence matches the expected sequence.")
        else:
            st.error("MISMATCHED — actual sequence differs from the expected sequence.")
            st.markdown("**Position-wise differences (1-based positions)**")
            st.dataframe(pd.DataFrame(latest_record["differences"]), hide_index=True, use_container_width=True)
        st.write("**Expected:**", latest_record["expected"])
        st.write("**Actual:**", latest_record["actual"])
        download_col1, download_col2 = st.columns(2)
        with download_col1:
            st.download_button(
                "Download this result (JSON)",
                data=latest_record["json_path"].read_bytes(),
                file_name=latest_record["json_path"].name,
                mime="application/json",
                key=f"download_json_{latest_record['run_id']}",
            )
        with download_col2:
            st.download_button(
                "Download all results (CSV)",
                data=latest_record["csv_path"].read_bytes(),
                file_name="planogram_checks.csv",
                mime="text/csv",
                key=f"download_csv_{latest_record['run_id']}",
            )

    history_path = RESULTS_DIR / "planogram_checks.csv"
    if history_path.exists():
        history = pd.read_csv(history_path)
        st.markdown("**Saved check history**")
        st.dataframe(
            history[["timestamp_utc", "outcome", "expected_count", "actual_count", "record_file"]],
            hide_index=True,
            use_container_width=True,
        )

with tab_new_sku:
    st.subheader("Save an image as a new SKU")
    st.write("This saves the uploaded image into `data/new_skus/` as a separate file. It does not add the image to the active Coffee recognition gallery.")
    new_file = st.file_uploader("Choose a new SKU image", type=["jpg", "jpeg", "png", "bmp"], key="new_sku_image")
    sku_name = st.text_input("New SKU name", placeholder="e.g. New_Product")
    if st.button("Save new SKU", type="primary", disabled=(new_file is None or not sku_name.strip())):
        try:
            saved_path = save_new_sku(new_file.getvalue(), sku_name, NEW_SKU_DIR, new_file.name)
            st.success(f"Image saved successfully: `{saved_path.relative_to(Path.cwd())}`")
            st.image(new_file.getvalue(), caption="Saved new SKU image", use_container_width=True)
        except ValueError as exc:
            st.error(str(exc))
        except OSError as exc:
            st.error(f"Could not save the image: {exc}")

with tab_results:
    st.subheader("Frozen local ORB evaluation")
    st.caption("Local replay of notebook cell 39 using the frozen split manifest. Metrics summarize the held-out test split; the threshold was selected on validation data only.")
    metric_cols = st.columns(4)
    for col, (label, value) in zip(metric_cols, EXPERIMENT_RESULTS.items()):
        col.metric(label, value)

    st.markdown("**Confusion matrix**")
    st.write("Rows: actual classes; columns: predicted classes. Class order: Unknown Tea, Known Coffee.")
    st.dataframe(
        pd.DataFrame(
            [[41, 1], [6, 12]],
            index=["Actual Unknown Tea", "Actual Known Coffee"],
            columns=["Predicted Unknown", "Predicted Known Coffee"],
        ),
        use_container_width=True
    )

    st.markdown("**Current project scope and limitations**")
    st.markdown("""
    - Recognition uses ORB local features and Hamming-distance matching with Lowe's ratio test.
    - The current reference gallery is intended for Coffee images; Tea was used as the unknown class in the reported experiment.
    - Top-5 results rank individual reference images, not a broad multi-category product catalogue.
    - Planogram checking compares manually entered expected and actual filename sequences.
    - The application does not automatically detect products, draw bounding boxes, or read a shelf layout from a shelf photograph.
    - Saving a new SKU stores an image separately; it does not automatically update the recognition gallery.
    - The reported test accuracy comes from a small experimental split and should not be presented as guaranteed real-world retail performance.
    """)

st.divider()
st.caption("If the reference folder is empty, the rest of the application remains usable; SKU recognition becomes available after reference images are added.")
