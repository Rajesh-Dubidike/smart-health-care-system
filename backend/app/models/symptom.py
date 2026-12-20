from datetime import datetime, timezone
from ..extensions import db


class Symptom(db.Model):
    __tablename__ = "symptoms"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)
    description = db.Column(db.Text)


class SymptomAnalysis(db.Model):
    __tablename__ = "symptom_analyses"
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id"), nullable=False)
    selected_symptoms = db.Column(db.JSON, nullable=False)
    risk_level = db.Column(db.String(20), nullable=False)
    result = db.Column(db.JSON, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    patient = db.relationship("Patient", back_populates="symptom_analyses")
