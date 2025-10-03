# app.py
import streamlit as st
import pandas as pd
import json

from utilis.io_utils import load_file
from utilis.ocr_utils import ocr_image
from utilis.parse_utils import extract_fields
from utilis.categorize import categorize, DEFAULT_RULES

# ------------------- STREAMLIT CONFIG -------------------
st.set_page_config(page_title="Invoice OCR Manager", layout="wide")
st.title("🧾 OCR + AI-Powered Invoice Manager")

# ------------------- FILE UPLOAD -------------------
files = st.file_uploader(
    "Upload invoices (PDF or image)", 
    type=["pdf", "png", "jpg", "jpeg"], 
    accept_multiple_files=True
)

# ------------------- CATEGORY RULES (SIDEBAR) -------------------
st.sidebar.subheader("Category Rules (JSON editable)")
rules_text = st.sidebar.text_area(
    "Rules", 
    value=json.dumps(DEFAULT_RULES, indent=2), 
    height=300
)

try:
    rules = json.loads(rules_text)
except:
    st.sidebar.error("Invalid JSON format! Using default rules.")
    rules = DEFAULT_RULES

# ------------------- MAIN PROCESSING -------------------
if files:
    with st.spinner("Processing invoices..."):
        loaded = load_file(files)
        rows = []

        for fname, pages in loaded:
            for i, page_img in enumerate(pages, start=1):
                text = ocr_image(page_img)   # OCR
                fields = extract_fields(text)  # vendor/date/amount
                fields.update({
                    "file": fname,
                    "page": i,
                    "category": categorize(text, rules),
                    "raw_text": text[:2000]  # keep snippet for debug
                })
                rows.append(fields)

        # ------------------- TABLE -------------------
        df = pd.DataFrame(rows, columns=[
            "file", "page", "vendor", "date", "amount", "currency", "category", "raw_text"
        ])
    
    st.success(f"✅ Processed {len(df)} page(s) from {len(files)} file(s).")
    st.dataframe(df.drop(columns=["raw_text"]), use_container_width=True)

    # ------------------- CSV EXPORT -------------------
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download CSV", csv, "invoices.csv", "text/csv")

    # ------------------- CHART SUMMARY -------------------
    st.subheader("📊 Category Summary")
    st.bar_chart(df["category"].value_counts())

    # ------------------- WARNINGS -------------------
    missing = df[df["amount"].isna() | df["date"].isna() | df["vendor"].isna()]
    if not missing.empty:
        st.warning(f"{len(missing)} row(s) missing fields. Check OCR or regex patterns.")
    
    st.caption("Tip: Click column headers to sort, or filter by category to verify.")
