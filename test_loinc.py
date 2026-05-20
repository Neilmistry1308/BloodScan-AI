import sys
sys.path.insert(0, 'backend/src')
from parameter_normalizer import _loinc_lookup, _extract_aliases

# Test various test name formats that PDFs commonly use
test_names = [
    "AST (SGOT)",
    "ALT (SGPT)",
    "Thyroid Stimulating Hormone (TSH)",
    "Free T4 (Thyroxine)",
    "Free T3",
    "FT4",
    "Serum Creatinine",
    "Blood Urea Nitrogen",
    "Fasting Blood Sugar",
    "Total Calcium",
    "Uric Acid",
    "Alkaline Phosphatase",
    "HbA1c",
    "Glycated Hemoglobin",
    "SGOT",
    "SGPT",
    "TSH (Ultrasensitive)",
    "Serum Sodium",
    "Serum Potassium",
    "S. Creatinine",
    "Blood Sugar (Fasting)",
    "T3, Free",
    "T4, Free",
    "Hemoglobin (Hb)",
    "Total WBC Count",
    "Platelet Count",
]

print("=== LOINC Matching Test ===")
for name in test_names:
    result = _loinc_lookup(name)
    schema = result['schema_field'] if result else None
    match_status = 'OK' if schema else 'UNMAPPED'
    aliases = _extract_aliases(name)
    schema_str = str(schema) if schema else "None"
    print(f"  {match_status:>8}  {name:<35} -> schema={schema_str:<20} aliases={aliases[:3]}")

mapped_count = sum(1 for n in test_names if (_loinc_lookup(n) or {}).get('schema_field'))
print(f"\nMapped: {mapped_count}/{len(test_names)}")
