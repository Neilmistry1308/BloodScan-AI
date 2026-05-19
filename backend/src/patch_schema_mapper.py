"""Patch script: remove conversion from map_to_schema."""
import re

NEW_FUNC = '''def map_to_schema(normalized_params: list) -> tuple:
    """
    Main entry point for Stage 4.
    Returns:
        (blood_markers_dict, unmapped_params, report_type, report_display_meta)
    
    Now returns EXACT raw values in blood_markers_dict, without automatic unit conversion.
    Unit conversions are deferred to the ML model preprocessing stage only.
    """
    blood_markers = {field: None for field in BLOOD_MARKERS_FIELDS}
    report_display_meta = {}
    unmapped = []

    for param in normalized_params:
        schema_field = param.get("schema_field")
        value = param.get("value")
        unit = param.get("unit", "") or ""

        if schema_field and schema_field in blood_markers:
            numeric_val = None
            if isinstance(value, (int, float)):
                numeric_val = float(value)
            elif value is not None:
                try:
                    cleaned = str(value).replace(',', '')
                    numeric_val = float(cleaned)
                except (TypeError, ValueError):
                    pass

            if numeric_val is not None:
                lower_bound = param.get("lower_bound")
                upper_bound = param.get("upper_bound")

                # Store raw data for UI / Status classification
                if schema_field not in report_display_meta:
                    report_display_meta[schema_field] = {
                        "display_value": numeric_val,
                        "unit":          unit,
                        "lo":            lower_bound,
                        "hi":            upper_bound,
                        "raw_range":     param.get("reference_range_raw"),
                    }

                # NO automatic unit conversion or sanity bounds dropping here anymore!
                # Values are kept raw exactly as printed.
                
                # We still populate blood_markers with the first valid numeric value found
                if blood_markers[schema_field] is None:
                    blood_markers[schema_field] = numeric_val
        else:
            unmapped.append(param)

    report_type = _detect_report_type(normalized_params)
    return blood_markers, unmapped, report_type, report_display_meta'''

with open('schema_mapper.py', 'r', encoding='utf-8') as f:
    content = f.read()

pattern = r'def map_to_schema\(normalized_params: list\) -> tuple:.*?return blood_markers, unmapped, report_type, report_display_meta'
new_content = re.sub(pattern, NEW_FUNC, content, flags=re.DOTALL)

if new_content == content:
    print('ERROR: No replacement made — pattern not found')
else:
    with open('schema_mapper.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print('OK: schema_mapper.py updated successfully!')
