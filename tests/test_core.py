import pandas as pd
from automation.excel_tools import clean_dataframe, apply_filters
from automation.boq import analyse_boq

def test_clean_dataframe_trims_and_deduplicates():
    frame = pd.DataFrame({"Name": [" A ", "A"], "Qty": [1, 1]})
    result = clean_dataframe(frame, trim=True, deduplicate=True)
    assert len(result) == 1
    assert result.iloc[0]["Name"] == "A"

def test_apply_filters_searches_all_columns():
    frame = pd.DataFrame({"Item": ["AHU", "Pump"], "Qty": [1, 2]})
    assert len(apply_filters(frame, "ahu")) == 1

def test_boq_calculates_quantity_times_rate():
    frame = pd.DataFrame({"Description": ["Duct"], "Qty": [2], "Rate": [150]})
    result = analyse_boq(frame)
    assert result["items"].iloc[0]["Calculated Amount"] == 300
