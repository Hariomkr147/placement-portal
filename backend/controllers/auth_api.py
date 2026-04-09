# controllers/auth_api.py
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token
from .database import db
from .models import User

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

@auth_bp.route("/register", methods=["POST", "OPTIONS"])
def register():
    # Handle CORS preflight
    if request.method == "OPTIONS":
        return jsonify({}), 200

    data = request.get_json(silent=True) or {}

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", "student")

    if not name or not email or not password:
        return jsonify({"msg": "Name, email and password are required"}), 400

    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return jsonify({"msg": "Email already registered"}), 400

    hashed_password = generate_password_hash(password)

    # Create base user
    user = User(
        name=name,
        email=email,
        password=hashed_password,
        role=role
    )

    # Process Company specific fields
    if role == "company":
        user.approved = False
        user.website = data.get("website")
        user.hr_contact = data.get("hr_contact")

    # Process Student specific fields
    elif role == "student":
        user.approved = True
        user.branch = data.get("branch")
        user.college = data.get("college")
        user.resume_url = data.get("resume_url")

        # Safely convert numbers, fallback to None/0 if empty
        try:
            user.cgpa = float(data.get("cgpa")) if data.get("cgpa") else None
        except ValueError:
            user.cgpa = None

        try:
            user.grad_year = int(data.get("grad_year")) if data.get("grad_year") else None
        except ValueError:
            user.grad_year = None

        try:
            user.experience_years = int(data.get("experience_years")) if data.get("experience_years") else 0
        except ValueError:
            user.experience_years = 0

    db.session.add(user)
    db.session.commit()

    return jsonify({
        "msg": "User registered successfully",
        "user_id": user.id
    }), 201


@auth_bp.route("/login", methods=["POST", "OPTIONS"])
def login():
    # Handle CORS preflight
    if request.method == "OPTIONS":
        return jsonify({}), 200
        
    data = request.json or {}
    email = data.get("email")
    password = data.get("password")
    
    if not email or not password:
        return jsonify({"msg": "Email and password required"}), 400
        
    user = User.query.filter_by(email=email).first()
    
    if not user or not check_password_hash(user.password, password):
        return jsonify({"msg": "Invalid credentials"}), 401
        
    if user.blacklisted or not user.active:
        return jsonify({"msg": "Account disabled"}), 403
        
    if user.role == "company" and not user.approved:
        return jsonify({"msg": "Company not yet approved by admin"}), 403
        
    # Create token with string identity
    token = create_access_token(identity=str(user.id))
    
    return jsonify({
        "access_token": token,
        "user": {
            "id": user.id,
            "email": user.email,
            "role": user.role,
            "name": user.name
        }
    }), 200