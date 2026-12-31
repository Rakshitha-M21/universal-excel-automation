from io import BytesIO
import pandas as pd

def load_workbook(file):
    """Read all sheets without modifying the uploaded workbook."""
    data = pd.read_excel(file, sheet_name=None, engine="openpyxl")
    return {name: frame for name, frame in data.items()}

def clean_dataframe(df, trim=True, deduplicate=False, fill_blanks=False):
    result = df.copy()
    if trim:
        for column in result.select_dtypes(include=["object", "string"]).columns:
            result[column] = result[column].map(lambda value: value.strip() if isinstance(value, str) else value)
    if deduplicate:
        result = result.drop_duplicates()
    if fill_blanks:
        result = result.fillna("")
    return result

def apply_filters(df, query):
    if not query:
        return df.copy()
    mask = df.astype("string").apply(lambda col: col.str.contains(query, case=False, na=False, regex=False)).any(axis=1)
    return df.loc[mask].copy()

def write_workbook(sheets, output):
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for name, frame in sheets.items():
            frame.to_excel(writer, sheet_name=str(name)[:31], index=False)
