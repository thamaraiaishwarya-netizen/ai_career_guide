import json
import os
from collections import Counter
import pandas as pd
from flask import Blueprint, request, jsonify
from sqlalchemy import func
from config import Config
from models import (
    SessionLocal,
    User,
    StudentProfile,
    Skill,
    CareerCategory,
    CareerRequirement,
    Assessment,
    CareerRecommendation,
    LearningResource,
    LearningProgress,
    ContactMessage,
)
from utils.auth import admin_required
from utils.validators import clean_string, safe_float, safe_int, sanitize_proficiency
from services.feature_config import FEATURE_COLUMNS
from ml_model.train_model import train_and_save_models
from ml_model.recommender import get_recommender, reload_recommender

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.route("/dashboard", methods=["GET"])
@admin_required
def admin_dashboard():
    db = SessionLocal()
    try:
        total_students = db.query(User).filter(User.role == "student").count()
        active_students = db.query(User).filter(User.role == "student", User.is_active == True).count()
        total_assessments = db.query(Assessment).count()
        total_careers = db.query(CareerCategory).count()
        total_skills = db.query(Skill).count()
        total_resources = db.query(LearningResource).count()
        total_messages = db.query(ContactMessage).count()

        avg_overall = db.query(func.avg(Assessment.overall_score)).scalar() or 0.0
        avg_academic = db.query(func.avg(StudentProfile.academic_percentage)).scalar() or 0.0

        # Popular career choices based on rank=1 recommendations
        top_recs = (
            db.query(CareerRecommendation)
            .filter(CareerRecommendation.rank == 1)
            .all()
        )
        career_counter = Counter(r.career.name for r in top_recs if r.career)
        popular_careers = [
            {"career": name, "count": count}
            for name, count in career_counter.most_common(8)
        ]

        # Average assessment scores by category
        avg_scores = {
            "technical_interest": round(db.query(func.avg(Assessment.technical_interest_score)).scalar() or 0.0, 1),
            "programming": round(db.query(func.avg(Assessment.programming_score)).scalar() or 0.0, 1),
            "logical_reasoning": round(db.query(func.avg(Assessment.logical_reasoning_score)).scalar() or 0.0, 1),
            "problem_solving": round(db.query(func.avg(Assessment.problem_solving_score)).scalar() or 0.0, 1),
            "communication": round(db.query(func.avg(Assessment.communication_score)).scalar() or 0.0, 1),
        }

        # Education distribution
        profiles = db.query(StudentProfile).all()
        edu_counter = Counter((p.education_qualification or "Unspecified") for p in profiles)
        education_distribution = [
            {"education": k, "count": v} for k, v in edu_counter.most_common(6)
        ]

        # Domain distribution of careers
        careers = db.query(CareerCategory).all()
        dom_counter = Counter(c.domain for c in careers)
        domain_distribution = [{"domain": k, "count": v} for k, v in dom_counter.items()]

        recommender = get_recommender()
        return (
            jsonify(
                {
                    "stats": {
                        "total_students": total_students,
                        "active_students": active_students,
                        "total_assessments": total_assessments,
                        "total_careers": total_careers,
                        "total_skills": total_skills,
                        "total_resources": total_resources,
                        "total_messages": total_messages,
                        "avg_assessment_score": round(float(avg_overall), 1),
                        "avg_academic_percentage": round(float(avg_academic), 1),
                    },
                    "popular_careers": popular_careers,
                    "avg_scores": avg_scores,
                    "education_distribution": education_distribution,
                    "domain_distribution": domain_distribution,
                    "model_metrics": recommender.metrics,
                }
            ),
            200,
        )
    finally:
        db.close()


@admin_bp.route("/students", methods=["GET"])
@admin_required
def list_students():
    search = clean_string(request.args.get("search"), 100).lower()
    db = SessionLocal()
    try:
        users = (
            db.query(User)
            .filter(User.role == "student")
            .order_by(User.created_at.desc())
            .all()
        )
        result = []
        for u in users:
            if search and search not in u.full_name.lower() and search not in u.email.lower():
                continue
            prof = u.profile
            top_rec = None
            assessments_count = 0
            latest_score = None
            if prof:
                assessments_count = len(prof.assessments)
                if prof.assessments:
                    latest = max(prof.assessments, key=lambda a: a.completed_at)
                    latest_score = round(latest.overall_score, 1)
                if prof.recommendations:
                    rank1 = [r for r in prof.recommendations if r.rank == 1]
                    if rank1:
                        latest_r = max(rank1, key=lambda r: r.created_at)
                        top_rec = {
                            "career_name": latest_r.career.name if latest_r.career else "",
                            "match_score": round(latest_r.match_score, 1),
                        }
            result.append(
                {
                    "id": u.id,
                    "full_name": u.full_name,
                    "email": u.email,
                    "is_active": u.is_active,
                    "created_at": u.created_at.isoformat() if u.created_at else None,
                    "education_qualification": prof.education_qualification if prof else "",
                    "college_name": prof.college_name if prof else "",
                    "academic_percentage": prof.academic_percentage if prof else None,
                    "profile_completion": prof.calculate_completion() if prof else 0,
                    "skills_count": len(prof.skills) if prof else 0,
                    "assessments_count": assessments_count,
                    "latest_assessment_score": latest_score,
                    "top_recommendation": top_rec,
                }
            )
        return jsonify({"students": result}), 200
    finally:
        db.close()


