# app/forms.py
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, IntegerField, DateField, TextAreaField
from wtforms.validators import DataRequired, Length, EqualTo, NumberRange, ValidationError
from app.models import User

class RegistrationForm(FlaskForm):
    fullname = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    license_number = StringField('Medical License Number', validators=[DataRequired(), Length(min=4, max=20)])
    password = PasswordField('Password', validators=[DataRequired()])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Sign Up')

    def validate_license_number(self, license_number):
        user = User.query.filter_by(license_number=license_number.data).first()
        if user:
            raise ValidationError('That license number is already registered.')

class LoginForm(FlaskForm):
    license_number = StringField('Medical License Number', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Login')

class PatientForm(FlaskForm):
    full_name = StringField('Full Name', validators=[DataRequired()])
    date_of_birth = DateField('Date of Birth', format='%Y-%m-%d', validators=[DataRequired()])
    submit = SubmitField('Register Patient')

class VisitForm(FlaskForm):
    bp_systolic = IntegerField('Blood Pressure (Systolic)', validators=[DataRequired(), NumberRange(min=50, max=300)])
    bp_diastolic = IntegerField('Blood Pressure (Diastolic)', validators=[DataRequired(), NumberRange(min=30, max=200)])
    heart_rate = IntegerField('Heart Rate (bpm)', validators=[DataRequired(), NumberRange(min=30, max=250)])
    notes = TextAreaField('Clinical Notes (Optional)')
    submit = SubmitField('Add Visit Record')

class ChecklistForm(FlaskForm):
    explanation_given = BooleanField('1. Condition and its risks explained in clear terms.')
    management_plan_discussed = BooleanField('2. Available management plans and medications discussed.')
    future_visits_outlined = BooleanField('3. What to expect at future visits was outlined.')
    teach_back_confirmed = BooleanField('4. Teach-Back Confirmed: Patient explained their understanding back to you.')
    submit = SubmitField('Complete & Save Checklist')