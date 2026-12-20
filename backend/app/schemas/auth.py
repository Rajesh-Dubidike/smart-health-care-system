from marshmallow import Schema, fields, validate


class RegisterBaseSchema(Schema):
    name = fields.Str(required=True, validate=validate.Length(min=2, max=120))
    email = fields.Email(required=True)
    password = fields.Str(required=True, load_only=True, validate=validate.Length(min=8, max=128))
    phone = fields.Str(validate=validate.Length(max=30))


class PatientRegisterSchema(RegisterBaseSchema):
    date_of_birth = fields.Date(allow_none=True)
    gender = fields.Str(validate=validate.Length(max=30))
    address = fields.Str(validate=validate.Length(max=2000))
    emergency_contact = fields.Str(validate=validate.Length(max=160))


class DoctorRegisterSchema(RegisterBaseSchema):
    specialization = fields.Str(required=True, validate=validate.Length(min=2, max=120))
    qualification = fields.Str(validate=validate.Length(max=255))
    license_number = fields.Str(required=True, validate=validate.Length(min=3, max=100))
    experience = fields.Int(validate=validate.Range(min=0, max=80))
    availability = fields.Str(validate=validate.Length(max=5000))


class LoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.Str(required=True, load_only=True, validate=validate.Length(min=1, max=128))