@admin_bp.route("/students/<int:user_id>", methods=["PUT"])
@admin_required
def update_student(user_id):
    data = request.get_json(silent=True) or {}
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id, User.role == "student").first()
        if not user:
            return jsonify({"error": "Student not found."}), 404
        if "is_active" in data:
            user.is_active = bool(data["is_active"])
        if "full_name" in data:
            fn = clean_string(data["full_name"], 120)
            if fn:
                user.full_name = fn
        db.commit()
        return jsonify({"message": "Student updated successfully.", "student": user.to_dict()}), 200
    except Exception as exc:
        db.rollback()
        return jsonify({"error": f"Failed to update student: {str(exc)}"}), 500
    finally:
        db.close()


@admin_bp.route("/students/<int:user_id>", methods=["DELETE"])
@admin_required
def delete_student(user_id):
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id, User.role == "student").first()
        if not user:
            return jsonify({"error": "Student not found."}), 404
        db.delete(user)
        db.commit()
        return jsonify({"message": "Student account deleted."}), 200
    finally:
        db.close()


@admin_bp.route("/careers", methods=["GET"])
@admin_required
def admin_list_careers():
    db = SessionLocal()
    try:
        careers = db.query(CareerCategory).order_by(CareerCategory.name.asc()).all()
        return jsonify({"careers": [c.to_dict(include_requirements=True) for c in careers]}), 200
    finally:
        db.close()


def _parse_str_list(val):
    if isinstance(val, list):
        return [clean_string(x, 120) for x in val if clean_string(x, 120)]
    if isinstance(val, str):
        return [clean_string(x, 120) for x in val.split(",") if clean_string(x, 120)]
    return []


@admin_bp.route("/careers", methods=["POST"])
@admin_required
def create_career():
    data = request.get_json(silent=True) or {}
    name = clean_string(data.get("name"), 120)
    domain = clean_string(data.get("domain"), 80)
    description = clean_string(data.get("description"), 1000)

    if not name or not domain or not description:
        return jsonify({"error": "Career name, domain, and description are required."}), 400

    db = SessionLocal()
    try:
        existing = db.query(CareerCategory).filter(CareerCategory.name.ilike(name)).first()
        if existing:
            return jsonify({"error": "A career with this name already exists."}), 409

        career = CareerCategory(
            name=name,
            domain=domain,
            description=description,
            avg_salary_lpa=clean_string(data.get("avg_salary_lpa"), 40) or "6 - 14 LPA",
            avg_salary_usd=clean_string(data.get("avg_salary_usd"), 40) or "$75k - $125k",
            growth_rate=clean_string(data.get("growth_rate"), 30) or "18% YoY",
            demand_level=clean_string(data.get("demand_level"), 20) or "High",
            min_academic_percentage=safe_float(data.get("min_academic_percentage"), 60.0, 0, 100),
            education_paths=json.dumps(_parse_str_list(data.get("education_paths"))),
            interest_keywords=json.dumps(_parse_str_list(data.get("interest_keywords"))),
            key_responsibilities=json.dumps(_parse_str_list(data.get("key_responsibilities"))),
            recommended_languages=json.dumps(_parse_str_list(data.get("recommended_languages"))),
            recommended_frameworks=json.dumps(_parse_str_list(data.get("recommended_frameworks"))),
            work_style=clean_string(data.get("work_style"), 40) or "Coding & Building Systems",
        )
        db.add(career)
        db.flush()

        for req in data.get("required_skills", []):
            skill_id = safe_int(req.get("skill_id"))
            if skill_id:
                sk = db.query(Skill).filter(Skill.id == skill_id).first()
                if sk:
                    db.add(
                        CareerRequirement(
                            career_id=career.id,
                            skill_id=sk.id,
                            required_level=sanitize_proficiency(req.get("required_level", "intermediate")),
                            importance_weight=safe_float(req.get("importance_weight"), 1.0, 0.2, 3.0),
                            is_core=bool(req.get("is_core", True)),
                        )
                    )

        db.commit()
        db.refresh(career)
        return jsonify({"message": "Career category created!", "career": career.to_dict(True)}), 201
    except Exception as exc:
        db.rollback()
        return jsonify({"error": f"Failed to create career: {str(exc)}"}), 500
    finally:
        db.close()


