# app/models.py
from datetime import datetime
from app import db, login_manager
from flask_login import UserMixin

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(100), nullable=False)
    license_number = db.Column(db.String(20), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    patients = db.relationship('Patient', backref='clinician', lazy=True)

class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    registration_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    visits = db.relationship('Visit', backref='patient', lazy=True, cascade="all, delete-orphan")

class Visit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    visit_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    bp_systolic = db.Column(db.Integer, nullable=False)
    bp_diastolic = db.Column(db.Integer, nullable=False)
    heart_rate = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text, nullable=True)
    is_high_risk = db.Column(db.Boolean, default=False, nullable=False)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    checklist = db.relationship('Checklist', backref='visit', uselist=False, cascade="all, delete-orphan")

class Checklist(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    explanation_given = db.Column(db.Boolean, default=False)
    management_plan_discussed = db.Column(db.Boolean, default=False)
    future_visits_outlined = db.Column(db.Boolean, default=False)
    teach_back_confirmed = db.Column(db.Boolean, default=False)
    completion_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    visit_id = db.Column(db.Integer, db.ForeignKey('visit.id'), nullable=False, unique=True)