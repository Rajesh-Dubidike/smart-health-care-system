FEATURES = ("fever", "cough", "headache", "fatigue", "chest_pain", "shortness_of_breath", "nausea", "vomiting", "diarrhea", "sore_throat", "body_pain", "dizziness")

def normalize(symptom): return symptom.strip().lower().replace(" ", "_")
def encode(symptoms):
    selected={normalize(x) for x in symptoms}
    unknown=selected-set(FEATURES)
    if unknown: raise ValueError("Unknown symptoms: " + ", ".join(sorted(unknown)))
    return [int(feature in selected) for feature in FEATURES]