@admin_bp.route("/careers", methods=["PUT"])
@admin_bp.route("/careers/<int:career_id>", methods=["PUT"])
@admin_required
def update_career(career_id=None):
    data = request.get_json(silent=True) or {}
    cid = career_id or safe_int(data.get("id"))
    if not cid:
        return jsonify({"error": "Career ID is required."}), 400

    db = SessionLocal()
    try:
        career = db.query(CareerCategory).filter(CareerCategory.id == cid).first()
        if not career:
            return jsonify({"error": "Career category not found."}), 404

        for field in ("name", "domain", "description", "avg_salary_lpa", "avg_salary_usd", "growth_rate", "demand_level", "work_style"):
            if field in data and data[field] is not None:
                setattr(career, field, clean_string(data[field], 1000 if field == "description" else 120))

        if "min_academic_percentage" in data:
            career.min_academic_percentage = safe_float(data["min_academic_percentage"], 60.0, 0, 100)

        for list_field in ("education_paths", "interest_keywords", "key_responsibilities", "recommended_languages", "recommended_frameworks"):
            if list_field in data:
                setattr(career, list_field, json.dumps(_parse_str_list(data[list_field])))

        if "required_skills" in data and isinstance(data["required_skills"], list):
            db.query(CareerRequirement).filter(CareerRequirement.career_id == career.id).delete()
            seen = set()
            for req in data["required_skills"]:
                sk_id = safe_int(req.get("skill_id"))
                if sk_id and sk_id not in seen:
                    sk = db.query(Skill).filter(Skill.id == sk_id).first()
                    if sk:
                        seen.add(sk_id)
                        db.add(
                            CareerRequirement(
                                career_id=career.id,
                                skill_id=sk.id,
                                required_level=sanitize_proficiency(req.get("required_level", "intermediate")),
                                importance_weight=safe_float(req.get("importance_weight"), 1.0, 0.2, 3.0),
                                is_core=bool(req.get("is_core", True)),
                            )
                        )

        db.commit()
        db.refresh(career)
        return jsonify({"message": "Career category updated!", "career": career.to_dict(True)}), 200
    except Exception as exc:
        db.rollback()
        return jsonify({"error": f"Failed to update career: {str(exc)}"}), 500
    finally:
        db.close()


@admin_bp.route("/careers", methods=["DELETE"])
@admin_bp.route("/careers/<int:career_id>", methods=["DELETE"])
@admin_required
def delete_career(career_id=None):
    data = request.get_json(silent=True) or {}
    cid = career_id or safe_int(request.args.get("id") or data.get("id"))
    if not cid:
        return jsonify({"error": "Career ID is required."}), 400
    db = SessionLocal()
    try:
        career = db.query(CareerCategory).filter(CareerCategory.id == cid).first()
        if not career:
            return jsonify({"error": "Career category not found."}), 404
        db.delete(career)
        db.commit()
        return jsonify({"message": "Career category deleted."}), 200
    finally:
        db.close()


@admin_bp.route("/skills", methods=["POST"])
@admin_required
def create_skill():
    data = request.get_json(silent=True) or {}
    name = clean_string(data.get("name"), 100)
    category = clean_string(data.get("category"), 60) or "General"
    description = clean_string(data.get("description"), 400)
    if not name:
        return jsonify({"error": "Skill name is required."}), 400
    db = SessionLocal()
    try:
        if db.query(Skill).filter(Skill.name.ilike(name)).first():
            return jsonify({"error": "Skill already exists."}), 409
        sk = Skill(name=name, category=category, description=description)
        db.add(sk)
        db.commit()
        db.refresh(sk)
        return jsonify({"message": "Skill added!", "skill": sk.to_dict()}), 201
    finally:
        db.close()


@admin_bp.route("/skills/<int:skill_id>", methods=["PUT"])
@admin_required
def update_skill(skill_id):
    data = request.get_json(silent=True) or {}
    db = SessionLocal()
    try:
        sk = db.query(Skill).filter(Skill.id == skill_id).first()
        if not sk:
            return jsonify({"error": "Skill not found."}), 404
        if "name" in data and clean_string(data["name"], 100):
            sk.name = clean_string(data["name"], 100)
        if "category" in data and clean_string(data["category"], 60):
            sk.category = clean_string(data["category"], 60)
        if "description" in data:
            sk.description = clean_string(data["description"], 400)
        db.commit()
        db.refresh(sk)
        return jsonify({"message": "Skill updated!", "skill": sk.to_dict()}), 200
    finally:
        db.close()


