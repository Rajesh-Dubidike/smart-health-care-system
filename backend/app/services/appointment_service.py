from ..extensions import db
from ..models import Appointment, Doctor


ACTIVE_STATUSES = {"PENDING", "CONFIRMED", "RESCHEDULED"}
ALL_STATUSES = ACTIVE_STATUSES | {"COMPLETED", "CANCELLED"}


def conflict(doctor_id, appointment_date, appointment_time, excluding=None):
    query = Appointment.query.filter_by(doctor_id=doctor_id, appointment_date=appointment_date, appointment_time=appointment_time)
    if excluding:
        query = query.filter(Appointment.id != excluding)
    return query.filter(Appointment.status.in_(ACTIVE_STATUSES)).first()


def create_appointment(patient_id, data):
    if not db.session.get(Doctor, data["doctor_id"]):
        raise LookupError("Doctor not found")
    if conflict(data["doctor_id"], data["appointment_date"], data["appointment_time"]):
        raise ValueError("This doctor already has an appointment at that time")
    item = Appointment(patient_id=patient_id, **data)
    db.session.add(item); db.session.commit()
    return item
