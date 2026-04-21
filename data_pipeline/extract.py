import pandas as pd
from sqlalchemy import create_engine
import os

def extract_data(db_uri):
    """Extracts data from the transactional database tables."""
    engine = create_engine(db_uri)
    
    # Extracting core tables
    grievances = pd.read_sql("SELECT * FROM grievances", engine)
    departments = pd.read_sql("SELECT * FROM departments", engine)
    categories = pd.read_sql("SELECT * FROM grievance_categories", engine)
    feedback = pd.read_sql("SELECT * FROM grievance_feedback", engine)
    history = pd.read_sql("SELECT * FROM grievance_status_history", engine)
    
    print(f"Extracted {len(grievances)} grievances from source.")
    return {
        'grievances': grievances,
        'departments': departments,
        'categories': categories,
        'feedback': feedback,
        'history': history
    }