@admin_bp.route("/skills/<int:skill_id>", methods=["DELETE"])
@admin_required
def delete_skill(skill_id):
    db = SessionLocal()
    try:
        sk = db.query(Skill).filter(Skill.id == skill_id).first()
        if not sk:
            return jsonify({"error": "Skill not found."}), 404
        db.delete(sk)
        db.commit()
        return jsonify({"message": "Skill deleted."}), 200
    finally:
        db.close()


@admin_bp.route("/resources", methods=["GET"])
@admin_required
def admin_list_resources():
    career_id = safe_int(request.args.get("career_id"))
    db = SessionLocal()
    try:
        query = db.query(LearningResource)
        if career_id:
            query = query.filter(LearningResource.career_id == career_id)
        resources = query.order_by(LearningResource.career_id.asc(), LearningResource.sort_order.asc()).all()
        return jsonify({"resources": [r.to_dict() for r in resources]}), 200
    finally:
        db.close()


@admin_bp.route("/resources", methods=["POST"])
@admin_required
def create_resource():
    data = request.get_json(silent=True) or {}
    career_id = safe_int(data.get("career_id"))
    title = clean_string(data.get("title"), 180)
    url = clean_string(data.get("url"), 350)
    stage = clean_string(data.get("stage"), 20).lower() or "beginner"
    if not career_id or not title or not url:
        return jsonify({"error": "Career, title, and URL are required."}), 400
    if stage not in ("beginner", "intermediate", "advanced"):
        stage = "beginner"

    db = SessionLocal()
    try:
        career = db.query(CareerCategory).filter(CareerCategory.id == career_id).first()
        if not career:
            return jsonify({"error": "Career not found."}), 404
        res = LearningResource(
            career_id=career.id,
            skill_id=safe_int(data.get("skill_id")) or None,
            title=title,
            stage=stage,
            resource_type=clean_string(data.get("resource_type"), 40) or "Course",
            provider=clean_string(data.get("provider"), 80) or "Free Resource",
            url=url,
            duration_hours=safe_int(data.get("duration_hours"), 6, 1, 200),
            description=clean_string(data.get("description"), 500),
            sort_order=safe_int(data.get("sort_order"), 1, 1, 100),
        )
        db.add(res)
        db.commit()
        db.refresh(res)
        return jsonify({"message": "Learning resource created!", "resource": res.to_dict()}), 201
    finally:
        db.close()


@admin_bp.route("/resources/<int:resource_id>", methods=["DELETE"])
@admin_required
def delete_resource(resource_id):
    db = SessionLocal()
    try:
        res = db.query(LearningResource).filter(LearningResource.id == resource_id).first()
        if not res:
            return jsonify({"error": "Resource not found."}), 404
        db.delete(res)
        db.commit()
        return jsonify({"message": "Learning resource deleted."}), 200
    finally:
        db.close()


@admin_bp.route("/dataset", methods=["GET"])
@admin_required
def get_dataset_info():
    dataset_path = Config.DATASET_PATH
    if not os.path.exists(dataset_path):
        return jsonify({"rows": 0, "columns": [], "preview": [], "career_counts": {}}), 200
    df = pd.read_csv(dataset_path)
    preview = df.head(25).round(1).to_dict(orient="records")
    recommender = get_recommender()
    return (
        jsonify(
            {
                "rows": int(len(df)),
                "columns": list(df.columns),
                "preview": preview,
                "career_counts": {k: int(v) for k, v in df["career"].value_counts().sort_index().items()},
                "model_metrics": recommender.metrics,
            }
        ),
        200,
    )


@admin_bp.route("/dataset/retrain", methods=["POST"])
@admin_required
def retrain_models():
    if Config.IS_VERCEL:
        return (
            jsonify(
                {
                    "error": (
                        "Live model retraining is disabled on Vercel's read-only serverless filesystem. "
                        "Run `python ml_model/train_model.py` locally and push the updated "
                        "`ml_model/career_model.joblib` to GitHub to redeploy."
                    )
                }
            ),
            400,
        )
    try:
        metrics = train_and_save_models(Config.DATASET_PATH, Config.ML_MODEL_DIR)
        reload_recommender()
        return jsonify({"message": "ML models retrained and reloaded successfully!", "metrics": metrics}), 200
    except Exception as exc:
        return jsonify({"error": f"Retraining failed: {str(exc)}"}), 500


@admin_bp.route("/messages", methods=["GET"])
@admin_required
def list_messages():
    db = SessionLocal()
    try:
        msgs = db.query(ContactMessage).order_by(ContactMessage.created_at.desc()).limit(50).all()
        return jsonify({"messages": [m.to_dict() for m in msgs]}), 200
    finally:
        db.close()
