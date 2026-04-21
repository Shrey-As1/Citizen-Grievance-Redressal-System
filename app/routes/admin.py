from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import User, Department, Officer, Grievance, GrievanceCategory
from sqlalchemy import func

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    
    # Summary stats
    stats = {
        'total_grievances': Grievance.query.count(),
        'open_grievances': Grievance.query.filter(Grievance.status != 'Closed').count(),
        'resolved_grievances': Grievance.query.filter_by(status='Resolved').count(),
        'total_citizens': User.query.filter_by(role='citizen').count(),
        'total_officers': User.query.filter_by(role='officer').count(),
        'total_departments': Department.query.count()
    }
    
    # Recent activity
    recent_grievances = Grievance.query.order_by(Grievance.submitted_at.desc()).limit(10).all()
    
    return render_template('admin/dashboard.html', stats=stats, recent_grievances=recent_grievances)

@admin_bp.route('/departments', methods=['GET', 'POST'])
@login_required
def departments():
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        
        if Department.query.filter_by(name=name).first():
            flash('Department already exists.', 'danger')
        else:
            new_dept = Department(name=name, description=description)
            db.session.add(new_dept)
            db.session.commit()
            flash('Department added successfully.', 'success')
            
    depts = Department.query.all()
    return render_template('admin/departments.html', departments=depts)

@admin_bp.route('/officers', methods=['GET', 'POST'])
@login_required
def officers():
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        password = request.form.get('password')
        dept_id = request.form.get('department_id')
        designation = request.form.get('designation')
        
        # Create user account
        user = User(name=name, email=email, phone=phone, role='officer', is_verified=True)
        user.set_password(password)
        db.session.add(user)
        db.session.flush()
        
        # Create officer profile
        officer = Officer(user_id=user.id, department_id=dept_id, designation=designation)
        db.session.add(officer)
        db.session.commit()
        flash('Officer account created successfully.', 'success')
        
    depts = Department.query.all()
    officer_list = Officer.query.all()
    return render_template('admin/officers.html', departments=depts, officers=officer_list)

@admin_bp.route('/assign-grievance/<int:id>', methods=['GET', 'POST'])
@login_required
def assign_grievance(id):
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    
    grievance = Grievance.query.get_or_404(id)
    
    if request.method == 'POST':
        officer_id = request.form.get('officer_id')
        grievance.assigned_officer_id = officer_id
        grievance.status = 'Assigned'
        db.session.commit()
        flash('Grievance assigned successfully.', 'success')
        return redirect(url_for('admin.dashboard'))
        
    officers = Officer.query.all()
    return render_template('admin/assign_grievance.html', grievance=grievance, officers=officers)

@admin_bp.route('/profile')
@login_required
def profile():
    return render_template('admin/profile.html')

@admin_bp.route('/export/grievances')
@login_required
def export_csv():
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    
    import csv
    from io import StringIO
    from flask import Response
    
    si = StringIO()
    cw = csv.writer(si)
    
    grievances = Grievance.query.all()
    cw.writerow(['Ticket ID', 'Title', 'Citizen', 'Department', 'Status', 'Submitted At'])
    
    for g in grievances:
        cw.writerow([g.ticket_id, g.title, g.citizen.name, g.department.name if g.department else 'N/A', g.status, g.submitted_at])
    
    output = si.getvalue()
    return Response(
        output,
        mimetype="text/csv",
        headers={"Content-disposition": "attachment; filename=grievances_report.csv"}
    )
