from flask_jwt_extended import create_access_token, create_refresh_token
from sqlalchemy import func
from ..extensions import db
from ..models import Doctor, Patient, User


def tokens_for(user):
    claims = {"role": user.role}
    identity = str(user.id)
    return {
        "access_token": create_access_token(identity=identity, additional_claims=claims),
        "refresh_token": create_refresh_token(identity=identity, additional_claims=claims),
    }


def register_patient(data):
    _ensure_email_unused(data["email"])
    user = User(name=data["name"], email=data["email"].lower(), role="PATIENT")
    user.set_password(data["password"])
    patient = Patient(
        user=user, date_of_birth=data.get("date_of_birth"), gender=data.get("gender"),
        phone=data.get("phone"), address=data.get("address"), emergency_contact=data.get("emergency_contact"),
    )
    db.session.add(patient)
    db.session.commit()
    return user


def register_doctor(data):
    _ensure_email_unused(data["email"])
    if Doctor.query.filter_by(license_number=data["license_number"]).first():
        raise ValueError("License number is already registered")
    user = User(name=data["name"], email=data["email"].lower(), role="DOCTOR")
    user.set_password(data["password"])
    doctor = Doctor(
        user=user, specialization=data["specialization"], license_number=data["license_number"],
        qualification=data.get("qualification"), phone=data.get("phone"),
        experience=data.get("experience"), availability=data.get("availability"),
    )
    db.session.add(doctor)
    db.session.commit()
    return user


def _ensure_email_unused(email):
    if User.query.filter(func.lower(User.email) == email.lower()).first():
        raise ValueError("Email is already registered")
