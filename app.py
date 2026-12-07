from pathlib import Path
import streamlit as st
import pandas as pd

from config.settings import (
    APP_TITLE, REFERENCE_DIR, NEW_SKU_DIR, TEST_IMAGE_DIR,
    DEFAULT_THRESHOLD, EXPERIMENT_RESULTS
)
from src.orb_engine import ORBRecognizer
from src.planogram_checker import compare_planogram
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
    else:
        st.info("Upload a query image to begin. Reference images are read from `data/reference_coffee/`.")

with tab_planogram:
    st.subheader("Check product order against an expected planogram")
    st.warning("This feature compares manually entered product filename sequences. It does not detect products or their positions automatically from a shelf photograph.")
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
        if result["compliant"]:
            st.success("COMPLIANT — actual sequence matches the expected sequence.")
        else:
            st.error("VIOLATION — actual sequence does not match the expected sequence.")
            st.markdown("**Position-wise differences (1-based positions)**")
            st.dataframe(pd.DataFrame(result["differences"]), hide_index=True, use_container_width=True)
        st.write("**Expected:**", result["expected"])
        st.write("**Actual:**", result["actual"])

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
    st.subheader("Notebook-reported experiment results")
    st.caption("These are the reported results from the notebook's improved ORB experiment. Re-run the experiment to independently reproduce them.")
    metric_cols = st.columns(4)
    for col, (label, value) in zip(metric_cols, EXPERIMENT_RESULTS.items()):
        col.metric(label, value)

    st.markdown("**Confusion matrix**")
    st.write("Rows: actual classes; columns: predicted classes. Class order: Unknown Tea, Known Coffee.")
    st.dataframe(
        pd.DataFrame(
            [[40, 2], [4, 14]],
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
