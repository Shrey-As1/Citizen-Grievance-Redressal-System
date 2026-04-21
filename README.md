# Citizen Grievance Redressal System (CGRS)

A full-stack web application with integrated data engineering and analytics for managing citizen complaints.

## Tech Stack
- **Backend:** Python Flask, Flask-SQLAlchemy, Flask-Login
- **Frontend:** HTML5, CSS3 (Custom), JavaScript, Bootstrap 5
- **Database:** SQLite (Local) / PostgreSQL ready
- **Analytics:** Chart.js, Pandas
- **Data Pipeline:** Python ETL (Extract, Transform, Load)

## Features
- **Separated Auth Flows:** Distinct portals for Citizens, Officers, and Admins.
- **OTP Verification:** Mock OTP system for registration and account security.
- **Grievance Lifecycle:** Track complaints from submission to resolution with a full timeline.
- **Admin Monitoring:** Manage departments, officers, and view system-wide analytics.
- **Data Engineering:** ETL pipeline to transform transactional data into an analytics-ready warehouse layer.
- **Dynamic Dashboards:** Visual insights into department performance and grievance trends.

## Setup Instructions

1. **Clone the repository** (or navigate to the folder).
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Seed the database:**
   This will create the tables and add test users.
   ```bash
   python seed_data.py
   ```
4. **Run the application:**
   ```bash
   python run.py
   ```
5. **Access the system:**
   - Home: `http://127.0.0.1:5000/`
   - Citizen Portal: Login with `citizen@gmail.com` / `citizen123`
   - Officer Portal: Login with `officer@cgrs.com` / `officer123`
   - Admin Portal: Login with `admin@cgrs.com` / `admin123`

## Data Pipeline
To run the ETL pipeline and update the analytics dashboard:
```bash
python data_pipeline/etl_main.py
```
This script will:
1. Extract data from the main database.
2. Compute resolution times and SLA breach status.
3. Load the data into the `fact_grievances` table for reporting.

## Test OTP
During registration, check the **server terminal console** to find the 6-digit OTP code for verification.
