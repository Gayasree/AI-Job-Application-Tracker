from marshmallow import Schema, fields, validate

# ----------------------------
# User Registration Schema
# ----------------------------
class RegisterSchema(Schema):
    name = fields.Str(required=True, validate=validate.Length(min=2))
    email = fields.Email(required=True)
    password = fields.Str(required=True, validate=validate.Length(min=6))
    dob = fields.Date(required=True)
    age = fields.Int(required=True)
    skills = fields.List(fields.Str(), required=True)
    role = fields.Str(required=True)

# ----------------------------
# User Output Schema
# ----------------------------
class UserOutSchema(Schema):
    id = fields.Str()
    name = fields.Str()
    email = fields.Email()
    dob = fields.Date()
    age = fields.Int()
    skills = fields.List(fields.Str())
    role = fields.Str()


#----------------------------
# Company Schema
# ----------------------------
class CompanySchema(Schema):
    id = fields.Str(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=2))
    industry = fields.Str()
    location = fields.Str()
    application_link = fields.Url(required=True)
    created_at = fields.DateTime(dump_only=True)

# ----------------------------
# Token Schema
# ----------------------------
class TokenSchema(Schema):
    access_token = fields.Str(required=True)
    token_type = fields.Str(required=True)
