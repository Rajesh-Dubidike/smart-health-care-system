from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from ..extensions import db
from ..models import Notification
from ..utils.api import actor, error, iso

notifications_bp=Blueprint("notifications",__name__)
def data(item): return {"id":item.id,"title":item.title,"message":item.message,"notification_type":item.notification_type,"is_read":item.is_read,"created_at":iso(item.created_at)}
@notifications_bp.get("")
@jwt_required()
def listing():
    items=Notification.query.filter_by(user_id=actor().id).order_by(Notification.created_at.desc()).all()
    return jsonify({"notifications":[data(x) for x in items],"unread_count":sum(not x.is_read for x in items)})
@notifications_bp.put("/<int:item_id>/read")
@jwt_required()
def read(item_id):
    item=db.session.get(Notification,item_id)
    if not item:return error("NOT_FOUND","Notification not found",404)
    if item.user_id!=actor().id:return error("FORBIDDEN","Not authorized",403)
    item.is_read=True;db.session.commit();return jsonify({"notification":data(item)})
@notifications_bp.put("/read-all")
@jwt_required()
def read_all():
    Notification.query.filter_by(user_id=actor().id,is_read=False).update({"is_read":True});db.session.commit();return "",204
@notifications_bp.delete("/<int:item_id>")
@jwt_required()
def delete(item_id):
    item=db.session.get(Notification,item_id)
    if not item:return error("NOT_FOUND","Notification not found",404)
    if item.user_id!=actor().id:return error("FORBIDDEN","Not authorized",403)
    db.session.delete(item);db.session.commit();return "",204
