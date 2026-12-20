import os
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from flask import Blueprint, current_app, jsonify, request, send_file
from werkzeug.utils import secure_filename
from flask_jwt_extended import jwt_required
from ..extensions import db
from ..models import MedicalRecord, Patient
from ..utils.api import actor, doctor_can_access, error, record_dict
from ..utils.decorators import role_required

records_bp = Blueprint("records", __name__)
ALLOWED_FILES = {"pdf": {"application/pdf"}, "jpg": {"image/jpeg"}, "jpeg": {"image/jpeg"}, "png": {"image/png"}}

def allowed(item, user):
    return user.role == "ADMIN" or (user.role == "PATIENT" and item.patient_id == user.patient.id) or (user.role == "DOCTOR" and doctor_can_access(user.doctor.id, item.patient_id))

@records_bp.post("")
@role_required("DOCTOR", "ADMIN")
def create():
    data = request.get_json(silent=True) or {}; user = actor(); patient_id = data.get("patient_id")
    if not patient_id or not data.get("title") or not data.get("record_type"): return error("VALIDATION_ERROR", "patient_id, title, and record_type are required", 400)
    if not db.session.get(Patient, patient_id): return error("NOT_FOUND", "Patient not found", 404)
    if user.role == "DOCTOR" and not doctor_can_access(user.doctor.id, patient_id): return error("FORBIDDEN", "No authorized care relationship", 403)
    item = MedicalRecord(patient_id=patient_id, doctor_id=user.doctor.id if user.role == "DOCTOR" else data.get("doctor_id"), title=data["title"], record_type=data["record_type"], description=data.get("description"))
    db.session.add(item); db.session.commit(); return jsonify({"record": record_dict(item)}), 201

@records_bp.get("")
@jwt_required()
def listing():
    user=actor(); query=MedicalRecord.query
    if user.role=="PATIENT": query=query.filter_by(patient_id=user.patient.id)
    elif user.role=="DOCTOR": query=query.join(Patient).join(Patient.appointments).filter_by(doctor_id=user.doctor.id)
    return jsonify({"records": [record_dict(x) for x in query.distinct().all()]})

@records_bp.get("/<int:record_id>")
@jwt_required()
def detail(record_id):
    item=db.session.get(MedicalRecord,record_id)
    if not item:return error("NOT_FOUND","Medical record not found",404)
    if not allowed(item,actor()):return error("FORBIDDEN","Not authorized",403)
    return jsonify({"record":record_dict(item)})

@records_bp.put("/<int:record_id>")
@role_required("DOCTOR", "ADMIN")
def update(record_id):
    item=db.session.get(MedicalRecord,record_id)
    if not item:return error("NOT_FOUND","Medical record not found",404)
    if not allowed(item,actor()):return error("FORBIDDEN","Not authorized",403)
    for key in ("title","description","record_type"):
        if key in (request.get_json(silent=True) or {}): setattr(item,key,request.json[key])
    db.session.commit();return jsonify({"record":record_dict(item)})

@records_bp.delete("/<int:record_id>")
@role_required("DOCTOR", "ADMIN")
def delete(record_id):
    item=db.session.get(MedicalRecord,record_id)
    if not item:return error("NOT_FOUND","Medical record not found",404)
    if not allowed(item,actor()):return error("FORBIDDEN","Not authorized",403)
    db.session.delete(item);db.session.commit();return "",204

@records_bp.get("/patients/<int:patient_id>/medical-records")
@jwt_required()
def patient_records(patient_id):
    user=actor()
    if not (user.role=="ADMIN" or (user.role=="PATIENT" and user.patient.id==patient_id) or (user.role=="DOCTOR" and doctor_can_access(user.doctor.id,patient_id))): return error("FORBIDDEN","Not authorized",403)
    return jsonify({"records":[record_dict(x) for x in MedicalRecord.query.filter_by(patient_id=patient_id).all()]})

@records_bp.post("/<int:record_id>/file")
@jwt_required()
def upload_file(record_id):
    item=db.session.get(MedicalRecord,record_id)
    if not item:return error("NOT_FOUND","Medical record not found",404)
    if not allowed(item,actor()):return error("FORBIDDEN","Not authorized",403)
    file=request.files.get("file")
    if not file or not file.filename:return error("VALIDATION_ERROR","A file is required",400)
    safe_name=secure_filename(file.filename); extension=safe_name.rsplit(".",1)[-1].lower() if "." in safe_name else ""
    if not safe_name or extension not in ALLOWED_FILES or file.mimetype not in ALLOWED_FILES[extension]:return error("UNSUPPORTED_FILE","Only PDF, JPG, JPEG, and PNG files are allowed",415)
    root=Path(current_app.config["UPLOAD_FOLDER"]);root.mkdir(parents=True,exist_ok=True)
    stored_name=f"{uuid4().hex}.{extension}"; target=root/stored_name
    file.save(target); size=target.stat().st_size
    if size > current_app.config["MAX_CONTENT_LENGTH"]: target.unlink(missing_ok=True);return error("FILE_TOO_LARGE","File exceeds the upload size limit",413)
    old=Path(item.file_path) if item.file_path else None
    item.file_path=stored_name;item.file_name=safe_name;item.file_type=file.mimetype;item.file_size=size;item.uploaded_at=datetime.now(timezone.utc);db.session.commit()
    if old and old.parent==root:old.unlink(missing_ok=True)
    return jsonify({"file":record_dict(item)["file"]}),201

@records_bp.get("/<int:record_id>/file")
@jwt_required()
def download_file(record_id):
    item=db.session.get(MedicalRecord,record_id)
    if not item or not item.file_path:return error("NOT_FOUND","File not found",404)
    if not allowed(item,actor()):return error("FORBIDDEN","Not authorized",403)
    target=Path(current_app.config["UPLOAD_FOLDER"])/Path(item.file_path).name
    if not target.is_file():return error("NOT_FOUND","File not found",404)
    return send_file(target,download_name=item.file_name,as_attachment=False,mimetype=item.file_type)

@records_bp.delete("/<int:record_id>/file")
@jwt_required()
def delete_file(record_id):
    item=db.session.get(MedicalRecord,record_id)
    if not item or not item.file_path:return error("NOT_FOUND","File not found",404)
    if not allowed(item,actor()):return error("FORBIDDEN","Not authorized",403)
    target=Path(current_app.config["UPLOAD_FOLDER"])/Path(item.file_path).name;target.unlink(missing_ok=True)
    item.file_path=item.file_name=item.file_type=item.file_size=item.uploaded_at=None;db.session.commit();return "",204
