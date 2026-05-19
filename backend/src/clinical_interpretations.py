"""
clinical_interpretations.py
Structured mapping of (marker, status, context) → human-readable interpretation.
Zero latency, 100% deterministic — no AI generation needed.
"""


INTERPRETATIONS = {
    # ═══════════════════════════════════════════════════════════════
    # CBC Panel
    # ═══════════════════════════════════════════════════════════════
    "WBC_Count": {
        "Critical_Low": {
            "default": "Your white blood cell count is critically low (severe leukopenia). Your immune system is severely compromised. Seek immediate medical attention.",
        },
        "Low": {
            "default": "Your white blood cell count is below normal, which may weaken your immune defense. Common causes include viral infections, certain medications, or nutritional deficiencies.",
            "smoker_former": "Low WBC in a former smoker can indicate immune recovery. Monitor and ensure adequate nutrition.",
        },
        "Borderline_Low": {
            "default": "Your WBC is near the lower boundary. Your immune system may be slightly suppressed. Focus on immune-supporting nutrition and adequate sleep.",
        },
        "Borderline_High": {
            "default": "Your WBC is slightly elevated. This is often a normal response to mild stress, recent exercise, or a minor infection.",
            "smoker": "Smoking commonly elevates WBC. Quitting can help normalize your count over time.",
        },
        "High": {
            "default": "Elevated WBC often indicates your body is fighting an infection, inflammation, or is under significant stress.",
            "smoker": "Smoking is a well-known cause of elevated WBC. Your body is in a chronic inflammatory state. Consider smoking cessation.",
        },
        "Critical_High": {
            "default": "Your WBC count is critically elevated. This requires prompt medical evaluation to rule out serious infection or blood disorders.",
        },
    },

    "Hemoglobin": {
        "Critical_Low": {
            "default": "Your hemoglobin is critically low. You may experience severe fatigue, dizziness, and shortness of breath. Medical attention is urgently needed.",
        },
        "Low": {
            "default": "Your hemoglobin is below optimal, meaning your blood carries less oxygen than ideal. You may experience fatigue, pallor, or shortness of breath.",
            "female_young": "Low hemoglobin is common in menstruating women due to monthly blood loss. Iron-rich foods paired with vitamin C can help significantly.",
            "elderly": "Age-related decline in hemoglobin production is common. Ensure adequate B12, folate, and iron intake.",
        },
        "Borderline_Low": {
            "default": "Your hemoglobin is near the lower boundary — not alarming yet, but worth monitoring. Focus on iron-rich foods and regular check-ups.",
            "female_young": "Being near the lower limit is common for women of reproductive age. Incorporate iron-rich foods like spinach, lentils, and lean meat.",
        },
        "Borderline_High": {
            "default": "Your hemoglobin is slightly elevated. This is often caused by dehydration. Increase your fluid intake.",
        },
        "High": {
            "default": "Elevated hemoglobin can indicate dehydration, lung conditions, or your body compensating for low oxygen levels. Stay well hydrated.",
            "smoker": "Smoking causes your body to produce more hemoglobin to compensate for carbon monoxide exposure. Quitting is the most impactful step.",
        },
        "Critical_High": {
            "default": "Your hemoglobin is critically elevated. This significantly increases blood viscosity and clot risk. Medical evaluation is needed.",
        },
    },

    "RBC_Count": {
        "Low": {
            "default": "Your red blood cell count is low, reducing oxygen delivery to tissues. This can cause fatigue and weakness, often linked to anemia or nutritional deficiency.",
        },
        "Borderline_Low": {
            "default": "Your RBC count is near the lower limit. Focus on iron, B12, and folate-rich foods to support red blood cell production.",
        },
        "High": {
            "default": "High RBC count may indicate dehydration or your body compensating for reduced oxygen availability.",
        },
        "Borderline_High": {
            "default": "Slightly elevated RBC. Usually a hydration issue. Ensure you're drinking enough water throughout the day.",
        },
    },

    "Platelet_Count": {
        "Critical_Low": {
            "default": "Your platelet count is critically low. You are at high risk of uncontrolled bleeding. Seek immediate medical care.",
        },
        "Low": {
            "default": "Low platelets increase bleeding risk. You may bruise easily or bleed longer than normal. Causes include viral infections, immune disorders, or nutritional deficiencies.",
            "alcohol_heavy": "Heavy alcohol use directly suppresses platelet production. Reducing alcohol intake is the single most important step.",
        },
        "Borderline_Low": {
            "default": "Your platelet count is approaching the lower boundary. Support platelet production with papaya, vitamin K, and folate-rich foods.",
        },
        "High": {
            "default": "Elevated platelets can increase blood clot risk. This may be caused by iron deficiency, inflammation, or infection.",
        },
        "Borderline_High": {
            "default": "Slightly elevated platelets are usually reactive — often from inflammation or iron deficiency. Stay hydrated.",
        },
    },

    "Hematocrit": {
        "Low": {
            "default": "Low hematocrit means a smaller proportion of your blood consists of red cells, indicating anemia or blood loss.",
        },
        "Borderline_Low": {
            "default": "Your hematocrit is near the lower limit. This is an early sign of developing anemia. Boost iron and B-vitamin intake.",
        },
        "High": {
            "default": "High hematocrit can mean dehydration or lung conditions. Blood becomes thicker, raising clot risk. Stay well hydrated.",
        },
        "Borderline_High": {
            "default": "Mildly elevated hematocrit. Ensure adequate hydration — cucumber, watermelon, and plenty of water help.",
        },
    },

    "Mean_Cell_Volume": {
        "Low": {
            "default": "Small red blood cells (microcytic) commonly indicate iron deficiency or thalassemia. Iron supplementation with vitamin C may help.",
        },
        "High": {
            "default": "Large red blood cells (macrocytic) are commonly caused by B12 or folate deficiency, alcohol use, or thyroid issues.",
            "alcohol_heavy": "Alcohol use is a major cause of elevated MCV. Reducing intake and supplementing B12 and folate can help normalize this.",
        },
        "Borderline_Low": {
            "default": "Your MCV is near the lower limit, suggesting early iron deficiency. Increase iron-rich food intake.",
        },
        "Borderline_High": {
            "default": "MCV near the upper limit may suggest early B12/folate deficiency or alcohol effect.",
        },
    },

    "Mean_Cell_Hgb_Conc": {
        "Low": {
            "default": "Low MCHC suggests your red cells have less hemoglobin than normal, often seen in iron deficiency anemia.",
        },
        "High": {
            "default": "Elevated MCHC can indicate conditions like spherocytosis or severe dehydration.",
        },
    },

    "Mean_Cell_Hemoglobin": {
        "Low": {
            "default": "Low MCH means each red blood cell carries less hemoglobin. Often associated with iron deficiency.",
        },
        "High": {
            "default": "High MCH is typically seen with B12 or folate deficiency, where red cells are larger than normal.",
        },
    },

    "RBC_Distribution_Width": {
        "High": {
            "default": "High RDW means your red cells vary greatly in size, suggesting mixed or developing anemia, iron/B12/folate deficiency, or chronic disease.",
        },
        "Low": {
            "default": "Low RDW means very uniform red cells. This is generally not a clinical concern.",
        },
        "Borderline_High": {
            "default": "Minor variation in red cell size. Ensure adequate iron, B12, and folate intake.",
        },
    },

    "Neutrophil_Percent": {
        "Low": {
            "default": "Low neutrophils compromise your ability to fight bacterial infections. Causes include viral infection, medication, or autoimmune conditions.",
        },
        "High": {
            "default": "Elevated neutrophils often indicate bacterial infection, stress, intense exercise, or inflammation.",
            "smoker": "Smoking chronically elevates neutrophils through ongoing airway inflammation.",
        },
    },

    "Lymphocyte_Percent": {
        "Low": {
            "default": "Low lymphocytes weaken your adaptive immune response. Causes include severe stress, corticosteroid use, or autoimmune conditions.",
        },
        "High": {
            "default": "Elevated lymphocytes often indicate a viral infection (flu, mono) or sometimes a chronic inflammatory condition.",
        },
    },

    "Lymphocyte_Count": {
        "Low": {
            "default": "Low lymphocyte count weakens adaptive immunity. Ensure adequate zinc, vitamin D, and selenium intake.",
        },
        "High": {
            "default": "Elevated lymphocyte count typically indicates viral infection or immune system activation.",
        },
    },

    "Eosinophil_Percent": {
        "High": {
            "default": "Elevated eosinophils commonly indicate allergic conditions, parasitic infections, or skin disorders.",
        },
        "Borderline_High": {
            "default": "Mildly elevated eosinophils may suggest a minor allergy or sensitivity.",
        },
    },

    "Monocyte_Percent": {
        "High": {
            "default": "Elevated monocytes can indicate chronic infection, autoimmune conditions, or recovery from an acute illness.",
        },
    },

    "Basophil_Percent": {
        "High": {
            "default": "Elevated basophils may indicate an allergic reaction, chronic inflammation, or rarely, a myeloproliferative disorder.",
        },
    },

    "Mean_Platelet_Volume": {
        "High": {
            "default": "Elevated MPV suggests your platelets are larger than normal, which may indicate increased platelet production or destruction.",
        },
        "Low": {
            "default": "Low MPV can suggest older platelets or reduced bone marrow activity.",
        },
    },

    "Nucleated_RBC": {
        "High": {
            "default": "Nucleated RBCs in adults are abnormal and suggest severe anemia, bone marrow stress, or other serious conditions.",
        },
    },

    # ═══════════════════════════════════════════════════════════════
    # Metabolic Panel
    # ═══════════════════════════════════════════════════════════════
    "Glucose": {
        "Critical_High": {
            "default": "Your blood glucose is critically elevated. This requires immediate medical attention to prevent diabetic complications.",
            "diabetic": "As a diabetic, critically high glucose indicates your current management needs urgent adjustment. Contact your doctor immediately.",
        },
        "High": {
            "default": "Your blood glucose is above the normal fasting range, which may indicate prediabetes or insulin resistance. Lifestyle changes can make a significant difference.",
            "diabetic": "As a diabetic patient, elevated glucose suggests your current management plan may need adjustment. Discuss with your endocrinologist.",
        },
        "Borderline_High": {
            "default": "Your glucose is at the upper edge of normal. This is an early signal — post-meal walks and increased fiber intake can help prevent progression.",
            "sedentary": "Combined with low physical activity, borderline glucose warrants attention. Even 15-minute post-meal walks can significantly improve glucose metabolism.",
        },
        "Low": {
            "default": "Low blood glucose (hypoglycemia) can cause dizziness, shakiness, and confusion. Ensure regular, balanced meals with complex carbohydrates.",
        },
        "Borderline_Low": {
            "default": "Your glucose is near the lower boundary. Ensure you're eating regular meals with adequate complex carbohydrates and protein.",
        },
    },

    "HbA1c": {
        "High": {
            "default": "Elevated HbA1c indicates your average blood sugar has been above normal over the past 2-3 months. This suggests prediabetes or diabetes risk.",
            "diabetic": "Your HbA1c suggests your diabetes control needs improvement. Work with your doctor to adjust your management plan.",
        },
        "Borderline_High": {
            "default": "Your HbA1c is approaching the prediabetes range. This is an important early warning — dietary changes and exercise can reverse this trend.",
        },
    },

    "Creatinine": {
        "High": {
            "default": "Elevated creatinine suggests your kidneys may not be filtering waste as efficiently. This warrants monitoring and medical follow-up.",
            "diabetic": "Diabetes is a leading cause of kidney disease. Elevated creatinine in a diabetic patient needs close monitoring and nephrology follow-up.",
            "elderly": "Mild creatinine elevation in older adults may partly reflect normal age-related changes, but should still be monitored.",
        },
        "Low": {
            "default": "Low creatinine may indicate reduced muscle mass or liver conditions. Ensure adequate protein intake.",
        },
    },

    "BUN": {
        "High": {
            "default": "Elevated BUN can indicate kidney stress, dehydration, or high protein intake. Adequate hydration is important.",
            "elderly": "BUN naturally trends higher with age. Stay well hydrated and monitor kidney function regularly.",
        },
        "Low": {
            "default": "Low BUN may indicate liver conditions or very low protein intake. Ensure balanced nutrition.",
        },
    },

    "Calcium": {
        "High": {
            "default": "Elevated calcium may indicate parathyroid disorders, excessive vitamin D supplementation, or other metabolic conditions.",
        },
        "Low": {
            "default": "Low calcium can cause muscle cramps, numbness, and bone weakness. Ensure adequate calcium and vitamin D intake.",
        },
    },

    "AST": {
        "High": {
            "default": "Elevated AST can indicate liver cell damage, heart muscle injury, or intense exercise. Review with your doctor if persistent.",
            "alcohol_heavy": "Heavy alcohol use is a common cause of elevated AST. The AST/ALT ratio is particularly important. Reducing alcohol is critical.",
        },
        "Borderline_High": {
            "default": "AST near the upper limit may reflect recent intense exercise or mild liver stress. Monitor on recheck.",
        },
    },

    "ALT": {
        "High": {
            "default": "Elevated ALT is a specific marker for liver cell damage. Common causes include fatty liver disease, medications, or hepatitis.",
            "alcohol_heavy": "Heavy alcohol directly causes liver inflammation and elevated ALT. Reducing or stopping alcohol intake is essential.",
        },
        "Borderline_High": {
            "default": "ALT near the upper limit may indicate early fatty liver changes. Weight management and reduced processed food intake can help.",
        },
    },

    "ALP": {
        "High": {
            "default": "Elevated ALP can indicate liver or bone conditions. The clinical significance depends on other liver markers and bone health indicators.",
        },
    },

    "Sodium": {
        "High": {
            "default": "High sodium indicates possible dehydration or excessive salt intake. Increase water consumption and reduce processed food.",
            "hypertensive": "Elevated sodium in a hypertensive patient directly contributes to blood pressure elevation. Reduce salt intake urgently.",
        },
        "Low": {
            "default": "Low sodium can cause headaches, confusion, and muscle weakness. This can result from overhydration, kidney issues, or hormonal imbalances.",
        },
    },

    "Potassium": {
        "Critical_High": {
            "default": "Critically elevated potassium is a medical emergency — it can cause dangerous heart rhythm disturbances. Seek immediate care.",
        },
        "High": {
            "default": "Elevated potassium can affect heart rhythm. Avoid potassium-rich supplements and discuss with your doctor.",
        },
        "Low": {
            "default": "Low potassium can cause muscle weakness, cramping, and heart rhythm issues. Increase potassium-rich foods like bananas, potatoes, and spinach.",
        },
        "Critical_Low": {
            "default": "Critically low potassium is dangerous — it can cause severe muscle weakness and cardiac arrhythmias. Seek immediate medical attention.",
        },
    },

    "Chloride": {
        "High": {
            "default": "Elevated chloride may indicate dehydration or kidney issues. Ensure adequate hydration.",
        },
        "Low": {
            "default": "Low chloride can result from excessive sweating, vomiting, or kidney conditions.",
        },
    },

    "Uric_Acid": {
        "High": {
            "default": "Elevated uric acid increases the risk of gout and kidney stones. Reduce purine-rich foods (red meat, organ meats, shellfish) and stay hydrated.",
            "alcohol_heavy": "Alcohol significantly raises uric acid levels. Reducing alcohol is one of the most effective interventions.",
        },
        "Low": {
            "default": "Low uric acid is generally not concerning, but very low levels may warrant evaluation.",
        },
    },

    # ═══════════════════════════════════════════════════════════════
    # Thyroid Panel
    # ═══════════════════════════════════════════════════════════════
    "TSH": {
        "High": {
            "default": "Elevated TSH suggests your thyroid is underactive (hypothyroidism). Your body is signaling the thyroid to work harder. Common symptoms include fatigue, weight gain, and cold sensitivity.",
            "female_over_50": "Hypothyroidism is particularly common in women over 50. Discuss comprehensive thyroid function testing with your doctor.",
            "elderly": "Mild TSH elevation in older adults may be a normal age-related finding. Discuss with your doctor whether treatment is needed.",
        },
        "Borderline_High": {
            "default": "Your TSH is near the upper limit, suggesting your thyroid may be slowing down. Monitor this value and discuss with your doctor if symptoms develop.",
        },
        "Low": {
            "default": "Low TSH suggests your thyroid may be overactive (hyperthyroidism). This can cause rapid heartbeat, weight loss, anxiety, and tremors.",
        },
        "Borderline_Low": {
            "default": "Your TSH is near the lower limit. Your thyroid may be slightly overactive. Monitor for symptoms like increased heart rate or anxiety.",
        },
    },

    "Free_T3": {
        "High": {
            "default": "Elevated Free T3 indicates excess active thyroid hormone, often seen in hyperthyroidism. Symptoms may include rapid heartbeat, nervousness, and weight loss.",
        },
        "Low": {
            "default": "Low Free T3 suggests reduced thyroid hormone production or conversion. This can cause fatigue, brain fog, and cold sensitivity.",
        },
    },

    "Free_T4": {
        "High": {
            "default": "Elevated Free T4 combined with other thyroid markers helps confirm hyperthyroidism. Discuss thyroid management with an endocrinologist.",
        },
        "Low": {
            "default": "Low Free T4 supports a diagnosis of hypothyroidism, especially if TSH is elevated. Thyroid hormone replacement may be needed.",
        },
    },
}


