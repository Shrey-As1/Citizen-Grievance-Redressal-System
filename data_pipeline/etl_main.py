import sys
import os

# Add parent directory to path to import app config
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from data_pipeline.extract import extract_data
from data_pipeline.transform import transform_data
from data_pipeline.load import load_data
from app.config import Config

def run_etl():
    print("Starting ETL Pipeline...")
    db_uri = Config.SQLALCHEMY_DATABASE_URI
    
    try:
        # Step 1: Extract
        data = extract_data(db_uri)
        
        # Step 2: Transform
        fact_df = transform_data(data)
        
        # Step 3: Load
        load_data(fact_df, db_uri)
        
        print("ETL Pipeline completed successfully!")
    except Exception as e:
        print(f"ETL Pipeline failed: {str(e)}")

if __name__ == "__main__":
    run_etl()
