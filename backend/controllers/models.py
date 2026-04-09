# backend/controllers/models.py
from .database import db
from datetime import datetime

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200))
    role = db.Column(db.String(20), nullable=False)  # 'admin', 'company', 'student'
    approved = db.Column(db.Boolean, default=False)  # For companies: admin approval
    rejected = db.Column(db.Boolean, default=False)
    active = db.Column(db.Boolean, default=True)
    website = db.Column(db.String(200))
    hr_contact = db.Column(db.String(100))
    # student profile fields 
    branch = db.Column(db.String(100), nullable=True)
    cgpa = db.Column(db.Float, nullable=True)
    grad_year = db.Column(db.Integer, nullable=True)
    college = db.Column(db.String(200))
    experience_years = db.Column(db.Integer)
    resume_url = db.Column(db.String(300))
    resume_path = db.Column(db.String(500), nullable=True)
    blacklisted = db.Column(db.Boolean, default=False)
    # Relationships
    drives = db.relationship("Drive", backref="company", lazy=True)
    applications = db.relationship("Application", backref="student", lazy=True)

class Drive(db.Model):
    __tablename__ = "drives"
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(200))
    description = db.Column(db.String(1000))
    # eligibility stored as convenience columns:
    branch = db.Column(db.String(100), nullable=True)  # comma-separated or single branch
    min_cgpa = db.Column(db.Float, nullable=True)
    grad_year = db.Column(db.Integer, nullable=True)
    deadline = db.Column(db.DateTime)
    status = db.Column(db.String(50), default="pending")   # pending/approved/rejected/closed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
 

    applications = db.relationship("Application", backref="drive", lazy=True)

class Application(db.Model):
    __tablename__ = "applications"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey("drives.id"), nullable=False)
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(50), default="applied")  # applied / shortlisted / selected / rejected
