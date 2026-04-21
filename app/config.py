import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-12345'
    # Use SQLite for local development, switch to PostgreSQL for production
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), '..', 'grievance_system.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # OTP Settings
    OTP_EXPIRY_MINUTES = 5
    MOCK_OTP = True  # Set to False if using a real email service
    
    # File Uploads
    UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB limit
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf', 'doc', 'docx'}

    # Session timeout
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=60)
