import json
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify, g
from models import (
    SessionLocal,
    StudentProfile,
    Skill,
    CareerCategory,
    Assessment,
    CareerRecommendation,
    LearningResource,
    LearningProgress,
    ContactMessage,
)
from utils.auth import student_required
from utils.validators import clean_string, validate_email, safe_int
from services.skill_gap_service import analyze_skill_gap
from ml_model.recommender import get_recommender, ModelNotLoadedError

career_bp = Blueprint("career", __name__, url_prefix="/api")


def _get_student_profile(db, user_id: int):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()
    if not profile:
        profile = StudentProfile(user_id=user_id)
        db.add(profile)
        db.flush()
    return profile


@career_bp.route("/careers", methods=["GET"])
def list_careers():
    domain = clean_string(request.args.get("domain"), 80)
    db = SessionLocal()
    try:
        query = db.query(CareerCategory)
        if domain:
            query = query.filter(CareerCategory.domain == domain)
        careers = query.order_by(CareerCategory.name.asc()).all()
        return jsonify({"careers": [c.to_dict(include_requirements=True) for c in careers]}), 200
    finally:
        db.close()


@career_bp.route("/career/recommend", methods=["POST"])
@student_required
def generate_recommendations():
    db = SessionLocal()
    try:
        profile = _get_student_profile(db, g.current_user_id)
        db.refresh(profile)

        latest_assessment = (
            db.query(Assessment)
            .filter(Assessment.student_id == profile.id)
            .order_by(Assessment.completed_at.desc())
            .first()
        )
        careers = db.query(CareerCategory).all()
        all_skills = db.query(Skill).all()
        if not careers:
            return jsonify({"error": "No career categories are configured in the database."}), 400

        recommender = get_recommender()
        recs = recommender.recommend(profile, latest_assessment, careers, all_skills, top_n=5)

        saved_recs = []
        for r in recs:
            obj = CareerRecommendation(
                student_id=profile.id,
                assessment_id=latest_assessment.id if latest_assessment else None,
                career_id=r["career_id"],
                match_score=r["match_score"],
                ml_probability=r["ml_probability"],
                dt_prediction_match=r["dt_prediction_match"],
                cosine_similarity_score=r["cosine_similarity_score"],
                academic_fit_score=r["academic_fit_score"],
                explanation=json.dumps(r["explanation"]),
                rank=r["rank"],
            )
            db.add(obj)
            saved_recs.append(obj)

        db.commit()
        for obj in saved_recs:
            db.refresh(obj)

        return (
            jsonify(
                {
                    "message": "Top 5 AI career recommendations generated!",
                    "recommendations": [obj.to_dict() for obj in saved_recs],
                    "model_metrics": {
                        "random_forest_accuracy": recommender.metrics.get("random_forest", {}).get("accuracy"),
                        "decision_tree_accuracy": recommender.metrics.get("decision_tree", {}).get("accuracy"),
                        "algorithms": [
                            "Random Forest Classifier",
                            "Decision Tree Classifier",
                            "Content-Based Filtering",
                            "Cosine Similarity",
                        ],
                    },
                }
            ),
            200,
        )
    except ModelNotLoadedError as exc:
        db.rollback()
        return jsonify({"error": str(exc)}), 503
    except Exception as exc:
        db.rollback()
        return jsonify({"error": f"Failed to generate recommendations: {str(exc)}"}), 500
    finally:
        db.close()


