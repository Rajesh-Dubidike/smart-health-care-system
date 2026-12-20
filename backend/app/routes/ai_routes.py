from datetime import datetime, timezone
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from ..extensions import db
from ..models import Symptom, SymptomAnalysis
from ..services.ai_service import analyze
from ..utils.api import actor, error
from ..utils.decorators import role_required
ai_bp=Blueprint("ai",__name__)
@ai_bp.get("/symptoms")
@jwt_required()
def symptoms():return jsonify({"symptoms":[{"id":x.id,"name":x.name,"description":x.description} for x in Symptom.query.order_by(Symptom.name).all()]})
@ai_bp.post("/symptom-analysis")
@role_required("PATIENT")
def symptom_analysis():
    symptoms=(request.get_json(silent=True) or {}).get("symptoms")
    if not isinstance(symptoms,list) or not symptoms:return error("VALIDATION_ERROR","symptoms must be a non-empty list",400)
    try:result=analyze(symptoms)
    except ValueError as exc:return error("VALIDATION_ERROR",str(exc),400)
    item=SymptomAnalysis(patient_id=actor().patient.id,selected_symptoms=symptoms,risk_level=result["risk_level"],result=result);db.session.add(item);db.session.commit()
    return jsonify({**result,"timestamp":item.created_at.isoformat(),"analysis_id":item.id}),201
