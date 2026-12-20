from ..extensions import db


class Disease(db.Model):
    __tablename__ = "diseases"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False, unique=True)
    description = db.Column(db.Text)
    risk_level = db.Column(db.String(20), nullable=False)
