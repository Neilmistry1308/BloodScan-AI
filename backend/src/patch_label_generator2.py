"""Patch script to add UNIT_SPECIFIC_RANGES and update label_generator.py"""
import re
import sys
sys.path.insert(0, '.')
from label_generator import NORMAL_RANGES, UNITS_MAP, GENDER_RANGES, AGE_ADJUSTED_RANGES
from schema_mapper import _try_unit_conversion, _normalize_unit, UNIT_CONVERSIONS

def generate_hardcoded_ranges():
    result = 'UNIT_SPECIFIC_RANGES = {\n'
    for col, (lo, hi) in NORMAL_RANGES.items():
        result += f'    "{col}": {{\n'
        canonical_unit = UNITS_MAP.get(col, '')
        result += f'        "{canonical_unit}": ({lo}, {hi}),\n'
        
        # Add conversions
        if col in UNIT_CONVERSIONS:
            for raw_unit in UNIT_CONVERSIONS[col].keys():
                if raw_unit == canonical_unit: continue
                
                canonical_one = _try_unit_conversion(col, 1.0, raw_unit)
                if canonical_one and canonical_one != 0:
                    raw_lo = lo / canonical_one
                    raw_hi = hi / canonical_one
                    
                    if raw_lo >= 100:
                        raw_lo, raw_hi = round(raw_lo), round(raw_hi)
                    elif raw_lo >= 10:
                        raw_lo, raw_hi = round(raw_lo, 1), round(raw_hi, 1)
                    else:
                        raw_lo, raw_hi = round(raw_lo, 2), round(raw_hi, 2)
                        
                    result += f'        "{raw_unit}": ({raw_lo}, {raw_hi}),\n'
                    
        # For absolute counts
        if col in ('WBC_Count', 'Platelet_Count', 'RBC_Count', 'Lymphocyte_Count', 'Neutrophil_Count', 'Monocyte_Count', 'Eosinophil_Count', 'Basophil_Count'):
            if '"/cmm"' not in result:
                if col == 'RBC_Count':
                    result += f'        "/cmm": ({round(lo * 1000000)}, {round(hi * 1000000)}),\n'
                else:
                    result += f'        "/cmm": ({round(lo * 1000)}, {round(hi * 1000)}),\n'
        
        # Glucose aliases
        if col == 'Glucose' and '"mmol/l"' not in result:
            result += f'        "mmol/l": ({round(lo / 18.0182, 1)}, {round(hi / 18.0182, 1)}),\n'
            
        result += '    },\n'
    result += '}\n'
    return result

ranges_code = generate_hardcoded_ranges()

NEW_FUNC = '''def get_per_marker_status(blood_data: dict, gender: str = 'Male',
                          age: int = 30, report_type: str = 'Mixed',
                          report_ranges: dict = None) -> dict:
    """
    Return detailed status for each marker with deviation scoring.
    No automatic unit conversions are performed. We use UNIT_SPECIFIC_RANGES.
    """
    status = {}
    weights = get_weights_for_report_type(report_type)

    for col in NORMAL_RANGES:
        raw_val = blood_data.get(col)
        rr = (report_ranges or {}).get(col)

        if rr:
            # Data from PDF or Manual Entry with explicit unit
            display_value = rr.get('display_value') if rr.get('display_value') is not None else raw_val
            display_unit  = rr.get('unit') or UNITS_MAP.get(col, '')
            rr_lo = rr.get('lo')
            rr_hi = rr.get('hi')

            if rr_lo is not None and rr_hi is not None:
                # 1. Use EXACT printed range from the report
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
                # 2. No printed range -> Look up hardcoded range for THIS SPECIFIC UNIT
                norm_unit = display_unit.lower().replace(" ", "")
                # Find matching range in hardcoded dictionary
                unit_dict = UNIT_SPECIFIC_RANGES.get(col, {})
                lo, hi = unit_dict.get(norm_unit, NORMAL_RANGES.get(col))
                
                classification = _classify(display_value, lo, hi)
                display_range  = f'{lo} - {hi}'
                z_deviation = round(_compute_z_deviation(display_value, lo, hi), 4) if display_value is not None else None
                severity    = round(_compute_severity(z_deviation), 4) if z_deviation is not None else None
                deviation_pct = None
                if display_value is not None:
                    band = hi - lo
                    if band > 0:
                        if classification in ('Low', 'Borderline_Low', 'Critical_Low'):
                            deviation_pct = round((lo - display_value) / band * 100, 1)
                        elif classification in ('High', 'Borderline_High', 'Critical_High'):
                            deviation_pct = round((display_value - hi) / band * 100, 1)
                        else:
                            centre = (lo + hi) / 2
                            deviation_pct = round(abs(display_value - centre) / (band / 2) * 100, 1)
        else:
            # 3. Complete fallback (No report data at all)
            display_value = raw_val
            display_unit  = UNITS_MAP.get(col, '')
            lo, hi = _get_range(col, gender, age)
            classification = _classify(raw_val, lo, hi)
            display_range  = f'{lo} - {hi}'
            z_deviation = round(_compute_z_deviation(raw_val, lo, hi), 4) if raw_val is not None else None
            severity    = round(_compute_severity(z_deviation), 4) if z_deviation is not None else None
            deviation_pct = None
            if raw_val is not None:
                band = hi - lo
                if band > 0:
                    if classification in ('Low', 'Borderline_Low', 'Critical_Low'):
                        deviation_pct = round((lo - raw_val) / band * 100, 1)
                    elif classification in ('High', 'Borderline_High', 'Critical_High'):
                        deviation_pct = round((raw_val - hi) / band * 100, 1)
                    else:
                        centre = (lo + hi) / 2
                        deviation_pct = round(abs(raw_val - centre) / (band / 2) * 100, 1)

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

# Insert UNIT_SPECIFIC_RANGES right before NORMAL_RANGES
if 'UNIT_SPECIFIC_RANGES = {' not in content:
    content = content.replace('NORMAL_RANGES = {', ranges_code + '\nNORMAL_RANGES = {')

# Replace get_per_marker_status
pattern = r'def get_per_marker_status\(blood_data: dict.*?return status'
content = re.sub(pattern, NEW_FUNC, content, flags=re.DOTALL)

with open('label_generator.py', 'w', encoding='utf-8') as f:
    f.write(content)
print('OK: label_generator.py updated successfully!')
