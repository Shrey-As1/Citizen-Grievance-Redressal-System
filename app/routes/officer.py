from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Grievance, GrievanceStatusHistory, Officer, Notification
from datetime import datetime

officer_bp = Blueprint('officer', __name__)

@officer_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'officer':
        return redirect(url_for('index'))
    
    officer = Officer.query.filter_by(user_id=current_user.id).first()
    if not officer:
        flash('Officer profile not found.', 'danger')
        return redirect(url_for('index'))
        
    grievances = Grievance.query.filter_by(assigned_officer_id=officer.id).order_by(Grievance.updated_at.desc()).all()
    
    stats = {
        'assigned': len([g for g in grievances if g.status in ['Assigned', 'Under Review']]),
        'in_progress': len([g for g in grievances if g.status == 'In Progress']),
        'resolved': len([g for g in grievances if g.status == 'Resolved'])
    }
    
    return render_template('officer/dashboard.html', grievances=grievances, stats=stats)

@officer_bp.route('/grievance/<int:id>', methods=['GET', 'POST'])
@login_required
def grievance_detail(id):
    if current_user.role != 'officer':
        return redirect(url_for('index'))
    
    officer = Officer.query.filter_by(user_id=current_user.id).first()
    grievance = Grievance.query.get_or_404(id)
    
    if grievance.assigned_officer_id != officer.id:
        flash('This grievance is not assigned to you.', 'warning')
        return redirect(url_for('officer.dashboard'))
    
    if request.method == 'POST':
        new_status = request.form.get('status')
        remarks = request.form.get('remarks')
        old_status = grievance.status
        
        grievance.status = new_status
        if new_status == 'Resolved':
            grievance.resolved_at = datetime.utcnow()
        
        # Log history
        history = GrievanceStatusHistory(
            grievance_id=id,
            old_status=old_status,
            new_status=new_status,
            remarks=remarks,
            changed_by=current_user.id
        )
        db.session.add(history)
        
        # Notify citizen
        notification = Notification(
            user_id=grievance.citizen_id,
            grievance_id=id,
            message=f"Your grievance {grievance.ticket_id} status has been updated to {new_status}."
        )
        db.session.add(notification)
        
        db.session.commit()
        flash('Grievance status updated successfully.', 'success')
        return redirect(url_for('officer.grievance_detail', id=id))
        
    history = GrievanceStatusHistory.query.filter_by(grievance_id=id).order_by(GrievanceStatusHistory.changed_at.desc()).all()
    return render_template('officer/grievance_detail.html', grievance=grievance, history=history)

@officer_bp.route('/profile')
@login_required
def profile():
    return render_template('officer/profile.html')
