from app import db
from app.models import Officer, Grievance
from sqlalchemy import func

def auto_assign_grievance(department_id):
    """
    Finds the officer in the specified department with the least amount 
    of pending/in-progress grievances and assigns it to them.
    """
    # Get all active officers in the department
    officers = Officer.query.filter_by(department_id=department_id, is_active=True).all()
    
    if not officers:
        return None  # No officers available in this department

    # Simple load balancing: count active grievances per officer
    officer_loads = []
    for officer in officers:
        count = Grievance.query.filter(
            Grievance.assigned_officer_id == officer.officer_id,
            Grievance.status.in_(['Pending', 'In Progress', 'Escalated'])
        ).count()
        officer_loads.append((officer.officer_id, count))
    
    # Sort by the count of active grievances (ascending)
    officer_loads.sort(key=lambda x: x[1])
    
    # Return the officer ID with the lowest load
    return officer_loads[0][0]
