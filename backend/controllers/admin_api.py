# controllers/admin_api.py
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from .database import db
from .models import User, Drive , Application
from sqlalchemy import or_
from datetime import datetime

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")

def ensure_admin():
    try:
        uid = int(get_jwt_identity())
        user = User.query.get(uid)
        return user and user.role == "admin"
    except:
        return False

@admin_bp.route("/dashboard", methods=["GET", "OPTIONS"])
@jwt_required()
def dashboard():

    return jsonify({
        "students":User.query.filter_by(role="student").count(),
        "companies":User.query.filter_by(role="company").count(),
        "drives":Drive.query.count(),
        "applications":Application.query.count()
    })
@admin_bp.route("/companies")
@jwt_required()
def get_companies():

    companies = User.query.filter_by(role="company").all()

    result = []

    for c in companies:

        result.append({
            "id": c.id,
            "name": c.name,
            "email": c.email,
            "approved": c.approved,
            "rejected": c.rejected,
            "blacklisted": c.blacklisted
        })

    return jsonify(result)


@admin_bp.route("/approve_company/<int:company_id>", methods=["PUT", "OPTIONS"])
@jwt_required()
def approve_company(company_id):
    if request.method == "OPTIONS":
        return jsonify({}), 200
    if not ensure_admin(): return jsonify({"msg":"Admins only"}), 403
    c = User.query.get(company_id)
    if not c or c.role != "company": return jsonify({"msg":"Company not found"}), 404
    c.approved = True; c.rejected = False; c.rejection_reason = None
    db.session.commit()
    return jsonify({"msg":"Company approved"})

@admin_bp.route("/reject_company/<int:id>", methods=["PUT"])
@jwt_required()
def reject_company(id):

    company = User.query.get(id)

    company.approved = False
    company.rejected = True
    company.blacklisted = False

    db.session.commit()

    return jsonify({"msg": "Company rejected"})

@admin_bp.route("/drives")
@jwt_required()
def list_drives():

    drives = Drive.query.all()

    result = []

    for d in drives:

        result.append({
            "id": d.id,
            "title": d.title,
            "status": d.status,
            "company_name": d.company.name
        })

    return jsonify(result)

@admin_bp.route("/approve_drive/<int:id>", methods=["PUT"])
@jwt_required()
def approve_drive(id):

    drive = Drive.query.get(id)

    drive.status = "approved"

    db.session.commit()

    return jsonify({"msg":"Drive approved"})

@admin_bp.route("/reject_drive/<int:id>", methods=["PUT"])
@jwt_required()
def reject_drive(id):

    drive = Drive.query.get(id)

    drive.status = "rejected"

    db.session.commit()

    return jsonify({"msg":"Drive rejected"})

@admin_bp.route("/students", methods=["GET", "OPTIONS"])
@jwt_required()
def list_students():
    if request.method == "OPTIONS":
        return jsonify({}), 200
    if not ensure_admin(): return jsonify({"msg":"Admins only"}), 403
    users = User.query.filter_by(role="student").all()
    data = []
    for u in users:
        data.append({"id":u.id,"name":u.name,"email":u.email,"branch":u.branch,"cgpa":u.cgpa,"active":u.active})
    return jsonify(data)

@admin_bp.route("/applications")
@jwt_required()
def get_applications():
    apps = Application.query.all()
    result = []

    for a in apps:
        student = User.query.get(a.student_id)
        drive = Drive.query.get(a.drive_id)
        company = User.query.get(drive.company_id)

        result.append({
            "application_id": a.id,
            "student_name": student.name,
            "resume_url": getattr(student, 'resume_url', None),
            "company_name": company.name,
            "drive_title": drive.title,
            "status": a.status
        })

    return jsonify(result)

@admin_bp.route("/search")
@jwt_required()
def search():

    q = request.args.get("q","")

    students = User.query.filter(
        User.role=="student",
        User.name.ilike(f"%{q}%")
    ).all()

    companies = User.query.filter(
        User.role=="company",
        User.name.ilike(f"%{q}%")
    ).all()

    return jsonify({

        "students":[
            {"id":s.id,"name":s.name,"email":s.email,"branch":s.branch,"cgpa":s.cgpa}
            for s in students
        ],

        "companies":[
            {"id":c.id,"name":c.name,"email":c.email,"approved":c.approved}
            for c in companies
        ]

    })

@admin_bp.route("/blacklist/<int:user_id>", methods=["PUT"])
@jwt_required()
def blacklist_company(user_id):

    user = User.query.get(user_id)

    if not user:
        return jsonify({"msg":"User not found"}),404

    # mark company blacklisted
    user.blacklisted = True

    # optional but recommended
    user.approved = False

    db.session.commit()

    return jsonify({"msg":"Company blacklisted"})

@admin_bp.route("/deactivate/<int:user_id>", methods=["PUT"])
@jwt_required()
def deactivate_student(user_id):

    user = User.query.get(user_id)

    if not user:
        return jsonify({"msg": "User not found"}), 404

    # deactivate student
    user.active = False

    db.session.commit()

    return jsonify({
        "msg": "Student deactivated",
        "active": user.active
    })

@admin_bp.route("/activate/<int:user_id>", methods=["PUT"])
def activate_student(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"msg": "User not found"}), 404
        
    user.active = True
    db.session.commit()
    return jsonify({"msg": "Student reactivated"})


@admin_bp.route("/whitelist/<int:company_id>", methods=["PUT"])
def whitelist_company(company_id):
    company = User.query.get(company_id)
    if not company:
        return jsonify({"msg": "Company not found"}), 404
        
    company.blacklisted = False
    db.session.commit()
    return jsonify({"msg": "Company whitelisted"})