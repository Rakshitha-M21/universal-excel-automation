# Universal Excel & Engineering Automation

A Python + Streamlit toolkit for spreadsheet cleanup, transformation, HVAC BOQ analysis, document/web scraping, and report generation.

## Features
- **Excel workbench:** inspect workbooks, filter/search rows, remove duplicates, trim text, fill blanks, rename/reorder columns, sort, and export.
- **HVAC BOQ tools:** inspect multi-sheet BOQs, extract line items, calculate amount from quantity × rate, flag missing values, and create a summary.
- **Interactive scraper:** search keywords in Word (.docx), Excel (.xlsx/.xlsm), and public web pages. Export matches to Excel, CSV, or PDF.
- **Reports:** generate clean Excel, CSV, and PDF outputs.
- **Safe workflow:** uploaded originals are not overwritten; outputs are created separately.

## Run in VS Code
1. Install Python 3.10 or newer.
2. Open this repository folder in VS Code.
3. Create and activate a virtual environment:
   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
4. Install packages:
   ```powershell
   python -m pip install -r requirements.txt
   ```
5. Start the app:
   ```powershell
   streamlit run app.py
   ```
6. Open the local URL shown in the terminal (normally http://localhost:8501).

## HVAC BOQ guidance
Upload the BOQ workbook and select a sheet. The BOQ analyser detects common description, quantity, unit, rate, and amount headings. You can map columns manually when your workbook uses different names. Always verify extracted rows and commercial calculations against the approved source BOQ.

## Scraper limits
- Word support: .docx (paragraphs and tables).
- Excel support: .xlsx and .xlsm.
- Websites: publicly accessible HTTP/HTTPS pages only. It does not bypass logins, paywalls, CAPTCHAs, or access controls.
- Scanned PDFs and legacy .doc files are not supported by the scraper in this release.

## Project structure
```
app.py
automation/
  excel_tools.py
  boq.py
  scraper.py
  reports.py
tests/
  test_core.py
requirements.txt
```

## Disclaimer
Review generated calculations and reports before using them for procurement, billing, design, or contractual decisions.
