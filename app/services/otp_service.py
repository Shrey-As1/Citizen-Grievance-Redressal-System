import random
from datetime import datetime, timedelta
from app import db
from app.models import OTPVerification, User
from flask import current_app

class OTPService:
    @staticmethod
    def generate_otp(user_id, purpose='registration'):
        # Generate 6 digit OTP
        otp_code = str(random.randint(100000, 999999))
        expiry = datetime.utcnow() + timedelta(minutes=current_app.config['OTP_EXPIRY_MINUTES'])
        
        # Deactivate previous unused OTPs for this user and purpose
        OTPVerification.query.filter_by(user_id=user_id, purpose=purpose, is_used=False).update({'is_used': True})
        
        otp_entry = OTPVerification(
            user_id=user_id,
            otp_code=otp_code,
            purpose=purpose,
            expires_at=expiry
        )
        db.session.add(otp_entry)
        db.session.commit()
        
        # In a real app, send email/SMS here. For demo, we print to console.
        print(f"DEBUG: OTP for User ID {user_id} ({purpose}): {otp_code}")
        return otp_code

    @staticmethod
    def verify_otp(user_id, otp_code, purpose='registration'):
        otp_entry = OTPVerification.query.filter_by(
            user_id=user_id, 
            otp_code=otp_code, 
            purpose=purpose, 
            is_used=False
        ).first()
        
        if not otp_entry:
            return False, "Invalid OTP"
        
        if otp_entry.expires_at < datetime.utcnow():
            return False, "OTP has expired"
        
        otp_entry.is_used = True
        
        # If registration, mark user as verified
        if purpose == 'registration':
            user = User.query.get(user_id)
            user.is_verified = True
            
        db.session.commit()
        return True, "OTP verified successfully"
