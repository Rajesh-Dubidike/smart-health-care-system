from datetime import date, time
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from ..extensions import db
from ..models import Appointment
from ..services.appointment_service import ALL_STATUSES, conflict, create_appointment
from ..utils.api import actor, appointment_dict, doctor_for, error, patient_for
from ..utils.decorators import role_required
from ..services.notification_service import create_notification

appointments_bp = Blueprint("appointments", __name__)


def parse_appointment(data, partial=False):
    required = {"doctor_id", "appointment_date", "appointment_time"}
    if not partial and not required <= data.keys():
        raise ValueError("doctor_id, appointment_date, and appointment_time are required")
    parsed = {key: data[key] for key in ("doctor_id", "reason") if key in data}
    try:
        if "appointment_date" in data: parsed["appointment_date"] = date.fromisoformat(data["appointment_date"])
        if "appointment_time" in data: parsed["appointment_time"] = time.fromisoformat(data["appointment_time"])
    except (TypeError, ValueError):
        raise ValueError("Appointment date or time is invalid")
    if parsed.get("appointment_date") and parsed["appointment_date"] < date.today():
        raise ValueError("Appointment date cannot be in the past")
    return parsed


@appointments_bp.post("")
@role_required("PATIENT")
def create():
    try:
        item = create_appointment(patient_for(actor()).id, parse_appointment(request.get_json(silent=True) or {}))
    except LookupError as exc: return error("NOT_FOUND", str(exc), 404)
    except ValueError as exc:
        if "already has an appointment" in str(exc):
            return error("CONFLICT", str(exc), 409)
        return error("VALIDATION_ERROR", str(exc), 400)
    create_notification(actor().id, "Appointment booked", "Your appointment request has been booked successfully.", "APPOINTMENT")
    db.session.commit(); return jsonify({"appointment": appointment_dict(item)}), 201


@appointments_bp.get("")
@jwt_required()
def list_appointments():
    user = actor(); query = Appointment.query
    if user.role == "PATIENT": query = query.filter_by(patient_id=user.patient.id)
    elif user.role == "DOCTOR": query = query.filter_by(doctor_id=user.doctor.id)
    elif user.role != "ADMIN": return error("FORBIDDEN", "Not authorized", 403)
    return jsonify({"appointments": [appointment_dict(x) for x in query.order_by(Appointment.appointment_date.desc()).all()]})


def allowed(item, user):
    return user.role == "ADMIN" or (user.role == "PATIENT" and item.patient_id == user.patient.id) or (user.role == "DOCTOR" and item.doctor_id == user.doctor.id)


@appointments_bp.get("/<int:appointment_id>")
@jwt_required()
def detail(appointment_id):
    item = db.session.get(Appointment, appointment_id)
    if not item: return error("NOT_FOUND", "Appointment not found", 404)
    if not allowed(item, actor()): return error("FORBIDDEN", "Not authorized", 403)
    return jsonify({"appointment": appointment_dict(item)})


@appointments_bp.put("/<int:appointment_id>")
@role_required("PATIENT")
def update(appointment_id):
    item = db.session.get(Appointment, appointment_id); user = actor()
    if not item: return error("NOT_FOUND", "Appointment not found", 404)
    if item.patient_id != user.patient.id: return error("FORBIDDEN", "Not authorized", 403)
    if item.status not in {"PENDING", "CONFIRMED", "RESCHEDULED"}: return error("CONFLICT", "Appointment cannot be changed", 409)
    try: data = parse_appointment(request.get_json(silent=True) or {}, partial=True)
    except ValueError as exc: return error("VALIDATION_ERROR", str(exc), 400)
    new_doctor = data.get("doctor_id", item.doctor_id); new_date = data.get("appointment_date", item.appointment_date); new_time = data.get("appointment_time", item.appointment_time)
    if conflict(new_doctor, new_date, new_time, item.id): return error("CONFLICT", "This doctor already has an appointment at that time", 409)
    for key, value in data.items(): setattr(item, key, value)
    item.status = "RESCHEDULED"; db.session.commit()
    return jsonify({"appointment": appointment_dict(item)})


@appointments_bp.delete("/<int:appointment_id>")
@role_required("PATIENT")
def cancel(appointment_id):
    item = db.session.get(Appointment, appointment_id)
    if not item: return error("NOT_FOUND", "Appointment not found", 404)
    if item.patient_id != patient_for(actor()).id: return error("FORBIDDEN", "Not authorized", 403)
    item.status = "CANCELLED"; create_notification(actor().id, "Appointment cancelled", "Your appointment has been cancelled.", "APPOINTMENT"); db.session.commit()
    return "", 204
