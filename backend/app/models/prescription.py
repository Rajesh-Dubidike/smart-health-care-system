from datetime import datetime, timezone
from ..extensions import db


class Prescription(db.Model):
    __tablename__ = "prescriptions"
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id"), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctors.id"), nullable=False)
    appointment_id = db.Column(db.Integer, db.ForeignKey("appointments.id"))
    # JSON keeps medicine name/dosage/frequency structured and query-safe.
    medicines = db.Column(db.JSON, nullable=False)
    instructions = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    patient = db.relationship("Patient", back_populates="prescriptions", foreign_keys=[patient_id])
    doctor = db.relationship("Doctor", back_populates="prescriptions", foreign_keys=[doctor_id])
    appointment = db.relationship("Appointment", back_populates="prescriptions")