@career_bp.route("/career/recommendations", methods=["GET"])
@student_required
def get_recommendations():
    db = SessionLocal()
    try:
        profile = _get_student_profile(db, g.current_user_id)
        latest_rec = (
            db.query(CareerRecommendation)
            .filter(CareerRecommendation.student_id == profile.id)
            .order_by(CareerRecommendation.id.desc())
            .first()
        )
        if not latest_rec:
            return jsonify({"recommendations": [], "has_recommendations": False}), 200

        # Return the latest batch cleanly ordered by rank
        if latest_rec.assessment_id is not None:
            recs = (
                db.query(CareerRecommendation)
                .filter(
                    CareerRecommendation.student_id == profile.id,
                    CareerRecommendation.assessment_id == latest_rec.assessment_id,
                )
                .order_by(CareerRecommendation.id.desc())
                .limit(5)
                .all()
            )
            recs.sort(key=lambda r: r.rank)
        else:
            recs = (
                db.query(CareerRecommendation)
                .filter(CareerRecommendation.student_id == profile.id)
                .order_by(CareerRecommendation.id.desc())
                .limit(5)
                .all()
            )
            recs.sort(key=lambda r: r.rank)

        recommender = get_recommender()
        return (
            jsonify(
                {
                    "recommendations": [r.to_dict() for r in recs],
                    "has_recommendations": len(recs) > 0,
                    "generated_at": latest_rec.created_at.isoformat() if latest_rec.created_at else None,
                    "model_metrics": {
                        "random_forest_accuracy": recommender.metrics.get("random_forest", {}).get("accuracy"),
                        "decision_tree_accuracy": recommender.metrics.get("decision_tree", {}).get("accuracy"),
                        "top3_accuracy": recommender.metrics.get("random_forest", {}).get("top3_accuracy"),
                        "dataset_rows": recommender.metrics.get("dataset_rows"),
                    },
                }
            ),
            200,
        )
    finally:
        db.close()


@career_bp.route("/career/details", methods=["GET"])
@career_bp.route("/career/details/<int:career_id>", methods=["GET"])
def career_details(career_id=None):
    cid = career_id or safe_int(request.args.get("id") or request.args.get("career_id"))
    if not cid:
        return jsonify({"error": "Please specify a valid career_id."}), 400
    db = SessionLocal()
    try:
        career = db.query(CareerCategory).filter(CareerCategory.id == cid).first()
        if not career:
            return jsonify({"error": "Career category not found."}), 404
        data = career.to_dict(include_requirements=True)
        resources = (
            db.query(LearningResource)
            .filter(LearningResource.career_id == career.id)
            .order_by(LearningResource.sort_order.asc())
            .all()
        )
        data["learning_resources"] = [r.to_dict() for r in resources]
        return jsonify({"career": data}), 200
    finally:
        db.close()


@career_bp.route("/skills", methods=["GET"])
def list_skills():
    category = clean_string(request.args.get("category"), 60)
    db = SessionLocal()
    try:
        query = db.query(Skill)
        if category:
            query = query.filter(Skill.category == category)
        skills = query.order_by(Skill.category.asc(), Skill.name.asc()).all()
        categories = sorted({s.category for s in skills})
        return jsonify({"skills": [s.to_dict() for s in skills], "categories": categories}), 200
    finally:
        db.close()


@career_bp.route("/skills/analyze", methods=["POST"])
@student_required
def skill_gap_endpoint():
    data = request.get_json(silent=True) or {}
    career_id = safe_int(data.get("career_id"))
    db = SessionLocal()
    try:
        profile = _get_student_profile(db, g.current_user_id)
        db.refresh(profile)

        career = None
        if career_id:
            career = db.query(CareerCategory).filter(CareerCategory.id == career_id).first()
        if not career:
            top_rec = (
                db.query(CareerRecommendation)
                .filter(
                    CareerRecommendation.student_id == profile.id,
                    CareerRecommendation.rank == 1,
                )
                .order_by(CareerRecommendation.id.desc())
                .first()
            )
            if top_rec:
                career = top_rec.career
        if not career:
            career = db.query(CareerCategory).order_by(CareerCategory.id.asc()).first()
        if not career:
            return jsonify({"error": "No career categories available."}), 404

        analysis = analyze_skill_gap(profile, career)
        all_careers = db.query(CareerCategory).order_by(CareerCategory.name.asc()).all()
        return (
            jsonify(
                {
                    "analysis": analysis,
                    "available_careers": [{"id": c.id, "name": c.name, "domain": c.domain} for c in all_careers],
                }
            ),
            200,
        )
    finally:
        db.close()


