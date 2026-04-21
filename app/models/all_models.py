from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager

@login_manager.user_loader
def load_user(id):
    return User.query.get(int(id))

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='citizen') # 'citizen', 'officer', 'admin'
    is_verified = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    address = db.Column(db.String(255))
    city = db.Column(db.String(50))
    state = db.Column(db.String(50))
    pincode = db.Column(db.String(10))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
        
    def get_id(self):
        return str(self.user_id)

class Department(db.Model):
    __tablename__ = 'departments'
    department_id = db.Column(db.Integer, primary_key=True)
    department_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Officer(db.Model):
    __tablename__ = 'officers'
    officer_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('departments.department_id'), nullable=False)
    designation = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('officer_profile', uselist=False))
    department = db.relationship('Department', backref='officers')

class GrievanceCategory(db.Model):
    __tablename__ = 'grievance_categories'
    category_id = db.Column(db.Integer, primary_key=True)
    category_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)

class Grievance(db.Model):
    __tablename__ = 'grievances'
    grievance_id = db.Column(db.String(50), primary_key=True) # e.g., GRV-20231024-001
    citizen_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('grievance_categories.category_id'), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('departments.department_id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    location_text = db.Column(db.String(255))
    city = db.Column(db.String(50))
    state = db.Column(db.String(50))
    pincode = db.Column(db.String(10))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    priority = db.Column(db.String(20), default='Low') # Low, Medium, High
    status = db.Column(db.String(50), default='Pending') # Pending, In Progress, Resolved, Escalated, Closed
    assigned_officer_id = db.Column(db.Integer, db.ForeignKey('officers.officer_id'))
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = db.Column(db.DateTime)
    closed_at = db.Column(db.DateTime)

    citizen = db.relationship('User', foreign_keys=[citizen_id], backref='grievances')
    category = db.relationship('GrievanceCategory')
    department = db.relationship('Department')
    assigned_officer = db.relationship('Officer')

class GrievanceAttachment(db.Model):
    __tablename__ = 'grievance_attachments'
    attachment_id = db.Column(db.Integer, primary_key=True)
    grievance_id = db.Column(db.String(50), db.ForeignKey('grievances.grievance_id'), nullable=False)
    file_name = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(50))
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

class GrievanceStatusHistory(db.Model):
    __tablename__ = 'grievance_status_history'
    history_id = db.Column(db.Integer, primary_key=True)
    grievance_id = db.Column(db.String(50), db.ForeignKey('grievances.grievance_id'), nullable=False)
    old_status = db.Column(db.String(50))
    new_status = db.Column(db.String(50), nullable=False)
    changed_by = db.Column(db.Integer, db.ForeignKey('users.user_id')) # User who made the change
    remarks = db.Column(db.Text)
    changed_at = db.Column(db.DateTime, default=datetime.utcnow)

class GrievanceComment(db.Model):
    __tablename__ = 'grievance_comments'
    comment_id = db.Column(db.Integer, primary_key=True)
    grievance_id = db.Column(db.String(50), db.ForeignKey('grievances.grievance_id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    comment_text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User')

class GrievanceFeedback(db.Model):
    __tablename__ = 'grievance_feedback'
    feedback_id = db.Column(db.Integer, primary_key=True)
    grievance_id = db.Column(db.String(50), db.ForeignKey('grievances.grievance_id'), nullable=False)
    citizen_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    rating = db.Column(db.Integer) # 1 to 5
    feedback_text = db.Column(db.Text)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)

class Notification(db.Model):
    __tablename__ = 'notifications'
    notification_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    grievance_id = db.Column(db.String(50), db.ForeignKey('grievances.grievance_id'))
    message = db.Column(db.String(255), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class OTPVerification(db.Model):
    __tablename__ = 'otp_verifications'
    otp_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    email_or_phone = db.Column(db.String(120), nullable=False)
    otp_code = db.Column(db.String(10), nullable=False)
    purpose = db.Column(db.String(20), nullable=False) # 'registration', 'login', 'reset'
    is_used = db.Column(db.Boolean, default=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref='otps')

