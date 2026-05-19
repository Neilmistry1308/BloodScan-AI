"""Patch script to add convert_for_ml to schema_mapper.py"""
NEW_FUNC = '''

def convert_for_ml(blood_markers: dict, report_ranges: dict) -> dict:
    """
    Silently convert raw values into the NHANES canonical units expected
    by the XGBoost model. This is purely internal and does not affect the UI.
    """
    ml_markers = blood_markers.copy()
    for col, raw_val in ml_markers.items():
        if raw_val is None:
            continue
            
        rr = (report_ranges or {}).get(col)
        unit = ""
        if rr:
            unit = rr.get('unit', "")
            
        # We only convert if the unit differs from the expected canonical unit
        # However, _try_unit_conversion checks if it exists in UNIT_CONVERSIONS
        converted_val = _try_unit_conversion(col, raw_val, unit)
        
        # Absolute count edge cases (like Platelets > 5000 with missing unit)
        if converted_val == raw_val:
            if col == "Platelet_Count" and converted_val > 5000:
                converted_val = round(converted_val / 1000.0, 2)
            elif col == "WBC_Count" and converted_val > 500:
                converted_val = round(converted_val / 1000.0, 3)
            elif col == "RBC_Count" and converted_val > 1000:
                converted_val = round(converted_val / 1_000_000.0 if converted_val > 1_000_000 else converted_val / 1000.0, 3)
            elif col == "Hemoglobin" and converted_val > 50:
                converted_val = round(converted_val / 10.0, 2)
                
        ml_markers[col] = converted_val
        
    return ml_markers
'''

with open('schema_mapper.py', 'a', encoding='utf-8') as f:
    f.write(NEW_FUNC)
print('Added convert_for_ml to schema_mapper.py')