@career_bp.route("/roadmap", methods=["GET"])
@student_required
def get_roadmap():
    career_id = safe_int(request.args.get("career_id"))
    db = SessionLocal()
    try:
        profile = _get_student_profile(db, g.current_user_id)
        career = None
        if career_id:
            career = db.query(CareerCategory).filter(CareerCategory.id == career_id).first()
        if not career:
            top_rec = (
                db.query(CareerRecommendation)
                .filter(
                    CareerRecommendation.student_id == profile.id,
                    CareerRecommendation.rank == 1,
                )
                .order_by(CareerRecommendation.id.desc())
                .first()
            )
            if top_rec:
                career = top_rec.career
        if not career:
            career = db.query(CareerCategory).order_by(CareerCategory.id.asc()).first()
        if not career:
            return jsonify({"error": "No careers found."}), 404

        resources = (
            db.query(LearningResource)
            .filter(LearningResource.career_id == career.id)
            .order_by(LearningResource.sort_order.asc(), LearningResource.id.asc())
            .all()
        )
        progress_rows = (
            db.query(LearningProgress).filter(LearningProgress.student_id == profile.id).all()
        )
        progress_map = {p.resource_id: p for p in progress_rows}

        stages = {"beginner": [], "intermediate": [], "advanced": []}
        completed = 0
        in_progress = 0
        total_hours = 0
        for res in resources:
            p = progress_map.get(res.id)
            status = p.status if p else "not_started"
            notes = p.notes if p else ""
            completed_at = p.completed_at if p else None
            if status == "completed":
                completed += 1
            elif status == "in_progress":
                in_progress += 1
            total_hours += int(res.duration_hours or 0)
            st = (res.stage or "beginner").lower()
            if st not in stages:
                st = "beginner"
            stages[st].append(res.to_dict(status=status, notes=notes, completed_at=completed_at))

        total = len(resources)
        all_careers = db.query(CareerCategory).order_by(CareerCategory.name.asc()).all()

        return (
            jsonify(
                {
                    "career": career.to_dict(include_requirements=True),
                    "stages": stages,
                    "stats": {
                        "total_resources": total,
                        "completed": completed,
                        "in_progress": in_progress,
                        "not_started": max(0, total - completed - in_progress),
                        "completion_percentage": int(round((completed / total) * 100)) if total > 0 else 0,
                        "total_hours": total_hours,
                    },
                    "available_careers": [{"id": c.id, "name": c.name, "domain": c.domain} for c in all_careers],
                }
            ),
            200,
        )
    finally:
        db.close()


@career_bp.route("/roadmap/progress", methods=["PUT"])
@student_required
def update_roadmap_progress():
    data = request.get_json(silent=True) or {}
    resource_id = safe_int(data.get("resource_id"))
    status = clean_string(data.get("status"), 20).lower()
    notes = clean_string(data.get("notes"), 500)

    if not resource_id:
        return jsonify({"error": "resource_id is required."}), 400
    if status not in ("not_started", "in_progress", "completed"):
        return jsonify({"error": "Status must be not_started, in_progress, or completed."}), 400

    db = SessionLocal()
    try:
        profile = _get_student_profile(db, g.current_user_id)
        resource = db.query(LearningResource).filter(LearningResource.id == resource_id).first()
        if not resource:
            return jsonify({"error": "Learning resource not found."}), 404

        progress = (
            db.query(LearningProgress)
            .filter(
                LearningProgress.student_id == profile.id,
                LearningProgress.resource_id == resource.id,
            )
            .first()
        )
        if not progress:
            progress = LearningProgress(
                student_id=profile.id,
                resource_id=resource.id,
                status=status,
                notes=notes,
                completed_at=datetime.now(timezone.utc) if status == "completed" else None,
            )
            db.add(progress)
        else:
            progress.status = status
            if "notes" in data:
                progress.notes = notes
            progress.completed_at = datetime.now(timezone.utc) if status == "completed" else None

        db.commit()
        db.refresh(progress)
        return jsonify({"message": "Learning progress saved!", "progress": progress.to_dict()}), 200
    except Exception as exc:
        db.rollback()
        return jsonify({"error": f"Failed to update progress: {str(exc)}"}), 500
    finally:
        db.close()


@career_bp.route("/contact", methods=["POST"])
def submit_contact():
    data = request.get_json(silent=True) or {}
    name = clean_string(data.get("name"), 120)
    email = clean_string(data.get("email"), 150)
    subject = clean_string(data.get("subject"), 180)
    message = clean_string(data.get("message"), 2000)

    if not name or not validate_email(email) or not subject or not message:
        return jsonify({"error": "Please fill in all fields with a valid email address."}), 400

    db = SessionLocal()
    try:
        msg = ContactMessage(name=name, email=email, subject=subject, message=message)
        db.add(msg)
        db.commit()
        return jsonify({"message": "Thank you for reaching out! Your message has been received."}), 201
    except Exception as exc:
        db.rollback()
        return jsonify({"error": f"Failed to send message: {str(exc)}"}), 500
    finally:
        db.close()
