from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from ..extensions import db
from ..models import Appointment, Patient, Prescription
from ..utils.api import actor, doctor_can_access, error, prescription_dict
from ..utils.decorators import role_required
from ..services.notification_service import create_notification

prescriptions_bp = Blueprint("prescriptions", __name__)

def allowed(item,user): return user.role=="ADMIN" or (user.role=="PATIENT" and item.patient_id==user.patient.id) or (user.role=="DOCTOR" and (item.doctor_id==user.doctor.id or doctor_can_access(user.doctor.id,item.patient_id)))

@prescriptions_bp.post("")
@role_required("DOCTOR")
def create():
    data=request.get_json(silent=True) or {}; doctor=actor().doctor; patient_id=data.get("patient_id"); meds=data.get("medicines")
    if not patient_id or not isinstance(meds,list) or not meds or not all(isinstance(x,dict) and x.get("name") for x in meds): return error("VALIDATION_ERROR","patient_id and a non-empty structured medicines list are required",400)
    patient=db.session.get(Patient,patient_id)
    if not patient:return error("NOT_FOUND","Patient not found",404)
    if not doctor_can_access(doctor.id,patient_id):return error("FORBIDDEN","No authorized care relationship",403)
    appointment_id=data.get("appointment_id")
    if appointment_id:
        appt=db.session.get(Appointment,appointment_id)
        if not appt or appt.doctor_id!=doctor.id or appt.patient_id!=patient_id:return error("VALIDATION_ERROR","Appointment is not assigned to this doctor and patient",400)
    item=Prescription(patient_id=patient_id,doctor_id=doctor.id,appointment_id=appointment_id,medicines=meds,instructions=data.get("instructions"))
    db.session.add(item);create_notification(patient.user.id,"New prescription available","A new prescription has been added to your health records.","PRESCRIPTION");db.session.commit();return jsonify({"prescription":prescription_dict(item)}),201

@prescriptions_bp.get("")
@jwt_required()
def listing():
    user=actor();q=Prescription.query
    if user.role=="PATIENT":q=q.filter_by(patient_id=user.patient.id)
    elif user.role=="DOCTOR":q=q.filter_by(doctor_id=user.doctor.id)
    return jsonify({"prescriptions":[prescription_dict(x) for x in q.all()]})

@prescriptions_bp.get("/<int:item_id>")
@jwt_required()
def detail(item_id):
    item=db.session.get(Prescription,item_id)
    if not item:return error("NOT_FOUND","Prescription not found",404)
    if not allowed(item,actor()):return error("FORBIDDEN","Not authorized",403)
    return jsonify({"prescription":prescription_dict(item)})

@prescriptions_bp.put("/<int:item_id>")
@role_required("DOCTOR")
def update(item_id):
    item=db.session.get(Prescription,item_id)
    if not item:return error("NOT_FOUND","Prescription not found",404)
    if item.doctor_id!=actor().doctor.id:return error("FORBIDDEN","Not authorized",403)
    data=request.get_json(silent=True) or {}
    if "medicines" in data and (not isinstance(data["medicines"],list) or not data["medicines"]):return error("VALIDATION_ERROR","medicines must be a non-empty list",400)
    for key in ("medicines","instructions"):
        if key in data:setattr(item,key,data[key])
    db.session.commit();return jsonify({"prescription":prescription_dict(item)})
