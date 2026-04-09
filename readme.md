# Placement Portal Application (PPA)

## Student Details

Name: Hariom Kumar  
Roll Number: 23f2004225  
Email: 23f2004225@ds.study.iitm.ac.in  
Program: IIT Madras BS Degree – Diploma Level

---

# Project Description

The Placement Portal Application is a full-stack web application developed to manage the campus placement process for an institute.

The system supports three types of users:

• **Admin** – manages the platform, approves companies and placement drives, monitors applications, and controls users.  
• **Companies** – create placement drives and review student applications.  
• **Students** – view placement drives, upload resumes, and apply for jobs.

The application provides a structured workflow where companies register and are approved by the admin before posting drives. Students can apply to approved drives and track their application status.

The system also includes asynchronous background jobs such as sending reminders for application deadlines, generating monthly placement reports, and exporting student application data as CSV.

---

# Technologies Used

### Backend
- Flask
- SQLAlchemy
- Flask-JWT-Extended
- Flask-CORS
- Flask-Mail
- Celery
- Redis
- Flask-Caching
- SQLite

### Frontend
- Vue.js 3
- Vue Router
- Axios
- Bootstrap 5
- Vite

### Other Tools
- Celery Beat (Scheduled Jobs)
- Redis (Message Broker & Cache)

---

# Project Structure

placement-portal/

backend/
- controllers/
- uploads/
- exports/
- app.py
- config.py
- celery_app.py
- tasks.py
- placement.db

frontend/
- src/
- views/
- components/
- router/
- store/

README.md  
api.yaml  
ProjectReport.pdf

---

# Quick Start – Run the Project

Follow the steps below to run the application locally.

### 1. Install Backend Dependencies

cd backend  
pip install -r requirements.txt

### 2. Install Frontend Dependencies

cd frontend  
npm install

### 3. Start Redis Server

Redis is required for Celery background jobs.

redis-server

### 4. Run Backend Server

cd backend  
python app.py

Backend server will run at:

http://127.0.0.1:5000

### 5. Start Celery Worker

Open a new terminal and run:

cd backend  
celery -A app.celery worker --loglevel=info

### 6. Start Celery Beat Scheduler

Open another terminal and run:

cd backend  
celery -A app.celery beat --loglevel=info

### 7. Run Frontend Application

cd frontend  
npm run dev

Frontend will run at:

http://localhost:5173

---

# Default Admin Login

When the backend starts for the first time, a default admin account is created.

Email: admin@institute.local  
Password: admin123

---

# Demo Workflow

1. Register a company account  
2. Admin approves the company  
3. Company creates a placement drive  
4. Admin approves the placement drive  
5. Student registers and uploads resume  
6. Student applies for the drive  
7. Company reviews applicants and updates status

---

# Backend Jobs

The system implements background tasks using Celery:

• **Daily Reminder Job** – Sends reminders to students about upcoming placement deadlines.  
• **Monthly Placement Report** – Generates a monthly report and sends it to the admin email.  
• **CSV Export Job** – Students can export their application history as a CSV file.

---

# API Documentation

All API endpoints are defined in the YAML file:

api.yaml

---

# Video Demonstration

Project demo video:

(https://drive.google.com/drive/folders/1xK3DeF2p8DYOwJB898BqVTcZQG0FJeMo)

