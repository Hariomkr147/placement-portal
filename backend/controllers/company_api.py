from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

from .database import db
from .models import User, Drive, Application

company_bp = Blueprint("company", __name__, url_prefix="/api/company")


# -------------------------
# Helper
# -------------------------

def get_current_company():
    try:
        uid = int(get_jwt_identity())
        user = User.query.get(uid)

        if not user or user.role != "company":
            return None

        return user

    except:
        return None


# -------------------------
# Company Profile
# -------------------------

@company_bp.route("/profile", methods=["GET", "OPTIONS"])
@jwt_required()
def profile():

    if request.method == "OPTIONS":
        return jsonify({}), 200

    company = get_current_company()

    if not company:
        return jsonify({"msg": "Company authentication required"}), 403

    return jsonify({
        "id": company.id,
        "name": company.name,
        "email": company.email,
        "approved": company.approved,
        "rejected": getattr(company, "rejected", False)
    })


# -------------------------
# Get Company Drives
# -------------------------

@company_bp.route("/drives", methods=["GET", "OPTIONS"])
@jwt_required()
def get_drives():

    if request.method == "OPTIONS":
        return jsonify({}), 200

    company = get_current_company()

    if not company:
        return jsonify({"msg": "Unauthorized"}), 403

    drives = Drive.query.filter_by(company_id=company.id).all()

    result = []

    for d in drives:

        applicant_count = Application.query.filter_by(drive_id=d.id).count()

        result.append({
            "id": d.id,
            "title": d.title,
            "description": d.description,
            "status": d.status,
            "deadline": d.deadline.isoformat() if d.deadline else None,
            "applicants": applicant_count
        })

    return jsonify(result)


# -------------------------
# Create Placement Drive
# -------------------------

@company_bp.route("/drives", methods=["POST", "OPTIONS"])
@jwt_required()
def create_drive():

    if request.method == "OPTIONS":
        return jsonify({}), 200

    company = get_current_company()

    if not company:
        return jsonify({"msg": "Unauthorized"}), 403

    if not company.approved:
        return jsonify({"msg": "Company not approved by admin"}), 403

    data = request.get_json(silent=True) or {}

    title = data.get("title")
    description = data.get("description")
    branch = data.get("branch")
    min_cgpa = data.get("min_cgpa")
    grad_year = data.get("grad_year")
    deadline = data.get("deadline")

    if not title or not deadline:
        return jsonify({"msg": "Title and deadline required"}), 400

    try:
        deadline_dt = datetime.fromisoformat(deadline)
    except:
        return jsonify({"msg": "Deadline must be ISO format"}), 400

    drive = Drive(
        company_id=company.id,
        title=str(title),
        description=str(description or ""),
        branch=str(branch or ""),
        min_cgpa=float(min_cgpa) if min_cgpa else None,
        grad_year=int(grad_year) if grad_year else None,
        deadline=deadline_dt,
        status="pending"
    )

    db.session.add(drive)
    db.session.commit()

    return jsonify({
        "msg": "Drive created",
        "drive_id": drive.id
    }), 201


# -------------------------
# View Applicants for Drive
# -------------------------
@company_bp.route("/drives/<int:drive_id>/applicants", methods=["GET"])
@jwt_required()
def get_applicants(drive_id):

    company_id = int(get_jwt_identity())

    drive = Drive.query.get(drive_id)

    if not drive or drive.company_id != company_id:
        return jsonify({"msg": "Drive not found"}), 404

    applications = Application.query.filter_by(drive_id=drive_id).all()

    result = []

    for app in applications:

        student = User.query.get(app.student_id)

        result.append({
            "application_id": app.id,
            "student_name": student.name,
            "student_email": student.email,
            "college": student.college,
            "grad_year": student.grad_year,
            "experience_years": student.experience_years,
            "resume_url": student.resume_url,
            "status": app.status
        })

    return jsonify(result)

# -------------------------
# Update Applicant Status
# -------------------------

@company_bp.route("/application/<int:app_id>/status", methods=["PUT", "OPTIONS"])
@jwt_required()
def update_application_status(app_id):

    if request.method == "OPTIONS":
        return jsonify({}), 200

    company = get_current_company()

    if not company:
        return jsonify({"msg": "Unauthorized"}), 403

    application = Application.query.get(app_id)

    if not application:
        return jsonify({"msg": "Application not found"}), 404

    drive = Drive.query.get(application.drive_id)

    if drive.company_id != company.id:
        return jsonify({"msg": "Unauthorized"}), 403

    data = request.get_json(silent=True) or {}

    new_status = data.get("status")

    if new_status not in ["applied", "shortlisted", "selected", "rejected"]:
        return jsonify({"msg": "Invalid status"}), 400

    application.status = new_status

    db.session.commit()

    return jsonify({
        "msg": "Application status updated",
        "status": new_status
    })

# -------------------------
# Update Company Profile
# -------------------------

@company_bp.route("/profile", methods=["PUT"])
@jwt_required()
def update_company_profile():

    company_id = int(get_jwt_identity())

    company = User.query.get(company_id)

    if not company or company.role != "company":
        return jsonify({"msg": "Unauthorized"}), 403

    # accept json safely
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"msg": "Invalid request data"}), 400

    # update editable fields
    company.name = data.get("name", company.name)
    company.website = data.get("website", company.website)
    company.hr_contact = data.get("hr_contact", company.hr_contact)

    db.session.commit()

    return jsonify({
        "msg": "Profile updated successfully",
        "company": {
            "id": company.id,
            "name": company.name,
            "email": company.email,
            "website": company.website,
            "hr_contact": company.hr_contact,
            "approved": company.approved
        }
    }), 200
# -------------------------
# Update placement drive 
# -------------------------
@company_bp.route("/drives/<int:drive_id>", methods=["PUT"])
@jwt_required()
def update_drive(drive_id):

    company_id = int(get_jwt_identity())

    drive = Drive.query.get(drive_id)

    if not drive:
        return jsonify({"msg": "Drive not found"}), 404

    if drive.company_id != company_id:
        return jsonify({"msg": "Unauthorized"}), 403

    data = request.get_json()

    if not data:
        return jsonify({"msg": "No data provided"}), 400

    # Update fields safely
    drive.title = data.get("title", drive.title)
    drive.description = data.get("description", drive.description)
    drive.branch = data.get("branch", drive.branch)

    if data.get("min_cgpa") is not None:
        drive.min_cgpa = float(data.get("min_cgpa"))

    if data.get("grad_year") is not None:
        drive.grad_year = int(data.get("grad_year"))

    if data.get("deadline"):
        from datetime import datetime
        drive.deadline = datetime.fromisoformat(data.get("deadline"))

    db.session.commit()

    return jsonify({"msg": "Drive updated successfully"})

    