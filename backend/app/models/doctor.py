from ..extensions import db


class Doctor(db.Model):
    __tablename__ = "doctors"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    specialization = db.Column(db.String(120), nullable=False)
    qualification = db.Column(db.String(255))
    license_number = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(30))
    experience = db.Column(db.Integer)
    availability = db.Column(db.Text)
    user = db.relationship("User", back_populates="doctor")
    appointments = db.relationship("Appointment", back_populates="doctor", foreign_keys="Appointment.doctor_id")
    prescriptions = db.relationship("Prescription", back_populates="doctor", foreign_keys="Prescription.doctor_id")
