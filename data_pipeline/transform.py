import pandas as pd
import numpy as np

def transform_data(data_dict):
    """Cleans data and computes metrics for the reporting layer."""
    grievances = data_dict['grievances']
    departments = data_dict['departments']
    categories = data_dict['categories']
    feedback = data_dict['feedback']
    
    # 1. Join with dimensions
    df = grievances.merge(departments[['id', 'name']], left_on='department_id', right_on='id', how='left', suffixes=('', '_dept'))
    df = df.merge(categories[['id', 'name']], left_on='category_id', right_on='id', how='left', suffixes=('', '_cat'))
    
    # 2. Rename columns for clarity
    df = df.rename(columns={'name': 'department_name', 'name_cat': 'category_name'})
    
    # 3. Compute Resolution Time (in hours)
    df['submitted_at'] = pd.to_datetime(df['submitted_at'])
    df['resolved_at'] = pd.to_datetime(df['resolved_at'])
    
    df['resolution_time_hrs'] = (df['resolved_at'] - df['submitted_at']).dt.total_seconds() / 3600
    
    # 4. SLA Breach Check (e.g., if resolution takes > 48 hours)
    SLA_LIMIT_HRS = 48
    df['is_sla_breach'] = df['resolution_time_hrs'] > SLA_LIMIT_HRS
    
    # 5. Handle missing values
    df['resolution_time_hrs'] = df['resolution_time_hrs'].fillna(0)
    df['is_sla_breach'] = df['is_sla_breach'].fillna(False)
    
    # 6. Merge with Feedback
    df = df.merge(feedback[['grievance_id', 'rating']], left_on='id', right_on='grievance_id', how='left')
    df['feedback_rating'] = df['rating'].fillna(0).astype(int)
    
    # 7. Select relevant columns for Fact table
    fact_df = df[[
        'id', 'ticket_id', 'department_name', 'category_name', 
        'city', 'status', 'resolution_time_hrs', 'is_sla_breach', 
        'feedback_rating', 'submitted_at', 'resolved_at'
    ]].copy()
    
    fact_df = fact_df.rename(columns={'id': 'grievance_id'})
    
    print("Transformation complete. Computed metrics for Fact table.")
    return fact_df
