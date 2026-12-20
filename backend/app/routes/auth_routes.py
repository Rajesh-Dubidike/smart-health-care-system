from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from marshmallow import ValidationError
from ..extensions import db
from ..models import User
from ..schemas.auth import DoctorRegisterSchema, LoginSchema, PatientRegisterSchema
from ..services.auth_service import register_doctor, register_patient, tokens_for

auth_bp = Blueprint("auth", __name__)


def _json_body(schema):
    return schema.load(request.get_json(silent=True) or {})


@auth_bp.post("/register/patient")
def patient_registration():
    try:
        user = register_patient(_json_body(PatientRegisterSchema()))
    except ValidationError as error:
        return jsonify({"error": "Validation failed", "details": error.messages}), 400
    except ValueError as error:
        return jsonify({"error": str(error)}), 409
    return jsonify({"user": user.public_dict(), **tokens_for(user)}), 201


@auth_bp.post("/register/doctor")
def doctor_registration():
    try:
        user = register_doctor(_json_body(DoctorRegisterSchema()))
    except ValidationError as error:
        return jsonify({"error": "Validation failed", "details": error.messages}), 400
    except ValueError as error:
        return jsonify({"error": str(error)}), 409
    return jsonify({"user": user.public_dict(), **tokens_for(user)}), 201


@auth_bp.post("/login")
def login():
    try:
        data = _json_body(LoginSchema())
    except ValidationError as error:
        return jsonify({"error": "Validation failed", "details": error.messages}), 400
    user = User.query.filter_by(email=data["email"].lower()).first()
    if not user or not user.check_password(data["password"]):
        return jsonify({"error": "Invalid email or password"}), 401
    return jsonify({"user": user.public_dict(), **tokens_for(user)})


@auth_bp.post("/refresh")
@jwt_required(refresh=True)
def refresh():
    user = db.session.get(User, int(get_jwt_identity()))
    if not user:
        return jsonify({"error": "Resource not found"}), 404
    return jsonify({"access_token": tokens_for(user)["access_token"]})


@auth_bp.get("/me")
@jwt_required()
def current_user():
    user = db.session.get(User, int(get_jwt_identity()))
    if not user:
        return jsonify({"error": "Resource not found"}), 404
    return jsonify({"user": user.public_dict()})
