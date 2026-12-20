from datetime import date
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from ..extensions import db
from ..models import Appointment, Doctor, MedicalRecord, Prescription, Reminder, SymptomAnalysis
from ..utils.api import actor, appointment_dict, doctor_can_access, error, iso, prescription_dict, record_dict
from ..utils.decorators import role_required
from ..services.notification_service import create_notification

doctors_bp = Blueprint("doctors", __name__)

def doctor_dict(d):
    return {"id": d.id, "name": d.user.name, "specialization": d.specialization, "qualification": d.qualification, "experience": d.experience, "availability": d.availability}

@doctors_bp.get("")
@jwt_required()
def list_doctors(): return jsonify({"doctors": [doctor_dict(x) for x in Doctor.query.order_by(Doctor.id).all()]})

@doctors_bp.get("/<int:doctor_id>")
@jwt_required()
def doctor_detail(doctor_id):
    item = db.session.get(Doctor, doctor_id)
    if not item: return error("NOT_FOUND", "Doctor not found", 404)
    return jsonify({"doctor": doctor_dict(item)})

@doctors_bp.get("/appointments")
@role_required("DOCTOR")
def appointments(): return jsonify({"appointments": [appointment_dict(x) for x in Appointment.query.filter_by(doctor_id=actor().doctor.id).order_by(Appointment.appointment_date).all()]})

@doctors_bp.get("/appointments/today")
@role_required("DOCTOR")
def today(): return jsonify({"appointments": [appointment_dict(x) for x in Appointment.query.filter_by(doctor_id=actor().doctor.id, appointment_date=date.today()).all()]})

@doctors_bp.get("/appointments/upcoming")
@role_required("DOCTOR")
def upcoming(): return jsonify({"appointments": [appointment_dict(x) for x in Appointment.query.filter(Appointment.doctor_id == actor().doctor.id, Appointment.appointment_date >= date.today(), Appointment.status.in_(["PENDING", "CONFIRMED", "RESCHEDULED"])).all()]})

@doctors_bp.put("/appointments/<int:appointment_id>/status")
@role_required("DOCTOR")
def set_status(appointment_id):
    item = db.session.get(Appointment, appointment_id)
    if not item: return error("NOT_FOUND", "Appointment not found", 404)
    if item.doctor_id != actor().doctor.id: return error("FORBIDDEN", "Not authorized", 403)
    status = (request.get_json(silent=True) or {}).get("status")
    if status not in {"CONFIRMED", "COMPLETED", "CANCELLED"}: return error("VALIDATION_ERROR", "Invalid appointment status", 400)
    item.status = status
    if status in {"CONFIRMED", "CANCELLED"}:
        create_notification(item.patient.user.id, f"Appointment {status.lower()}", f"Your appointment has been {status.lower()}.", "APPOINTMENT")
    db.session.commit(); return jsonify({"appointment": appointment_dict(item)})

@doctors_bp.get("/dashboard")
@role_required("DOCTOR")
def dashboard():
    doctor = actor().doctor; base = Appointment.query.filter_by(doctor_id=doctor.id); today_items = base.filter_by(appointment_date=date.today()).all(); upcoming_items = base.filter(Appointment.appointment_date >= date.today(), Appointment.status.in_(["PENDING","CONFIRMED","RESCHEDULED"])).all()
    patient_ids = list(dict.fromkeys(x.patient_id for x in upcoming_items))[:5]
    return jsonify({"doctor": doctor_dict(doctor), "today_appointments": [appointment_dict(x) for x in today_items], "upcoming_appointments": [appointment_dict(x) for x in upcoming_items], "recent_patients": [{"id": x.patient.id, "name": x.patient.user.name} for x in Appointment.query.filter(Appointment.patient_id.in_(patient_ids)).all()[:5]], "statistics": {"today": len(today_items), "upcoming": len(upcoming_items), "completed": base.filter_by(status="COMPLETED").count()}})

@doctors_bp.get("/patients/<int:patient_id>/summary")
@role_required("DOCTOR")
def patient_summary(patient_id):
    doctor = actor().doctor
    if not doctor_can_access(doctor.id, patient_id): return error("FORBIDDEN", "No authorized care relationship", 403)
    patient = db.session.get(__import__('app.models', fromlist=['Patient']).Patient, patient_id)
    latest=SymptomAnalysis.query.filter_by(patient_id=patient_id).order_by(SymptomAnalysis.created_at.desc()).first()
    return jsonify({"patient_overview": {"id": patient.id, "name": patient.user.name, "age": None}, "current_symptoms": latest.selected_symptoms if latest else [], "latest_ai_analysis": {"risk_level":latest.risk_level,"created_at":iso(latest.created_at)} if latest else None, "recent_records": [record_dict(x) for x in MedicalRecord.query.filter_by(patient_id=patient_id).order_by(MedicalRecord.created_at.desc()).limit(5)], "recent_prescriptions": [prescription_dict(x) for x in Prescription.query.filter_by(patient_id=patient_id).order_by(Prescription.created_at.desc()).limit(5)], "recent_appointments": [appointment_dict(x) for x in Appointment.query.filter_by(patient_id=patient_id).order_by(Appointment.appointment_date.desc()).limit(5)], "recent_reminders": [{"title":x.title,"reminder_type":x.reminder_type,"reminder_datetime":iso(x.reminder_datetime),"is_completed":x.is_completed} for x in Reminder.query.filter_by(patient_id=patient_id).order_by(Reminder.reminder_datetime.desc()).limit(5)], "disclaimer": "AI-generated informational summary. Requires professional review. Not a medical diagnosis."})
