from flask import Blueprint, jsonify, request
from ..extensions import db
from ..models import Appointment, Doctor, MedicalRecord, Patient, Symptom
from ..utils.api import appointment_dict, error, record_dict
from ..utils.decorators import role_required
admin_bp=Blueprint("admin",__name__)
@admin_bp.get("/doctors")
@role_required("ADMIN")
def doctors():return jsonify({"doctors":[{"id":x.id,"name":x.user.name,"specialization":x.specialization,"license_number":x.license_number} for x in Doctor.query.all()]})
@admin_bp.get("/doctors/<int:item_id>")
@role_required("ADMIN")
def doctor(item_id):
    x=db.session.get(Doctor,item_id)
    if not x:return error("NOT_FOUND","Doctor not found",404)
    return jsonify({"doctor":{"id":x.id,"name":x.user.name,"specialization":x.specialization}})
@admin_bp.put("/doctors/<int:item_id>")
@role_required("ADMIN")
def update_doctor(item_id):
    x=db.session.get(Doctor,item_id)
    if not x:return error("NOT_FOUND","Doctor not found",404)
    for k in ("specialization","qualification","phone","experience","availability"):
        if k in (request.get_json(silent=True) or {}):setattr(x,k,request.json[k])
    db.session.commit();return jsonify({"id":x.id})
@admin_bp.delete("/doctors/<int:item_id>")
@role_required("ADMIN")
def delete_doctor(item_id):
    x=db.session.get(Doctor,item_id)
    if not x:return error("NOT_FOUND","Doctor not found",404)
    db.session.delete(x.user);db.session.commit();return "",204
@admin_bp.get("/patients")
@role_required("ADMIN")
def patients():return jsonify({"patients":[{"id":x.id,"name":x.user.name,"email":x.user.email} for x in Patient.query.all()]})
@admin_bp.get("/patients/<int:item_id>")
@role_required("ADMIN")
def patient(item_id):
    x=db.session.get(Patient,item_id)
    if not x:return error("NOT_FOUND","Patient not found",404)
    return jsonify({"patient":{"id":x.id,"name":x.user.name,"email":x.user.email}})
@admin_bp.put("/patients/<int:item_id>")
@role_required("ADMIN")
def update_patient(item_id):
    x=db.session.get(Patient,item_id)
    if not x:return error("NOT_FOUND","Patient not found",404)
    for k in ("phone","address","gender","emergency_contact"):
        if k in (request.get_json(silent=True) or {}):setattr(x,k,request.json[k])
    db.session.commit();return jsonify({"id":x.id})
@admin_bp.get("/appointments")
@role_required("ADMIN")
def appointments():return jsonify({"appointments":[appointment_dict(x) for x in Appointment.query.all()]})
@admin_bp.put("/appointments/<int:item_id>/status")
@role_required("ADMIN")
def appointment_status(item_id):
    x=db.session.get(Appointment,item_id);status=(request.get_json(silent=True) or {}).get("status")
    if not x:return error("NOT_FOUND","Appointment not found",404)
    if status not in {"PENDING","CONFIRMED","COMPLETED","CANCELLED","RESCHEDULED"}:return error("VALIDATION_ERROR","Invalid appointment status",400)
    x.status=status;db.session.commit();return jsonify({"appointment":appointment_dict(x)})
@admin_bp.get("/medical-records")
@role_required("ADMIN")
def records():return jsonify({"records":[record_dict(x) for x in MedicalRecord.query.all()]})
@admin_bp.post("/symptoms")
@role_required("ADMIN")
def add_symptom():
    data=request.get_json(silent=True) or {}
    if not data.get("name"):return error("VALIDATION_ERROR","name is required",400)
    if Symptom.query.filter_by(name=data["name"]).first():return error("CONFLICT","Symptom already exists",409)
    x=Symptom(name=data["name"],description=data.get("description"));db.session.add(x);db.session.commit();return jsonify({"symptom":{"id":x.id,"name":x.name}}),201
@admin_bp.put("/symptoms/<int:item_id>")
@role_required("ADMIN")
def update_symptom(item_id):
    x=db.session.get(Symptom,item_id)
    if not x:return error("NOT_FOUND","Symptom not found",404)
    for k in ("name","description"):
        if k in (request.get_json(silent=True) or {}):setattr(x,k,request.json[k])
    db.session.commit();return jsonify({"symptom":{"id":x.id,"name":x.name}})
@admin_bp.delete("/symptoms/<int:item_id>")
@role_required("ADMIN")
def delete_symptom(item_id):
    x=db.session.get(Symptom,item_id)
    if not x:return error("NOT_FOUND","Symptom not found",404)
    db.session.delete(x);db.session.commit();return "",204
