from datetime import datetime, timezone
from flask import jsonify
from flask_jwt_extended import get_jwt_identity
from ..extensions import db
from ..models import Appointment, Doctor, Patient, User


def error(code, message, status=400, details=None):
    return jsonify({"error": {"code": code, "message": message, "details": details or {}}}), status


def actor():
    return db.session.get(User, int(get_jwt_identity()))


def patient_for(user):
    return user.patient if user else None


def doctor_for(user):
    return user.doctor if user else None


def doctor_can_access(doctor_id, patient_id):
    return db.session.query(Appointment.id).filter_by(doctor_id=doctor_id, patient_id=patient_id).first() is not None


def iso(value):
    return value.isoformat() if value else None


def appointment_dict(item):
    return {"id": item.id, "patient_id": item.patient_id, "doctor_id": item.doctor_id,
            "appointment_date": iso(item.appointment_date), "appointment_time": iso(item.appointment_time),
            "status": item.status, "reason": item.reason, "created_at": iso(item.created_at)}


def record_dict(item):
    return {"id": item.id, "patient_id": item.patient_id, "doctor_id": item.doctor_id,
            "record_type": item.record_type, "title": item.title, "description": item.description,
            "created_at": iso(item.created_at), "file": ({"file_name": item.file_name, "file_type": item.file_type,
            "file_size": item.file_size, "uploaded_at": iso(item.uploaded_at)} if item.file_name else None)}


def prescription_dict(item):
    return {"id": item.id, "patient_id": item.patient_id, "doctor_id": item.doctor_id,
            "appointment_id": item.appointment_id, "medicines": item.medicines,
            "instructions": item.instructions, "created_at": iso(item.created_at)}


def reminder_dict(item):
    return {"id": item.id, "title": item.title, "description": item.description,
            "reminder_type": item.reminder_type, "reminder_datetime": iso(item.reminder_datetime),
            "is_completed": item.is_completed, "created_at": iso(item.created_at)}
