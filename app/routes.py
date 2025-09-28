# app/routes.py
from flask import render_template, url_for, flash, redirect, request, Blueprint
from app import db, bcrypt
from app.forms import RegistrationForm, LoginForm, PatientForm, VisitForm, ChecklistForm
from app.models import User, Patient, Visit, Checklist
from flask_login import login_user, current_user, logout_user, login_required
from sqlalchemy import func

main = Blueprint('main', __name__, static_folder='static')

# --- Authentication Routes ---
@main.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user = User(fullname=form.fullname.data, license_number=form.license_number.data, password=hashed_password)
        db.session.add(user)
        db.session.commit()
        flash('Your account has been created! You are now able to log in', 'success')
        return redirect(url_for('main.login'))
    return render_template('register.html', title='Register', form=form)

@main.route("/", methods=['GET', 'POST'])
@main.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(license_number=form.license_number.data).first()
        if user and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('main.dashboard'))
        else:
            flash('Login Unsuccessful. Please check license number and password', 'danger')
    return render_template('login.html', title='Login', form=form)

@main.route("/logout")
def logout():
    logout_user()
    return redirect(url_for('main.login'))

# --- Main Application Routes ---
@main.route("/dashboard")
@login_required
def dashboard():
    patients = Patient.query.filter_by(user_id=current_user.id).order_by(Patient.registration_date.desc()).all()
    return render_template('dashboard.html', title='Dashboard', patients=patients)

@main.route("/patient/new", methods=['GET', 'POST'])
@login_required
def add_patient():
    form = PatientForm()
    if form.validate_on_submit():
        patient = Patient(full_name=form.full_name.data, date_of_birth=form.date_of_birth.data, clinician=current_user)
        db.session.add(patient)
        db.session.commit()
        flash('Patient has been successfully registered!', 'success')
        return redirect(url_for('main.dashboard'))
    return render_template('add_patient.html', title='Register Patient', form=form)

@main.route("/patient/<int:patient_id>", methods=['GET', 'POST'])
@login_required
def patient_detail(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    # Ensure clinician can only view their own patients
    if patient.clinician != current_user:
        abort(403)
    
    form = VisitForm()
    if form.validate_on_submit():
        # High Risk Logic
        is_high_risk = False
        if form.bp_systolic.data > 140 or form.bp_diastolic.data > 90:
             is_high_risk = True
        
        visit = Visit(bp_systolic=form.bp_systolic.data,
                      bp_diastolic=form.bp_diastolic.data,
                      heart_rate=form.heart_rate.data,
                      notes=form.notes.data,
                      is_high_risk=is_high_risk,
                      patient=patient)
        db.session.add(visit)
        db.session.commit()
        
        if is_high_risk:
            flash('High-Risk Thresholds Met! Please complete the mandatory communication checklist.', 'warning')
            return redirect(url_for('main.complete_checklist', visit_id=visit.id))
        else:
            flash('Routine visit has been recorded.', 'success')
            return redirect(url_for('main.patient_detail', patient_id=patient.id))
            
    visits = Visit.query.filter_by(patient_id=patient.id).order_by(Visit.visit_date.desc()).all()
    return render_template('patient_detail.html', title=patient.full_name, patient=patient, visits=visits, form=form)

@main.route("/checklist/<int:visit_id>", methods=['GET', 'POST'])
@login_required
def complete_checklist(visit_id):
    visit = Visit.query.get_or_404(visit_id)
    # Security check: ensure the visit belongs to a patient of the current user and is high risk
    if visit.patient.clinician != current_user or not visit.is_high_risk:
        abort(403)

    form = ChecklistForm()
    if form.validate_on_submit():
        checklist = Checklist(explanation_given=form.explanation_given.data,
                              management_plan_discussed=form.management_plan_discussed.data,
                              future_visits_outlined=form.future_visits_outlined.data,
                              teach_back_confirmed=form.teach_back_confirmed.data,
                              visit_id=visit.id)
        db.session.add(checklist)
        db.session.commit()
        flash('Checklist completed and saved.', 'success')
        return redirect(url_for('main.patient_detail', patient_id=visit.patient.id))

    return render_template('checklist.html', title='Mandatory Checklist', form=form, visit=visit)

# --- DHO Dashboard Route ---
@main.route("/dho_dashboard")
@login_required # In a real app, you'd add role-based access here
def dho_dashboard():
    total_patients = db.session.query(func.count(Patient.id)).scalar()
    total_visits = db.session.query(func.count(Visit.id)).scalar()
    high_risk_visits = db.session.query(func.count(Visit.id)).filter(Visit.is_high_risk == True).scalar()
    checklists_completed = db.session.query(func.count(Checklist.id)).scalar()

    high_risk_percentage = (high_risk_visits / total_visits * 100) if total_visits > 0 else 0
    completion_rate = (checklists_completed / high_risk_visits * 100) if high_risk_visits > 0 else 0

    stats = {
        'total_patients': total_patients,
        'total_visits': total_visits,
        'high_risk_visits': high_risk_visits,
        'checklists_completed': checklists_completed,
        'high_risk_percentage': round(high_risk_percentage, 2),
        'completion_rate': round(completion_rate, 2)
    }

    return render_template('dho_dashboard.html', title="DHO Dashboard", stats=stats)