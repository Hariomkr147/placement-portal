# backend/controllers/jobs.py
from celery import Celery
from datetime import datetime, timedelta
import csv, os
from celery_app import celery
from .models import Application, Drive, User
from .database import db
from flask import current_app

# Export applications for a student (async)
@celery.task(name="export_applications")
def export_applications(student_id):
    # create a simple CSV in /tmp or project folder
    apps = Application.query.filter_by(student_id=student_id).all()
    filename = f"student_{student_id}_applications.csv"
    path = os.path.join(os.getcwd(), filename)
    with open(path, "w", newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["ApplicationID", "DriveID", "DriveTitle", "CompanyID", "Status", "AppliedAt"])
        for a in apps:
            drive = Drive.query.get(a.drive_id)
            writer.writerow([a.id, a.drive_id, (drive.title if drive else ""), (drive.company_id if drive else ""), a.status, a.applied_at.isoformat()])
    # You may want to upload this to a permanent storage or return path
    return path

# Daily reminder: find drives with deadlines tomorrow and notify students (placeholder)
@celery.task(name="daily_deadline_reminder")
def daily_deadline_reminder():
    tomorrow = datetime.utcnow() + timedelta(days=1)
    day_start = datetime(tomorrow.year, tomorrow.month, tomorrow.day)
    day_end = day_start + timedelta(days=1)
    drives = Drive.query.filter(Drive.deadline >= day_start, Drive.deadline < day_end, Drive.status == "approved").all()
    notified = []
    for d in drives:
        # find students who haven't applied yet (example: all students - applicants)
        # This is just a placeholder: in production filter specific students
        applicants = {a.student_id for a in d.applications}
        students = User.query.filter_by(role="student").all()
        for s in students:
            if s.id not in applicants:
                # send email / chat webhook / SMS here
                # Placeholder: print to console (or integrate SMTP)
                print(f"[Reminder] Student {s.email}: Drive '{d.title}' deadline is {d.deadline.isoformat()}")
                notified.append(s.email)
    return {"count": len(notified)}

# Monthly report generator for admin (placeholder)
@celery.task(name="monthly_activity_report")
def monthly_activity_report():
    # Generate simple HTML summary for previous month
    now = datetime.utcnow()
    first_day_prev_month = (now.replace(day=1) - timedelta(days=1)).replace(day=1)
    last_day_prev_month = now.replace(day=1) - timedelta(days=1)
    drives = Drive.query.filter(Drive.created_at >= first_day_prev_month, Drive.created_at <= last_day_prev_month).all()
    total_drives = len(drives)
    total_apps = sum(len(d.applications) for d in drives)
    total_selected = 0
    for d in drives:
        for a in d.applications:
            if a.status == "selected":
                total_selected += 1

    html = f"""
    <h1>Monthly Report ({first_day_prev_month.date()} to {last_day_prev_month.date()})</h1>
    <p>Total drives: {total_drives}</p>
    <p>Total applications: {total_apps}</p>
    <p>Total selected: {total_selected}</p>
    """
    # Send via email to admin — placeholder print
    print(html)
    return {"html": html}