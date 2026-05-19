"""Patch script: update get_per_marker_status to correctly scale the clinical range."""
import re

NEW_FUNC = '''def _get_scaling_factor(col, raw_value, converted_val, raw_unit):
    """Compute scaling factor to convert from canonical unit to raw unit."""
    if raw_value is not None and converted_val is not None and converted_val != 0:
        ratio = raw_value / converted_val
        if abs(ratio - 1.0) < 0.01:
            return 1.0
        return ratio
    if raw_unit:
        from schema_mapper import _try_unit_conversion
        canonical_one = _try_unit_conversion(col, 1.0, raw_unit)
        if canonical_one and canonical_one != 0:
            return 1.0 / canonical_one
    return 1.0

def get_per_marker_status(blood_data: dict, gender: str = 'Male',
                          age: int = 30, report_type: str = 'Mixed',
                          report_ranges: dict = None) -> dict:
    """
    Return detailed status for each marker with deviation scoring.
    """
    status = {}
    weights = get_weights_for_report_type(report_type)

    for col in NORMAL_RANGES:
        converted_val = blood_data.get(col)
        rr = (report_ranges or {}).get(col)

        if rr:
            display_value = rr.get('display_value')
            display_unit  = rr.get('unit') or UNITS_MAP.get(col, '')
            rr_lo = rr.get('lo')
            rr_hi = rr.get('hi')

            if rr_lo is not None and rr_hi is not None:
                # Report has a printed reference range — use it for everything
                classification = _classify(display_value, rr_lo, rr_hi)
                display_range  = f'{rr_lo} - {rr_hi}'
                z_deviation = round(_compute_z_deviation(display_value, rr_lo, rr_hi), 4) if display_value is not None else None
                severity    = round(_compute_severity(z_deviation), 4) if z_deviation is not None else None
                deviation_pct = None
                if display_value is not None:
                    band = rr_hi - rr_lo
                    if band > 0:
                        if classification in ('Low', 'Borderline_Low', 'Critical_Low'):
                            deviation_pct = round((rr_lo - display_value) / band * 100, 1)
                        elif classification in ('High', 'Borderline_High', 'Critical_High'):
                            deviation_pct = round((display_value - rr_hi) / band * 100, 1)
                        else:
                            centre = (rr_lo + rr_hi) / 2
                            deviation_pct = round(abs(display_value - centre) / (band / 2) * 100, 1)
            else:
                # Report has this marker but printed no reference range.
                # Fall back to clinical defaults for classification.
                lo, hi = _get_range(col, gender, age)
                classification = _classify(converted_val, lo, hi)
                
                # Scale the clinical range to match the report's raw unit
                factor = _get_scaling_factor(col, display_value, converted_val, display_unit)
                raw_lo = lo * factor
                raw_hi = hi * factor
                
                if factor >= 10:
                    raw_lo, raw_hi = round(raw_lo), round(raw_hi)
                else:
                    raw_lo, raw_hi = round(raw_lo, 2), round(raw_hi, 2)
                    
                display_range = f'{raw_lo} - {raw_hi}'
                
                # If display_value is missing (e.g. extracted as None), fallback to converted_val
                if display_value is None:
                    display_value = converted_val
                    
                z_deviation = round(_compute_z_deviation(converted_val, lo, hi), 4) if converted_val is not None else None
                severity    = round(_compute_severity(z_deviation), 4) if z_deviation is not None else None
                deviation_pct = None
                if converted_val is not None:
                    band = hi - lo
                    if band > 0:
                        if classification in ('Low', 'Borderline_Low', 'Critical_Low'):
                            deviation_pct = round((lo - converted_val) / band * 100, 1)
                        elif classification in ('High', 'Borderline_High', 'Critical_High'):
                            deviation_pct = round((converted_val - hi) / band * 100, 1)
                        else:
                            centre = (lo + hi) / 2
                            deviation_pct = round(abs(converted_val - centre) / (band / 2) * 100, 1)
        else:
            # No report data at all — manual entry or marker absent from report.
            display_value = converted_val
            display_unit  = UNITS_MAP.get(col, '')
            lo, hi = _get_range(col, gender, age)
            classification = _classify(converted_val, lo, hi)
            display_range  = f'{lo} - {hi}'
            z_deviation = round(_compute_z_deviation(converted_val, lo, hi), 4) if converted_val is not None else None
            severity    = round(_compute_severity(z_deviation), 4) if z_deviation is not None else None
            deviation_pct = None
            if converted_val is not None:
                band = hi - lo
                if band > 0:
                    if classification in ('Low', 'Borderline_Low', 'Critical_Low'):
                        deviation_pct = round((lo - converted_val) / band * 100, 1)
                    elif classification in ('High', 'Borderline_High', 'Critical_High'):
                        deviation_pct = round((converted_val - hi) / band * 100, 1)
                    else:
                        centre = (lo + hi) / 2
                        deviation_pct = round(abs(converted_val - centre) / (band / 2) * 100, 1)

        status[col] = {
            'status':        classification,
            'value':         display_value,
            'range':         display_range,
            'unit':          display_unit,
            'deviation_pct': deviation_pct,
            'z_deviation':   z_deviation,
            'severity':      severity,
            'weight':        weights.get(col, 1.0),
        }
    return status'''

with open('label_generator.py', 'r', encoding='utf-8') as f:
    content = f.read()

pattern = r'def get_per_marker_status\(blood_data: dict.*?return status'
new_content = re.sub(pattern, NEW_FUNC, content, flags=re.DOTALL)

if new_content == content:
    print('ERROR: No replacement made — pattern not found')
else:
    with open('label_generator.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print('OK: label_generator.py updated successfully!')
