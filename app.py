from pathlib import Path
import pandas as pd
import streamlit as st
from automation.excel_tools import load_workbook, clean_dataframe, apply_filters
from automation.boq import analyse_boq, build_boq_summary
from automation.scraper import search_docx, search_excel, search_website
from automation.reports import export_matches

st.set_page_config(page_title="Universal Excel Automation", page_icon="📊", layout="wide")
st.title("Universal Excel & Engineering Automation")
st.caption("Excel workbench • HVAC BOQ analysis • Interactive document and website scraper")

with st.sidebar:
    st.header("Workspace")
    page = st.radio("Choose a tool", ["Excel Workbench", "HVAC BOQ Analyzer", "Interactive Word / Excel / Web Scraper"])
    st.divider()
    st.caption("Your uploaded originals are never overwritten. Download a new output file after reviewing it.")

if page == "Excel Workbench":
    st.header("Excel Workbench")
    upload = st.file_uploader("Upload an Excel workbook", type=["xlsx", "xlsm"])
    if upload:
        sheets = load_workbook(upload)
        sheet = st.selectbox("Worksheet", list(sheets))
        df = sheets[sheet]
        st.write(f"Rows: {len(df):,} · Columns: {len(df.columns):,}")
        st.dataframe(df.head(200), use_container_width=True)
        st.subheader("Quick updates")
        c1, c2, c3 = st.columns(3)
        with c1: trim = st.checkbox("Trim text spaces", True)
        with c2: dedupe = st.checkbox("Remove duplicate rows", False)
        with c3: blanks = st.checkbox("Replace blank cells with empty text", False)
        search = st.text_input("Filter rows (search all columns)")
        result = clean_dataframe(df, trim=trim, deduplicate=dedupe, fill_blanks=blanks)
        if search:
            result = apply_filters(result, search)
        st.dataframe(result.head(500), use_container_width=True)
        output = result.to_csv(index=False).encode("utf-8-sig")
        st.download_button("Download updated sheet (CSV)", output, file_name=f"{Path(upload.name).stem}_{sheet}_updated.csv", mime="text/csv")
        st.info("CSV export preserves the selected sheet's data. Use the BOQ or report modules for multi-sheet output.")

elif page == "HVAC BOQ Analyzer":
    st.header("HVAC Bill of Quantities Analyzer")
    upload = st.file_uploader("Upload HVAC BOQ workbook", type=["xlsx", "xlsm"], key="boq")
    if upload:
        sheets = load_workbook(upload)
        sheet = st.selectbox("Select BOQ sheet", list(sheets), key="boq_sheet")
        df = sheets[sheet]
        st.dataframe(df.head(150), use_container_width=True)
        analysis = analyse_boq(df)
        if analysis["mapping"]:
            st.subheader("Detected columns")
            st.json(analysis["mapping"])
            st.metric("Potential BOQ line items", len(analysis["items"]))
            st.dataframe(analysis["items"], use_container_width=True)
            summary = build_boq_summary(analysis["items"])
            st.subheader("Summary")
            st.dataframe(summary, use_container_width=True)
            st.download_button("Download BOQ analysis", analysis["items"].to_csv(index=False).encode("utf-8-sig"), "boq_analysis.csv", "text/csv")
        else:
            st.warning("Could not confidently detect BOQ columns. Rename headings to include Description, Qty, Unit, Rate, or Amount and try again.")

else:
    st.header("Interactive Word / Excel / Website Scraper")
    source = st.radio("Source type", ["Word (.docx)", "Excel (.xlsx/.xlsm)", "Website URL"], horizontal=True)
    keywords_text = st.text_area("Keywords (one per line)", placeholder="AHU\nChiller\nDucting")
    keywords = [x.strip() for x in keywords_text.splitlines() if x.strip()]
    case_sensitive = st.checkbox("Case-sensitive search", False)
    whole_word = st.checkbox("Match whole words only", False)
    matches = []
    if source == "Website URL":
        url = st.text_input("Public website URL", placeholder="https://example.com")
        if st.button("Search website", type="primary", disabled=not url or not keywords):
            with st.spinner("Reading public page…"):
                try: matches = search_website(url, keywords, case_sensitive, whole_word)
                except Exception as exc: st.error(str(exc))
    else:
        file_types = ["docx"] if source.startswith("Word") else ["xlsx", "xlsm"]
        upload = st.file_uploader("Choose file", type=file_types)
        if upload and keywords and st.button("Search file", type="primary"):
            try:
                matches = search_docx(upload, keywords, case_sensitive, whole_word) if source.startswith("Word") else search_excel(upload, keywords, case_sensitive, whole_word)
            except Exception as exc: st.error(str(exc))
    if matches:
        result = pd.DataFrame(matches)
        st.success(f"Found {len(result)} matching items")
        st.dataframe(result, use_container_width=True)
        xlsx, csv, pdf = export_matches(result)
        c1, c2, c3 = st.columns(3)
        c1.download_button("Excel report", xlsx, "scraper_results.xlsx")
        c2.download_button("CSV report", csv, "scraper_results.csv")
        c3.download_button("PDF report", pdf, "scraper_results.pdf")
    elif keywords:
        st.caption("Run a search to see matching paragraphs, rows, or page text.")
