from flask import Blueprint, request, jsonify, g
from models import SessionLocal, User, StudentProfile
from utils.auth import hash_password, verify_password, create_token, jwt_required
from utils.validators import validate_email, validate_password, clean_string

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    full_name = clean_string(data.get("full_name"), 120)
    email = clean_string(data.get("email"), 150).lower()
    password = data.get("password", "")
    education = clean_string(data.get("education_qualification"), 80)
    college = clean_string(data.get("college_name"), 180)
    phone = clean_string(data.get("phone"), 30)

    if not full_name or len(full_name) < 2:
        return jsonify({"error": "Please enter your full name (at least 2 characters)."}), 400
    if not validate_email(email):
        return jsonify({"error": "Please provide a valid email address."}), 400
    ok, msg = validate_password(password)
    if not ok:
        return jsonify({"error": msg}), 400

    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            return jsonify({"error": "An account with this email already exists."}), 409

        user = User(
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            role="student",
            is_active=True,
        )
        db.add(user)
        db.flush()

        profile = StudentProfile(
            user_id=user.id,
            phone=phone,
            education_qualification=education,
            college_name=college,
        )
        db.add(profile)
        db.flush()
        db.refresh(profile)
        profile.profile_completion = profile.calculate_completion()
        db.commit()

        token = create_token(user)
        return (
            jsonify(
                {
                    "message": "Registration successful!",
                    "token": token,
                    "user": user.to_dict(),
                    "profile": profile.to_dict(),
                }
            ),
            201,
        )
    except Exception as exc:
        db.rollback()
        return jsonify({"error": f"Registration failed: {str(exc)}"}), 500
    finally:
        db.close()


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = clean_string(data.get("email"), 150).lower()
    password = data.get("password", "")
    expected_role = clean_string(data.get("role"), 20).lower()

    if not validate_email(email) or not password:
        return jsonify({"error": "Please enter a valid email and password."}), 400

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        if not user or not verify_password(user.password_hash, password):
            return jsonify({"error": "Invalid email or password."}), 401
        if not user.is_active:
            return jsonify({"error": "Your account has been deactivated. Contact the administrator."}), 403
        if expected_role in ("admin", "student") and user.role != expected_role:
            return jsonify({"error": f"This account does not have {expected_role} access."}), 403

        token = create_token(user)
        payload = {
            "message": "Login successful!",
            "token": token,
            "user": user.to_dict(),
        }
        if user.role == "student" and user.profile:
            payload["profile"] = user.profile.to_dict()
        return jsonify(payload), 200
    finally:
        db.close()


@auth_bp.route("/profile", methods=["GET"])
@jwt_required
def auth_profile():
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == g.current_user_id).first()
        if not user:
            return jsonify({"error": "User not found."}), 404
        result = {"user": user.to_dict()}
        if user.profile:
            result["profile"] = user.profile.to_dict()
        return jsonify(result), 200
    finally:
        db.close()


@auth_bp.route("/logout", methods=["POST"])
@jwt_required
def logout():
    return jsonify({"message": "Logged out successfully."}), 200
