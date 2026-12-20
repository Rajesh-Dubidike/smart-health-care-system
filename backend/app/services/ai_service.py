from ..ai.predict import predict
def analyze(symptoms):
    risk=predict(symptoms)
    suggestions={"Low":["Rest, hydrate, and monitor symptoms."],"Medium":["Consider contacting a qualified clinician if symptoms persist or worsen."],"High":["Seek prompt medical assessment, especially if symptoms are severe or worsening."]}[risk]
    return {"risk_level":risk,"possible_conditions":[],"basic_health_suggestions":suggestions,"disclaimer":"This AI-generated information is not a medical diagnosis. Consult a qualified healthcare professional for medical advice."}
