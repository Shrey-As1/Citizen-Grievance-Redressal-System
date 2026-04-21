from flask import Blueprint, jsonify, render_template
from flask_login import login_required, current_user
from app.models import Grievance, Department, GrievanceCategory
from app import db
from sqlalchemy import func

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/data/department-wise')
@login_required
def dept_wise_stats():
    if current_user.role != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
        
    results = db.session.query(Department.name, func.count(Grievance.id))\
        .join(Grievance, Department.id == Grievance.department_id, isouter=True)\
        .group_by(Department.name).all()
        
    data = {
        'labels': [r[0] for r in results],
        'counts': [r[1] for r in results]
    }
    return jsonify(data)

@analytics_bp.route('/data/status-distribution')
@login_required
def status_distribution():
    if current_user.role != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
        
    results = db.session.query(Grievance.status, func.count(Grievance.id))\
        .group_by(Grievance.status).all()
        
    data = {
        'labels': [r[0] for r in results],
        'counts': [r[1] for r in results]
    }
    return jsonify(data)

@analytics_bp.route('/data/category-wise')
@login_required
def category_wise():
    if current_user.role != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
        
    results = db.session.query(GrievanceCategory.name, func.count(Grievance.id))\
        .join(Grievance, GrievanceCategory.id == Grievance.category_id, isouter=True)\
        .group_by(GrievanceCategory.name).all()
        
    data = {
        'labels': [r[0] for r in results],
        'counts': [r[1] for r in results]
    }
    return jsonify(data)

@analytics_bp.route('/reports')
@login_required
def reports_page():
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    return render_template('admin/analytics.html')
