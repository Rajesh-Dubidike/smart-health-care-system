from io import BytesIO
from app.extensions import db
from app.models import MedicalRecord, Notification
from tests.test_phase2_features import header, register

def test_record_upload_validation_and_patient_ownership(client, app):
    first=register(client,"patient","upload-one@example.com"); second=register(client,"patient","upload-two@example.com")
    with app.app_context():
        from app.models import User
        record=MedicalRecord(patient_id=User.query.filter_by(email="upload-one@example.com").first().patient.id, record_type="LAB", title="Lab report")
        db.session.add(record);db.session.commit();record_id=record.id
    valid=client.post(f"/api/medical-records/{record_id}/file",headers=header(first["access_token"]),data={"file":(BytesIO(b"%PDF-1.4 demo"),"blood.pdf","application/pdf")},content_type="multipart/form-data")
    assert valid.status_code==201 and valid.get_json()["file"]["file_name"]=="blood.pdf"
    assert client.get(f"/api/medical-records/{record_id}/file",headers=header(second["access_token"])).status_code==403
    bad=client.post(f"/api/medical-records/{record_id}/file",headers=header(first["access_token"]),data={"file":(BytesIO(b"bad"),"virus.exe","application/octet-stream")},content_type="multipart/form-data")
    assert bad.status_code==415
    app.config["MAX_CONTENT_LENGTH"]=5
    oversized=client.post(f"/api/medical-records/{record_id}/file",headers=header(first["access_token"]),data={"file":(BytesIO(b"%PDF-1.4 larger than five bytes"),"large.pdf","application/pdf")},content_type="multipart/form-data")
    assert oversized.status_code==413
    assert client.delete(f"/api/medical-records/{record_id}/file",headers=header(first["access_token"])).status_code==204

def test_notification_api_is_private(client, app):
    first=register(client,"patient","notify-one@example.com"); second=register(client,"patient","notify-two@example.com")
    with app.app_context():
        from app.models import User
        owner=User.query.filter_by(email="notify-one@example.com").first()
        item=Notification(user_id=owner.id,title="Reminder",message="Time to check in",notification_type="REMINDER");db.session.add(item);db.session.commit();item_id=item.id
    listed=client.get("/api/notifications",headers=header(first["access_token"]));assert listed.status_code==200 and listed.get_json()["unread_count"]==1
    assert client.put(f"/api/notifications/{item_id}/read",headers=header(second["access_token"])).status_code==403
    assert client.put(f"/api/notifications/{item_id}/read",headers=header(first["access_token"])).status_code==200
    assert client.delete(f"/api/notifications/{item_id}",headers=header(first["access_token"])).status_code==204
