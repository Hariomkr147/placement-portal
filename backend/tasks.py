import os
from datetime import datetime, timedelta
from celery_app import celery
import csv
from io import StringIO
import smtplib
from email.message import EmailMessage
import requests
from dotenv import load_dotenv

load_dotenv()

EXPORT_DIR = os.getenv("EXPORT_DIR", "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)

SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASS = os.getenv("SMTP_PASS")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")
GCHAT_WEBHOOK = os.getenv("GCHAT_WEBHOOK_URL")

def send_email(to_email, subject, body, attachments=None, html=None):
    msg = EmailMessage()
    msg["From"] = SMTP_USER
    msg["To"] = to_email
    msg["Subject"] = subject
    
    msg.set_content(body if body else "Please enable HTML to view this email.")
    
    if html:
        msg.add_alternative(html, subtype="html")

    if attachments:
        for fname, data, mimetype in attachments:
            maintype, subtype = mimetype.split("/", 1)
            msg.add_attachment(data, maintype=maintype, subtype=subtype, filename=fname)

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as s:
        s.starttls()
        s.login(SMTP_USER, SMTP_PASS)
        s.send_message(msg)

def post_gchat(text):
    if not GCHAT_WEBHOOK:
        return False
    payload = {"text": text}
    try:
        resp = requests.post(GCHAT_WEBHOOK, json=payload, timeout=10)
        return resp.ok
    except Exception:
        return False

@celery.task(bind=True)
def export_applications_csv(self, student_id):
    from app import db
    from controllers.models import User, Application, Drive

    student = User.query.get(student_id)
    if not student:
        raise ValueError("Student not found")

    apps = Application.query.filter_by(student_id=student_id).order_by(Application.applied_at.desc()).all()

    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(["application_id", "student_id", "company_name", "drive_title", "status", "applied_at"])

    for a in apps:
        drive = Drive.query.get(a.drive_id)
        company = None
        if drive:
            from controllers.models import User as UserModel
            company = UserModel.query.get(drive.company_id)
        writer.writerow([
            a.id,
            student.id,
            company.name if company else "",
            drive.title if drive else "",
            a.status,
            a.applied_at.isoformat() if a.applied_at else ""
        ])

    csv_bytes = buf.getvalue().encode("utf-8")
    filename = f"applications_{student.id}_{int(datetime.utcnow().timestamp())}.csv"
    out_path = os.path.join(EXPORT_DIR, filename)
    with open(out_path, "wb") as f:
        f.write(csv_bytes)

    try:
        subject = "Your Applications Export is Ready"
        body = f"Hi {student.name},\n\nYour applications export is ready. Download: {filename}\n"
        send_email(student.email, subject, body, attachments=[(filename, csv_bytes, "text/csv")])
    except Exception as e:
        post_gchat(f"Export task completed for {student.email} but email failed: {e}")

    return {"file": out_path, "filename": filename}

@celery.task
def send_daily_deadline_reminders():
    from app import db
    from controllers.models import Drive, Application, User
    now = datetime.utcnow()
    end = now + timedelta(days=2)

    drives = Drive.query.filter(
        Drive.status == "approved",
        Drive.deadline != None,
        Drive.deadline >= now,
        Drive.deadline <= end
    ).all()

    for drive in drives:
        students = User.query.filter_by(role="student", active=True).all()
        for s in students:
            eligible = True
            if drive.branch:
                allowed = [b.strip().lower() for b in str(drive.branch).split(",") if b.strip()]
                if allowed and (not s.branch or s.branch.lower() not in allowed):
                    eligible = False
            if drive.min_cgpa is not None and s.cgpa is not None:
                if float(s.cgpa) < float(drive.min_cgpa):
                    eligible = False
            if drive.grad_year is not None and s.grad_year is not None:
                if int(s.grad_year) != int(drive.grad_year):
                    eligible = False

            if not eligible:
                continue

            already = Application.query.filter_by(student_id=s.id, drive_id=drive.id).first()
            if already:
                continue

            subj = f"Reminder: Apply for {drive.title} at {drive.company.name if drive.company else ''}"
            body = f"Dear {s.name},\n\nDeadline for {drive.title} is on {drive.deadline.isoformat()}.\nPlease apply if eligible.\n\nRegards,\nPlacement Team"
            try:
                send_email(s.email, subj, body)
            except Exception:
                post_gchat(f"Reminder for {s.email}: {drive.title} deadline on {drive.deadline.isoformat()}")

    return {"drives": len(drives)}

@celery.task
def generate_monthly_activity_report(target_month=None):
    from app import db
    from controllers.models import Drive, Application, User
    
    if not target_month:
        today = datetime.utcnow()
        first_of_month = datetime(today.year, today.month, 1)
        last_month_end = first_of_month - timedelta(days=1)
        month = last_month_end.month
        year = last_month_end.year
    else:
        year, month = map(int, target_month.split("-"))

    drives = Drive.query.filter(
        Drive.status == "approved",
        Drive.deadline != None,
        db.extract('year', Drive.deadline) == year,
        db.extract('month', Drive.deadline) == month
    ).all()

    num_drives = len(drives)
    num_applications = Application.query.join(Drive, Application.drive_id == Drive.id).filter(
        db.extract('year', Application.applied_at) == year,
        db.extract('month', Application.applied_at) == month
    ).count()

    num_selected = Application.query.filter(Application.status == "selected").join(
        Drive, Application.drive_id == Drive.id
    ).filter(
        db.extract('year', Application.applied_at) == year,
        db.extract('month', Application.applied_at) == month
    ).count()

    html = f"""
    <h2>Monthly Placement Report - {year}-{month:02d}</h2>
    <p>Number of drives: {num_drives}</p>
    <p>Number of applications: {num_applications}</p>
    <p>Number of students selected: {num_selected}</p>
    <h3>Drives</h3>
    <ul>
    """
    for d in drives:
        html += f"<li>{d.title} - {d.company.name if d.company else 'N/A'} - deadline {d.deadline}</li>"
    html += "</ul>"

    try:
        send_email(ADMIN_EMAIL, f"Monthly Placement Report - {year}-{month:02d}", "", html=html)
    except Exception as e:
        post_gchat(f"Monthly report generation failed: {e}")

    return {"month": f"{year}-{month:02d}", "drives": num_drives, "applications": num_applications, "selected": num_selected}