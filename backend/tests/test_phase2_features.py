from datetime import date, timedelta
from app.extensions import db
from app.models import Symptom, User


def register(client, kind, email, **extra):
    body = {"name": email.split("@")[0], "email": email, "password": "SecurePass123", **extra}
    if kind == "doctor": body.update({"specialization": "General Medicine", "license_number": "LIC-" + email})
    response = client.post(f"/api/auth/register/{kind}", json=body)
    return response.get_json()


def header(token): return {"Authorization": f"Bearer {token}"}


def test_appointment_and_doctor_authorization(client):
    patient = register(client, "patient", "one@example.com")
    other = register(client, "patient", "other@example.com")
    doctor = register(client, "doctor", "doctor@example.com")
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    appt = client.post("/api/appointments", headers=header(patient["access_token"]), json={"doctor_id": doctor["user"]["id"] - 1, "appointment_date": tomorrow, "appointment_time": "10:30", "reason": "Fever"})
    # Doctor profile id is distinct from user id; retrieve the advertised doctor list.
    doctors = client.get("/api/doctors", headers=header(patient["access_token"])).get_json()["doctors"]
    appt = client.post("/api/appointments", headers=header(patient["access_token"]), json={"doctor_id": doctors[0]["id"], "appointment_date": tomorrow, "appointment_time": "10:30", "reason": "Fever"})
    assert appt.status_code == 201
    appointment_id = appt.get_json()["appointment"]["id"]
    assert client.get(f"/api/appointments/{appointment_id}", headers=header(other["access_token"])).status_code == 403
    assert client.put(f"/api/doctors/appointments/{appointment_id}/status", headers=header(doctor["access_token"]), json={"status": "CONFIRMED"}).status_code == 200
    assert client.post("/api/appointments", headers=header(patient["access_token"]), json={"doctor_id": doctors[0]["id"], "appointment_date": tomorrow, "appointment_time": "10:30"}).status_code == 409


def test_reminder_ai_and_patient_isolation(client, app):
    patient = register(client, "patient", "ai@example.com")
    other = register(client, "patient", "ai-other@example.com")
    with app.app_context():
        db.session.add(Symptom(name="Fever")); db.session.commit()
    reminder = client.post("/api/reminders", headers=header(patient["access_token"]), json={"title": "Medicine", "reminder_type": "MEDICINE", "reminder_datetime": "2026-10-10T09:00:00"})
    assert reminder.status_code == 201
    assert client.get(f"/api/reminders/{reminder.get_json()['reminder']['id']}", headers=header(other["access_token"])).status_code == 403
    analysis = client.post("/api/ai/symptom-analysis", headers=header(patient["access_token"]), json={"symptoms": ["fever", "cough"]})
    assert analysis.status_code == 201 and analysis.get_json()["risk_level"] in {"Low", "Medium", "High"}
    assert client.post("/api/ai/symptom-analysis", headers=header(patient["access_token"]), json={"symptoms": ["made_up"]}).status_code == 400
    assert client.get("/api/patients/dashboard", headers=header(patient["access_token"])).get_json()["patient"]["email"] == "ai@example.com"
