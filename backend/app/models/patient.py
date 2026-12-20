from ..extensions import db


class Patient(db.Model):
    __tablename__ = "patients"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    date_of_birth = db.Column(db.Date)
    gender = db.Column(db.String(30))
    phone = db.Column(db.String(30))
    address = db.Column(db.Text)
    emergency_contact = db.Column(db.String(160))
    user = db.relationship("User", back_populates="patient")
    appointments = db.relationship("Appointment", back_populates="patient", foreign_keys="Appointment.patient_id")
    medical_records = db.relationship("MedicalRecord", back_populates="patient", foreign_keys="MedicalRecord.patient_id")
    prescriptions = db.relationship("Prescription", back_populates="patient", foreign_keys="Prescription.patient_id")
    reminders = db.relationship("Reminder", back_populates="patient")
    symptom_analyses = db.relationship("SymptomAnalysis", back_populates="patient")
