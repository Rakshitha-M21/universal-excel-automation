import re
import pandas as pd

ALIASES = {
    "description": ["description", "item description", "particulars", "scope", "equipment", "item"],
    "quantity": ["qty", "quantity"],
    "unit": ["unit", "uom"],
    "rate": ["rate", "unit rate", "price"],
    "amount": ["amount", "total", "value", "extended price"],
}

def _normalise(value):
    return re.sub(r"[^a-z0-9]+", " ", str(value).lower()).strip()

def detect_columns(columns):
    normalised = {_normalise(col): col for col in columns}
    mapping = {}
    for field, aliases in ALIASES.items():
        for alias in aliases:
            match = next((original for key, original in normalised.items() if key == alias or alias in key), None)
            if match is not None:
                mapping[field] = match
                break
    return mapping

def analyse_boq(df):
    mapping = detect_columns(df.columns)
    if "description" not in mapping:
        return {"mapping": mapping, "items": pd.DataFrame()}
    items = pd.DataFrame()
    for field, source in mapping.items():
        items[field.title()] = df[source]
    if "Quantity" in items and "Rate" in items:
        quantity = pd.to_numeric(items["Quantity"], errors="coerce")
        rate = pd.to_numeric(items["Rate"], errors="coerce")
        calculated = quantity * rate
        if "Amount" not in items:
            items["Calculated Amount"] = calculated
        else:
            items["Calculated Amount"] = calculated
    items = items[items["Description"].notna()].copy()
    items["Description"] = items["Description"].astype(str).str.strip()
    items = items[items["Description"].ne("")]
    return {"mapping": mapping, "items": items.reset_index(drop=True)}

def build_boq_summary(items):
    if items.empty:
        return pd.DataFrame(columns=["Metric", "Value"])
    rows = [{"Metric": "Line items", "Value": len(items)}]
    if "Calculated Amount" in items:
        rows.append({"Metric": "Calculated total", "Value": pd.to_numeric(items["Calculated Amount"], errors="coerce").sum()})
    if "Amount" in items:
        rows.append({"Metric": "Source amount total", "Value": pd.to_numeric(items["Amount"], errors="coerce").sum()})
    return pd.DataFrame(rows)
