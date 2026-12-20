from datetime import datetime
from flask import Blueprint, jsonify, request
from ..extensions import db
from ..models import Reminder
from ..utils.api import actor, error, reminder_dict
from ..utils.decorators import role_required
from ..services.notification_service import create_notification

reminders_bp=Blueprint("reminders",__name__)
TYPES={"MEDICINE","APPOINTMENT","FOLLOW_UP","HEALTH_CHECK"}
def owned(item):return item and item.patient_id==actor().patient.id
def parse(data):
    if not data.get("title") or data.get("reminder_type") not in TYPES or not data.get("reminder_datetime"):raise ValueError("title, valid reminder_type, and reminder_datetime are required")
    try:data["reminder_datetime"]=datetime.fromisoformat(data["reminder_datetime"])
    except (TypeError,ValueError):raise ValueError("reminder_datetime must be ISO-8601")
    return data
@reminders_bp.post("")
@role_required("PATIENT")
def create():
    try:data=parse(request.get_json(silent=True) or {})
    except ValueError as e:return error("VALIDATION_ERROR",str(e),400)
    item=Reminder(patient_id=actor().patient.id,title=data["title"],description=data.get("description"),reminder_type=data["reminder_type"],reminder_datetime=data["reminder_datetime"]);db.session.add(item);create_notification(actor().id,"New health reminder","New health reminder created.","REMINDER");db.session.commit();return jsonify({"reminder":reminder_dict(item)}),201
@reminders_bp.get("")
@role_required("PATIENT")
def listing():return jsonify({"reminders":[reminder_dict(x) for x in Reminder.query.filter_by(patient_id=actor().patient.id).all()]})
@reminders_bp.get("/<int:item_id>")
@role_required("PATIENT")
def detail(item_id):
    item=db.session.get(Reminder,item_id)
    if not item:return error("NOT_FOUND","Reminder not found",404)
    if not owned(item):return error("FORBIDDEN","Not authorized",403)
    return jsonify({"reminder":reminder_dict(item)})
@reminders_bp.put("/<int:item_id>")
@role_required("PATIENT")
def update(item_id):
    item=db.session.get(Reminder,item_id)
    if not item:return error("NOT_FOUND","Reminder not found",404)
    if not owned(item):return error("FORBIDDEN","Not authorized",403)
    data=request.get_json(silent=True) or {}
    if "reminder_datetime" in data:
        try:data["reminder_datetime"]=datetime.fromisoformat(data["reminder_datetime"])
        except ValueError:return error("VALIDATION_ERROR","reminder_datetime must be ISO-8601",400)
    if "reminder_type" in data and data["reminder_type"] not in TYPES:return error("VALIDATION_ERROR","Invalid reminder_type",400)
    for k in ("title","description","reminder_type","reminder_datetime","is_completed"):
        if k in data:setattr(item,k,data[k])
    db.session.commit();return jsonify({"reminder":reminder_dict(item)})
@reminders_bp.put("/<int:item_id>/complete")
@role_required("PATIENT")
def complete(item_id):
    item=db.session.get(Reminder,item_id)
    if not item:return error("NOT_FOUND","Reminder not found",404)
    if not owned(item):return error("FORBIDDEN","Not authorized",403)
    item.is_completed=True;db.session.commit();return jsonify({"reminder":reminder_dict(item)})
@reminders_bp.delete("/<int:item_id>")
@role_required("PATIENT")
def delete(item_id):
    item=db.session.get(Reminder,item_id)
    if not item:return error("NOT_FOUND","Reminder not found",404)
    if not owned(item):return error("FORBIDDEN","Not authorized",403)
    db.session.delete(item);db.session.commit();return "",204
