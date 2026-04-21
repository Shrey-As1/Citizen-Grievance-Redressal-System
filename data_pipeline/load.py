from sqlalchemy import create_engine, text

def load_data(df, db_uri):
    """Loads transformed data into the fact_grievances warehouse table."""
    engine = create_engine(db_uri)
    
    # Clear existing data in warehouse (full refresh for this demo)
    # In production, we'd use incremental loads
    with engine.connect() as conn:
        conn.execute(text("DELETE FROM fact_grievances"))
        conn.commit()
    
    df.to_sql('fact_grievances', engine, if_exists='append', index=False)
    print(f"Successfully loaded {len(df)} records into fact_grievances.")
