from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User
from app.services.otp_service import OTPService

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/citizen/login', methods=['GET', 'POST'])
def citizen_login():
    if current_user.is_authenticated:
        return redirect(url_for('citizen.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email, role='citizen').first()
        
        if user and user.check_password(password):
            if not user.is_verified:
                session['pending_user_id'] = user.id
                flash('Please verify your account with OTP first.', 'warning')
                return redirect(url_for('auth.verify_otp'))
            
            login_user(user)
            return redirect(url_for('citizen.dashboard'))
        else:
            flash('Invalid email or password', 'danger')
            
    return render_template('auth/citizen_login.html')

@auth_bp.route('/citizen/register', methods=['GET', 'POST'])
def citizen_register():
    if current_user.is_authenticated:
        return redirect(url_for('citizen.dashboard'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        password = request.form.get('password')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return redirect(url_for('auth.citizen_register'))
        
        user = User(name=name, email=email, phone=phone, role='citizen')
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        # Send OTP
        OTPService.generate_otp(user.id, 'registration')
        session['pending_user_id'] = user.id
        
        flash('Registration successful! Please verify your email with the OTP sent.', 'success')
        return redirect(url_for('auth.verify_otp'))
    
    return render_template('auth/citizen_register.html')

@auth_bp.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    user_id = session.get('pending_user_id')
    if not user_id:
        return redirect(url_for('auth.citizen_login'))
    
    if request.method == 'POST':
        otp_code = request.form.get('otp')
        success, message = OTPService.verify_otp(user_id, otp_code, 'registration')
        
        if success:
            session.pop('pending_user_id')
            flash(message, 'success')
            return redirect(url_for('auth.citizen_login'))
        else:
            flash(message, 'danger')
            
    return render_template('auth/verify_otp.html')

@auth_bp.route('/officer/login', methods=['GET', 'POST'])
def officer_login():
    if current_user.is_authenticated and current_user.role == 'officer':
        return redirect(url_for('officer.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email, role='officer').first()
        
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('officer.dashboard'))
        else:
            flash('Invalid email or password for Officer portal.', 'danger')
            
    return render_template('auth/officer_login.html')

@auth_bp.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if current_user.is_authenticated and current_user.role == 'admin':
        return redirect(url_for('admin.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email, role='admin').first()
        
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Invalid email or password for Admin portal.', 'danger')
            
    return render_template('auth/admin_login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))