def get_interpretation(marker: str, status: str, patient_context: dict = None) -> str:
    """
    Look up a structured, deterministic interpretation for a marker + status.
    Tries context-specific variants first, falls back to default.

    Args:
        marker: The marker key (e.g. 'Hemoglobin', 'TSH')
        status: Classification status (e.g. 'Low', 'High', 'Borderline_High')
        patient_context: Dict with age, gender, smoking_status, alcohol_use, etc.

    Returns:
        Human-readable interpretation string
    """
    if patient_context is None:
        patient_context = {}

    marker_data = INTERPRETATIONS.get(marker, {})
    status_data = marker_data.get(status, {})

    if not status_data:
        # Generic fallback for statuses we don't have specific text for
        if 'Normal' in status:
            return "This marker is within the optimal clinical range."
        if 'Low' in status:
            return f"Your {marker.replace('_', ' ')} is below the optimal range. Discuss with your healthcare provider."
        if 'High' in status:
            return f"Your {marker.replace('_', ' ')} is above the optimal range. Discuss with your healthcare provider."
        return "Value noted. Consult your healthcare provider for personalized guidance."

    # Try context-specific variants
    age = patient_context.get('age', 30)
    gender = patient_context.get('gender', 'Male')
    smoking = patient_context.get('smoking_status', 'Never')
    alcohol = patient_context.get('alcohol_use', 'None')
    activity = patient_context.get('physical_activity', 'Moderate')
    diabetes = patient_context.get('diabetes', False)
    hypertension = patient_context.get('hypertension', False)

    # Priority order: most specific → least specific
    if diabetes and 'diabetic' in status_data:
        return status_data['diabetic']

    if hypertension and 'hypertensive' in status_data:
        return status_data['hypertensive']

    if smoking == 'Current' and 'smoker' in status_data:
        return status_data['smoker']

    if smoking == 'Former' and 'smoker_former' in status_data:
        return status_data['smoker_former']

    if alcohol == 'Heavy' and 'alcohol_heavy' in status_data:
        return status_data['alcohol_heavy']

    if activity == 'Low' and 'sedentary' in status_data:
        return status_data['sedentary']

    if age > 65 and 'elderly' in status_data:
        return status_data['elderly']

    if gender == 'Female' and age > 50 and 'female_over_50' in status_data:
        return status_data['female_over_50']

    if gender == 'Female' and 18 <= age <= 45 and 'female_young' in status_data:
        return status_data['female_young']

    return status_data.get('default', "Consult your healthcare provider for personalized guidance.")
