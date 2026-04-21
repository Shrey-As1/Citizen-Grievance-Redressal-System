from app import create_app, db
from app.models import User, Department, GrievanceCategory, Officer

def seed():
    app = create_app()
    with app.app_context():
        # 1. Clear existing data
        db.drop_all()
        db.create_all()
        
        print("Seeding database...")
        
        # 2. Add Departments
        depts = [
            Department(name="Sanitation", description="Garbage collection and drainage issues"),
            Department(name="Roads & Transport", description="Potholes and street lighting"),
            Department(name="Water Supply", description="Leakages and quality issues"),
            Department(name="Electricity", description="Power outages and bill disputes")
        ]
        db.session.add_all(depts)
        
        # 3. Add Categories
        cats = [
            GrievanceCategory(name="Garbage Overflow", description="Waste not collected for days"),
            GrievanceCategory(name="Pothole Repair", description="Major potholes on main roads"),
            GrievanceCategory(name="Street Light Not Working", description="Area is dark at night"),
            GrievanceCategory(name="Water Leakage", description="Pipeline burst or slow leak"),
            GrievanceCategory(name="Wrong Billing", description="Electricity bill is incorrect")
        ]
        db.session.add_all(cats)
        db.session.commit()
        
        # 4. Add Admin User
        admin = User(name="System Admin", email="admin@cgrs.com", phone="0000000000", role="admin", is_verified=True)
        admin.set_password("admin123")
        db.session.add(admin)
        
        # 5. Add Officer User
        officer_user = User(name="John Doe", email="officer@cgrs.com", phone="1111111111", role="officer", is_verified=True)
        officer_user.set_password("officer123")
        db.session.add(officer_user)
        db.session.flush()
        
        # Create officer profile
        officer_profile = Officer(user_id=officer_user.id, department_id=depts[0].id, designation="Chief Inspector")
        db.session.add(officer_profile)
        
        # 6. Add Citizen User
        citizen = User(name="Alice Smith", email="citizen@gmail.com", phone="2222222222", role="citizen", is_verified=True)
        citizen.set_password("citizen123")
        db.session.add(citizen)
        
        db.session.commit()
        print("Database seeded successfully!")
        print("\nTest Accounts:")
        print("Admin: admin@cgrs.com / admin123")
        print("Officer: officer@cgrs.com / officer123")
        print("Citizen: citizen@gmail.com / citizen123")

if __name__ == "__main__":
    seed()
