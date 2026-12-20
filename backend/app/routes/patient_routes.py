from datetime import date
from flask import Blueprint, jsonify
from ..models import Appointment, MedicalRecord, Prescription, Reminder, SymptomAnalysis
from ..utils.api import actor, appointment_dict, doctor_can_access, error, prescription_dict, record_dict, reminder_dict
from ..utils.decorators import role_required

patients_bp = Blueprint("patients", __name__)

@patients_bp.get("/dashboard")
@role_required("PATIENT")
def dashboard():
    patient = actor().patient
    return jsonify({"patient": {"name": patient.user.name, "email": patient.user.email}, "upcoming_appointments": [appointment_dict(x) for x in Appointment.query.filter(Appointment.patient_id == patient.id, Appointment.appointment_date >= date.today(), Appointment.status.in_(["PENDING","CONFIRMED","RESCHEDULED"])).order_by(Appointment.appointment_date).limit(5)], "recent_health_insights": [{"risk_level": x.risk_level, "symptoms": x.selected_symptoms, "created_at": x.created_at.isoformat()} for x in SymptomAnalysis.query.filter_by(patient_id=patient.id).order_by(SymptomAnalysis.created_at.desc()).limit(5)], "recent_prescriptions": [prescription_dict(x) for x in Prescription.query.filter_by(patient_id=patient.id).order_by(Prescription.created_at.desc()).limit(5)], "recent_records": [record_dict(x) for x in MedicalRecord.query.filter_by(patient_id=patient.id).order_by(MedicalRecord.created_at.desc()).limit(5)], "pending_reminders": [reminder_dict(x) for x in Reminder.query.filter_by(patient_id=patient.id, is_completed=False).order_by(Reminder.reminder_datetime).limit(5)]})

def can_view(patient_id):
    user=actor()
    return user.role=="ADMIN" or (user.role=="PATIENT" and user.patient.id==patient_id) or (user.role=="DOCTOR" and doctor_can_access(user.doctor.id,patient_id))

@patients_bp.get("/<int:patient_id>/medical-records")
@role_required("PATIENT", "DOCTOR", "ADMIN")
def medical_records(patient_id):
    if not can_view(patient_id): return error("FORBIDDEN", "Not authorized", 403)
    return jsonify({"records":[record_dict(x) for x in MedicalRecord.query.filter_by(patient_id=patient_id).all()]})

@patients_bp.get("/<int:patient_id>/prescriptions")
@role_required("PATIENT", "DOCTOR", "ADMIN")
def prescriptions(patient_id):
    if not can_view(patient_id): return error("FORBIDDEN", "Not authorized", 403)
    return jsonify({"prescriptions":[prescription_dict(x) for x in Prescription.query.filter_by(patient_id=patient_id).all()]})
