from flask import Blueprint, request, jsonify, send_file
from flask import make_response
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename

from datetime import datetime
import os, csv, io

from .database import db
from .models import User, Drive, Application

student_bp = Blueprint("student", __name__, url_prefix="/api/student")
UPLOAD_DIR = "uploads/resumes"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@student_bp.route("/profile", methods=["GET", "PUT", "OPTIONS"])
@jwt_required()
def profile():
    if request.method == "OPTIONS":
        return jsonify({}), 200
    uid = int(get_jwt_identity())
    user = User.query.get(uid)
    if request.method == "GET":
        return jsonify({
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "branch": user.branch,
            "cgpa": user.cgpa,
            "grad_year": user.grad_year,
            "college": user.college,
            "experience_years": user.experience_years,
            "resume_url": user.resume_url,
            "active": user.active if user.active is not None else True
        })
    # PUT - update editable fields (no email/password change here)
    data = request.get_json(silent=True) or {}
    user.name = data.get("name", user.name)
    user.branch = data.get("branch", user.branch)
    user.cgpa = float(data.get("cgpa")) if data.get("cgpa") is not None else user.cgpa
    user.grad_year = int(data.get("grad_year")) if data.get("grad_year") is not None else user.grad_year
    user.college = data.get("college", user.college)
    user.experience_years = int(data.get("experience_years")) if data.get("experience_years") is not None else user.experience_years
    db.session.commit()
    return jsonify({"msg": "Profile updated"})


@student_bp.route("/upload_resume", methods=["POST"])
@jwt_required()
def upload_resume():

    student_id = get_jwt_identity()

    if "resume" not in request.files:
        return jsonify({"msg": "No file uploaded"}), 400

    file = request.files["resume"]

    if file.filename == "":
        return jsonify({"msg": "Empty filename"}), 400

    filename = f"resume_{student_id}_{file.filename}"

    path = os.path.join("uploads/resumes", filename)

    file.save(path)

    student = User.query.get(student_id)
    student.resume_url = f"/api/student/resume/{filename}"

    db.session.commit()

    return jsonify({
        "msg": "Resume uploaded",
        "resume_url": student.resume_url
    })

import os
from flask import send_from_directory, current_app, abort

@student_bp.route("/resume/<filename>")
def view_resume(filename):
    uploads_dir = os.path.join(current_app.root_path, "uploads", "resumes")
    file_path = os.path.join(uploads_dir, filename)
    
    if not os.path.exists(file_path):
        abort(404, description="Resume file not found.")
        
    return send_from_directory(uploads_dir, filename)

from controllers.cache import get_cache, set_cache
import json

@student_bp.route("/drives", methods=["GET"])
@jwt_required()
def get_drives():

    # check cache first
    cached_data = get_cache("approved_drives")

    if cached_data:
        return jsonify(json.loads(cached_data))

    # return only admin-approved drives
    drives = Drive.query.filter_by(status="approved").order_by(Drive.deadline.asc()).all()

    result = []

    for d in drives:
        count = Application.query.filter_by(drive_id=d.id).count()

        result.append({
            "id": d.id,
            "company_id": d.company_id,
            "company_name": d.company.name if hasattr(d, "company") else "",
            "title": d.title,
            "description": d.description,
            "branch": d.branch,
            "min_cgpa": d.min_cgpa,
            "grad_year": d.grad_year,
            "deadline": d.deadline.isoformat() if d.deadline else None,
            "applicants": count
        })

    # store result in cache (TTL 60 seconds)
    set_cache("approved_drives", json.dumps(result), 60)

    return jsonify(result)


@student_bp.route("/drives/<int:drive_id>/apply", methods=["POST"])
@jwt_required()
def apply_drive(drive_id):
    uid = int(get_jwt_identity())
    student = User.query.get(uid)
    drive = Drive.query.get(drive_id)
    if not drive or drive.status != "approved":
        return jsonify({"msg": "Drive not available"}), 404
    # duplicate apply
    if Application.query.filter_by(student_id=uid, drive_id=drive_id).first():
        return jsonify({"msg": "Already applied"}), 400
    # deadline
    if drive.deadline and drive.deadline < datetime.utcnow():
        return jsonify({"msg": "Application deadline passed"}), 400
    # eligibility checks
    if drive.branch:
        allowed = [s.strip().lower() for s in str(drive.branch).split(",") if s.strip()]
        if allowed and (not student.branch or student.branch.lower() not in allowed):
            return jsonify({"msg": "Not eligible (branch)"}), 403
    if drive.min_cgpa is not None and student.cgpa is not None:
        if float(student.cgpa) < float(drive.min_cgpa):
            return jsonify({"msg": "Not eligible (CGPA)"}), 403
    if drive.grad_year is not None and student.grad_year is not None:
        if int(student.grad_year) != int(drive.grad_year):
            return jsonify({"msg": "Not eligible (grad year)"}), 403
    # create application
    appn = Application(student_id=uid, drive_id=drive_id, status="applied")
    db.session.add(appn)
    db.session.commit()
    return jsonify({"msg": "Applied", "application_id": appn.id})


@student_bp.route("/applications", methods=["GET"])
@jwt_required()
def get_applications():
    uid = int(get_jwt_identity())
    apps = Application.query.filter_by(student_id=uid).order_by(Application.applied_at.desc()).all()
    out = []
    for a in apps:
        drive = Drive.query.get(a.drive_id)
        company = User.query.get(drive.company_id) if drive else None
        out.append({
            "application_id": a.id,
            "drive_id": a.drive_id,
            "drive_title": drive.title if drive else "",
            "company_name": company.name if company else "",
            "status": a.status,
            "applied_at": a.applied_at.isoformat() if a.applied_at else None
        })
    return jsonify(out)


from tasks import export_applications_csv

@student_bp.route("/applications/download", methods=["GET"])
@jwt_required()
def download_csv_sync():
    try:
        import csv
        from io import StringIO
        from flask import make_response
        from .models import Application, Drive, User

        student_id = int(get_jwt_identity())
        # Removed order_by just in case it was causing SQLite issues
        apps = Application.query.filter_by(student_id=student_id).all()

        si = StringIO()
        cw = csv.writer(si)
        cw.writerow(["Application ID", "Company Name", "Drive Title", "Status", "Date Applied"])

        for a in apps:
            drive = Drive.query.get(a.drive_id)
            company = User.query.get(drive.company_id) if drive else None
            cw.writerow([
                a.id,
                company.name if company else "",
                drive.title if drive else "",
                a.status,
                str(a.applied_at) if a.applied_at else ""
            ])

        output = make_response(si.getvalue())
        output.headers["Content-Disposition"] = "attachment; filename=my_applications.csv"
        output.headers["Content-type"] = "text/csv"
        return output
        
    except Exception as e:
        print(f"\n❌ ERROR IN DOWNLOAD: {e}\n")
        return jsonify({"msg": f"Download Error: {str(e)}"}), 500


@student_bp.route("/applications/export", methods=["GET"])
@jwt_required()
def trigger_csv_export():
    try:
        student_id = int(get_jwt_identity())
        from tasks import export_applications_csv 
        
        # This will crash here if Redis is not running
        export_applications_csv.delay(student_id)
        
        return jsonify({"msg": "Export started! You will receive an email with the CSV shortly."}), 202
        
    except Exception as e:
        print(f"\n❌ ERROR IN EMAIL EXPORT: {e}\n")
        return jsonify({"msg": f"Export Error: {str(e)}"}), 500