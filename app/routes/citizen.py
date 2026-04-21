from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app import db
from app.models import Grievance, GrievanceCategory, GrievanceAttachment, GrievanceStatusHistory, Notification, Department
import os
import uuid
from werkzeug.utils import secure_filename
from datetime import datetime

citizen_bp = Blueprint('citizen', __name__)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

@citizen_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'citizen':
        return redirect(url_for('index'))
    
    grievances = Grievance.query.filter_by(citizen_id=current_user.id).order_by(Grievance.submitted_at.desc()).limit(5).all()
    stats = {
        'total': Grievance.query.filter_by(citizen_id=current_user.id).count(),
        'resolved': Grievance.query.filter_by(citizen_id=current_user.id, status='Resolved').count(),
        'pending': Grievance.query.filter_by(citizen_id=current_user.id).filter(Grievance.status.in_(['Submitted', 'Under Review', 'Assigned', 'In Progress'])).count()
    }
    return render_template('citizen/dashboard.html', grievances=grievances, stats=stats)

@citizen_bp.route('/submit-grievance', methods=['GET', 'POST'])
@login_required
def submit_grievance():
    if current_user.role != 'citizen':
        return redirect(url_for('index'))
    
    categories = GrievanceCategory.query.all()
    
    if request.method == 'POST':
        title = request.form.get('title')
        category_id = request.form.get('category_id')
        description = request.form.get('description')
        location = request.form.get('location')
        city = request.form.get('city')
        state = request.form.get('state')
        pincode = request.form.get('pincode')
        
        # Generate ticket ID: CGS-YYYYMMDD-XXXX
        ticket_id = f"CGS-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"
        
        # Auto-assign department based on category (simple mapping for now)
        # In a real app, this would be a config or dynamic
        dept = Department.query.first() # Default to first department for demo
        
        new_grievance = Grievance(
            ticket_id=ticket_id,
            citizen_id=current_user.id,
            category_id=category_id,
            department_id=dept.id if dept else None,
            title=title,
            description=description,
            location_text=location,
            city=city,
            state=state,
            pincode=pincode,
            status='Submitted'
        )
        db.session.add(new_grievance)
        db.session.flush() # Get ID before commit
        
        # Log history
        history = GrievanceStatusHistory(
            grievance_id=new_grievance.id,
            new_status='Submitted',
            remarks='Grievance submitted by citizen.',
            changed_by=current_user.id
        )
        db.session.add(history)
        
        # Handle file upload
        file = request.files.get('attachment')
        if file and file.filename != '' and allowed_file(file.filename):
            filename = secure_filename(f"{ticket_id}_{file.filename}")
            file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            
            attachment = GrievanceAttachment(
                grievance_id=new_grievance.id,
                file_name=filename,
                file_path=filename, # Store relative path
                file_type=file.content_type
            )
            db.session.add(attachment)
            
        db.session.commit()
        flash(f'Grievance submitted successfully! Ticket ID: {ticket_id}', 'success')
        return redirect(url_for('citizen.dashboard'))
        
    return render_template('citizen/submit_grievance.html', categories=categories)

@citizen_bp.route('/my-grievances')
@login_required
def my_grievances():
    grievances = Grievance.query.filter_by(citizen_id=current_user.id).order_by(Grievance.submitted_at.desc()).all()
    return render_template('citizen/my_grievances.html', grievances=grievances)

@citizen_bp.route('/grievance/<int:id>')
@login_required
def grievance_details(id):
    grievance = Grievance.query.get_or_404(id)
    if grievance.citizen_id != current_user.id:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('citizen.dashboard'))
    
    history = GrievanceStatusHistory.query.filter_by(grievance_id=id).order_by(GrievanceStatusHistory.changed_at.desc()).all()
    attachments = GrievanceAttachment.query.filter_by(grievance_id=id).all()
    
    return render_template('citizen/grievance_details.html', grievance=grievance, history=history, attachments=attachments)

@citizen_bp.route('/profile')
@login_required
def profile():
    return render_template('citizen/profile.html')

@citizen_bp.route('/notifications')
@login_required
def notifications():
    notifications = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).all()
    # Mark as read
    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({'is_read': True})
    db.session.commit()
    return render_template('citizen/notifications.html', notifications=notifications)

@citizen_bp.route('/feedback/<int:id>', methods=['GET', 'POST'])
@login_required
def feedback(id):
    grievance = Grievance.query.get_or_404(id)
    if grievance.citizen_id != current_user.id:
        return redirect(url_for('citizen.dashboard'))
    
    if request.method == 'POST':
        rating = request.form.get('rating')
        text = request.form.get('feedback_text')
        
        from app.models import GrievanceFeedback
        feedback = GrievanceFeedback(grievance_id=id, rating=rating, feedback_text=text)
        db.session.add(feedback)
        db.session.commit()
        flash('Thank you for your feedback!', 'success')
        return redirect(url_for('citizen.grievance_details', id=id))
        
    return render_template('citizen/feedback.html', grievance=grievance)
