from app import db
from datetime import datetime

class FactGrievance(db.Model):
    __tablename__ = 'fact_grievances'
    id = db.Column(db.Integer, primary_key=True)
    grievance_id = db.Column(db.Integer)
    ticket_id = db.Column(db.String(20))
    department_name = db.Column(db.String(100))
    category_name = db.Column(db.String(100))
    city = db.Column(db.String(100))
    status = db.Column(db.String(50))
    
    # Metrics
    resolution_time_hrs = db.Column(db.Float)
    is_sla_breach = db.Column(db.Boolean)
    is_reopened = db.Column(db.Boolean, default=False)
    feedback_rating = db.Column(db.Integer)
    
    submitted_at = db.Column(db.DateTime)
    resolved_at = db.Column(db.DateTime)
    transformed_at = db.Column(db.DateTime, default=datetime.utcnow)
