from datetime import date, timedelta
from io import BytesIO
from app.extensions import db
from app.models import MedicalRecord, User
from tests.test_phase2_features import header, register

def test_patient_doctor_end_to_end_workflow(client, app):
    patient=register(client,"patient","journey.patient@example.com")
    doctor=register(client,"doctor","journey.doctor@example.com")
    patient_token=header(patient["access_token"]); doctor_token=header(doctor["access_token"])
    assert client.get("/api/auth/me",headers=patient_token).status_code==200
    assert client.get("/api/patients/dashboard",headers=patient_token).status_code==200
    assert client.post("/api/ai/symptom-analysis",headers=patient_token,json={"symptoms":["fever","cough"]}).status_code==201
    doctors=client.get("/api/doctors",headers=patient_token).get_json()["doctors"]
    appointment=client.post("/api/appointments",headers=patient_token,json={"doctor_id":doctors[0]["id"],"appointment_date":(date.today()+timedelta(days=1)).isoformat(),"appointment_time":"10:00","reason":"Review symptoms"})
    assert appointment.status_code==201; appointment_id=appointment.get_json()["appointment"]["id"]
    assert client.get(f"/api/appointments/{appointment_id}",headers=patient_token).status_code==200
    assert client.post("/api/reminders",headers=patient_token,json={"title":"Medicine","reminder_type":"MEDICINE","reminder_datetime":"2027-01-01T09:00:00"}).status_code==201
    assert client.get("/api/notifications",headers=patient_token).get_json()["unread_count"]>=2
    assert client.get("/api/doctors/dashboard",headers=doctor_token).status_code==200
    with app.app_context(): patient_id=User.query.filter_by(email="journey.patient@example.com").first().patient.id
    assert client.get(f"/api/doctors/patients/{patient_id}/summary",headers=doctor_token).status_code==200
    prescription=client.post("/api/prescriptions",headers=doctor_token,json={"patient_id":patient_id,"appointment_id":appointment_id,"medicines":[{"name":"Example medicine","dosage":"1 tablet"}],"instructions":"Follow clinician guidance."})
    assert prescription.status_code==201
    assert client.get("/api/prescriptions",headers=patient_token).get_json()["prescriptions"]

def test_medical_record_file_workflow_and_security(client, app):
    patient=register(client,"patient","file.patient@example.com"); other=register(client,"patient","file.other@example.com")
    with app.app_context():
        owner=User.query.filter_by(email="file.patient@example.com").first()
        record=MedicalRecord(patient_id=owner.patient.id,record_type="LAB",title="PDF report");db.session.add(record);db.session.commit();record_id=record.id
    uploaded=client.post(f"/api/medical-records/{record_id}/file",headers=header(patient["access_token"]),data={"file":(BytesIO(b"%PDF-1.4 integration"),"../../blood report.pdf","application/pdf")},content_type="multipart/form-data")
    assert uploaded.status_code==201 and ".." not in uploaded.get_json()["file"]["file_name"]
    assert client.get(f"/api/medical-records/{record_id}/file",headers=header(patient["access_token"])).status_code==200
    assert client.get(f"/api/medical-records/{record_id}/file",headers=header(other["access_token"])).status_code==403
    assert client.get("/api/admin/patients",headers=header(patient["access_token"])).status_code==403

def test_jwt_rejects_missing_and_invalid_tokens(client):
    assert client.get("/api/notifications").status_code==401
    assert client.get("/api/notifications",headers={"Authorization":"Bearer invalid.token.value"}).status_code==422
