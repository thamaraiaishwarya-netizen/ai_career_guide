import json
from flask import Blueprint, request, jsonify, g
from models import (
    SessionLocal,
    User,
    StudentProfile,
    Skill,
    StudentSkill,
    CareerCategory,
    Assessment,
    AssessmentAnswer,
    CareerRecommendation,
    LearningResource,
    LearningProgress,
)
from utils.auth import student_required
from utils.validators import (
    clean_string,
    validate_phone,
    parse_date,
    safe_float,
    safe_int,
    sanitize_proficiency,
)
from services.feature_config import ASSESSMENT_QUESTIONS, DOMAINS, WORK_PREFERENCES
from ml_model.recommender import get_recommender, ModelNotLoadedError

student_bp = Blueprint("student", __name__, url_prefix="/api/student")


def _get_or_create_profile(db, user_id: int) -> StudentProfile:
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()
    if not profile:
        profile = StudentProfile(user_id=user_id)
        db.add(profile)
        db.flush()
    return profile


@student_bp.route("/profile", methods=["GET"])
@student_required
def get_profile():
    db = SessionLocal()
    try:
        profile = _get_or_create_profile(db, g.current_user_id)
        db.refresh(profile)
        return jsonify({"profile": profile.to_dict()}), 200
    finally:
        db.close()


@student_bp.route("/profile", methods=["PUT"])
@student_required
def update_profile():
    data = request.get_json(silent=True) or {}
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == g.current_user_id).first()
        if not user:
            return jsonify({"error": "User not found."}), 404
        profile = _get_or_create_profile(db, user.id)

        if "full_name" in data:
            full_name = clean_string(data.get("full_name"), 120)
            if not full_name or len(full_name) < 2:
                return jsonify({"error": "Full name must be at least 2 characters."}), 400
            user.full_name = full_name

        if "phone" in data:
            phone = clean_string(data.get("phone"), 30)
            if not validate_phone(phone):
                return jsonify({"error": "Please enter a valid phone number."}), 400
            profile.phone = phone

        if "date_of_birth" in data:
            raw_dob = data.get("date_of_birth")
            if raw_dob:
                parsed_dob = parse_date(raw_dob)
                if not parsed_dob:
                    return jsonify({"error": "Invalid date of birth format (use YYYY-MM-DD)."}), 400
                profile.date_of_birth = parsed_dob
            else:
                profile.date_of_birth = None

        if "education_qualification" in data:
            profile.education_qualification = clean_string(data.get("education_qualification"), 80)
        if "college_name" in data:
            profile.college_name = clean_string(data.get("college_name"), 180)
        if "department" in data:
            profile.department = clean_string(data.get("department"), 120)
        if "graduation_year" in data:
            raw_year = data.get("graduation_year")
            profile.graduation_year = safe_int(raw_year, None, 1995, 2035) if raw_year else None
        if "academic_percentage" in data:
            raw_pct = data.get("academic_percentage")
            if raw_pct is not None and raw_pct != "":
                pct = safe_float(raw_pct, None)
                if pct is None or pct < 0 or pct > 100:
                    return jsonify({"error": "Academic percentage must be between 0 and 100."}), 400
                profile.academic_percentage = round(pct, 2)
            else:
                profile.academic_percentage = None

        if "bio" in data:
            profile.bio = clean_string(data.get("bio"), 600)

        if "soft_skills" in data:
            soft = data.get("soft_skills")
            if isinstance(soft, str):
                soft = [x.strip() for x in soft.split(",") if x.strip()]
            elif not isinstance(soft, list):
                soft = []
            profile.soft_skills = json.dumps([clean_string(x, 60) for x in soft if clean_string(x, 60)])

        if "career_interests" in data:
            interests = data.get("career_interests")
            if isinstance(interests, str):
                interests = [x.strip() for x in interests.split(",") if x.strip()]
            elif not isinstance(interests, list):
                interests = []
            profile.career_interests = json.dumps(
                [clean_string(x, 60) for x in interests if clean_string(x, 60)]
            )

        if "technical_skills" in data and isinstance(data["technical_skills"], list):
            # Replace student technical skills safely
            db.query(StudentSkill).filter(StudentSkill.student_id == profile.id).delete()
            seen_skill_ids = set()
            for item in data["technical_skills"]:
                if isinstance(item, dict):
                    skill_id = safe_int(item.get("skill_id"))
                    skill_name = clean_string(item.get("name"), 100)
                    prof_lvl = sanitize_proficiency(item.get("proficiency_level", "beginner"))
                else:
                    skill_id = None
                    skill_name = clean_string(item, 100)
                    prof_lvl = "intermediate"

                skill = None
                if skill_id:
                    skill = db.query(Skill).filter(Skill.id == skill_id).first()
                elif skill_name:
                    skill = db.query(Skill).filter(Skill.name.ilike(skill_name)).first()
                    if not skill:
                        skill = Skill(name=skill_name, category="General", description="Added via student profile")
                        db.add(skill)
                        db.flush()

                if skill and skill.id not in seen_skill_ids:
                    seen_skill_ids.add(skill.id)
                    db.add(
                        StudentSkill(
                            student_id=profile.id,
                            skill_id=skill.id,
                            proficiency_level=prof_lvl,
                        )
                    )

        db.flush()
        db.refresh(profile)
        profile.profile_completion = profile.calculate_completion()
        db.commit()

        return jsonify({"message": "Profile updated successfully!", "profile": profile.to_dict()}), 200
    except Exception as exc:
        db.rollback()
        return jsonify({"error": f"Failed to update profile: {str(exc)}"}), 500
    finally:
        db.close()


@student_bp.route("/assessment-questions", methods=["GET"])
@student_required
def get_assessment_questions():
    return (
        jsonify(
            {
                "questions": ASSESSMENT_QUESTIONS,
                "domains": DOMAINS,
                "work_preferences": WORK_PREFERENCES,
            }
        ),
        200,
    )


@student_bp.route("/assessment", methods=["POST"])
@student_required
def submit_assessment():
    data = request.get_json(silent=True) or {}
    answers = data.get("answers", [])
    preferred_domains = data.get("preferred_domains", [])
    work_preference = clean_string(data.get("work_preference"), 60) or "Coding & Building Systems"

    if not isinstance(preferred_domains, list):
        preferred_domains = [str(preferred_domains)] if preferred_domains else []
    preferred_domains = [clean_string(d, 80) for d in preferred_domains if clean_string(d, 80)]

    # Support either structured question answers OR direct category scores
    category_buckets = {
        "technical_interest": [],
        "programming": [],
        "logical_reasoning": [],
        "problem_solving": [],
        "communication": [],
    }
    question_lookup = {q["id"]: q for q in ASSESSMENT_QUESTIONS}
    answer_rows = []

    if isinstance(answers, list) and len(answers) > 0:
        for ans in answers:
            qid = clean_string(ans.get("question_id"), 40)
            selected = clean_string(ans.get("selected_option"), 255)
            q_def = question_lookup.get(qid)
            if q_def:
                cat = q_def["category"]
                matched_opt = next((o for o in q_def["options"] if o["label"] == selected), None)
                score_val = float(matched_opt["score"]) if matched_opt else safe_float(ans.get("score_value"), 50.0, 0, 100)
                q_text = q_def["question"]
            else:
                cat = clean_string(ans.get("category"), 50)
                score_val = safe_float(ans.get("score_value"), 50.0, 0, 100)
                q_text = clean_string(ans.get("question_text"), 300)

            if cat in category_buckets:
                category_buckets[cat].append(score_val)
                answer_rows.append(
                    {
                        "question_id": qid or f"{cat}_{len(answer_rows)+1}",
                        "category": cat,
                        "question_text": q_text,
                        "selected_option": selected or "Submitted",
                        "score_value": score_val,
                    }
                )

    def avg_or_fallback(cat_key, payload_key):
        vals = category_buckets[cat_key]
        if vals:
            return round(sum(vals) / len(vals), 1)
        return round(safe_float(data.get(payload_key), 65.0, 0.0, 100.0), 1)

    ti_score = avg_or_fallback("technical_interest", "technical_interest_score")
    prog_score = avg_or_fallback("programming", "programming_score")
    log_score = avg_or_fallback("logical_reasoning", "logical_reasoning_score")
    ps_score = avg_or_fallback("problem_solving", "problem_solving_score")
    comm_score = avg_or_fallback("communication", "communication_score")
    overall = round((ti_score + prog_score + log_score + ps_score + comm_score) / 5.0, 1)

    if not preferred_domains:
        return jsonify({"error": "Please select at least one preferred career domain."}), 400

    db = SessionLocal()
    try:
        profile = _get_or_create_profile(db, g.current_user_id)
        db.refresh(profile)

        assessment = Assessment(
            student_id=profile.id,
            technical_interest_score=ti_score,
            programming_score=prog_score,
            logical_reasoning_score=log_score,
            problem_solving_score=ps_score,
            communication_score=comm_score,
            preferred_domains=json.dumps(preferred_domains),
            work_preference=work_preference,
            overall_score=overall,
        )
        db.add(assessment)
        db.flush()

        for row in answer_rows:
            db.add(
                AssessmentAnswer(
                    assessment_id=assessment.id,
                    question_id=row["question_id"],
                    category=row["category"],
                    question_text=row["question_text"],
                    selected_option=row["selected_option"],
                    score_value=row["score_value"],
                )
            )

        # Immediately run ML recommender using trained Joblib models + cosine similarity
        careers = db.query(CareerCategory).all()
        all_skills = db.query(Skill).all()
        recommender = get_recommender()
        recs = recommender.recommend(profile, assessment, careers, all_skills, top_n=5)

        saved_recs = []
        for r in recs:
            rec_obj = CareerRecommendation(
                student_id=profile.id,
                assessment_id=assessment.id,
                career_id=r["career_id"],
                match_score=r["match_score"],
                ml_probability=r["ml_probability"],
                dt_prediction_match=r["dt_prediction_match"],
                cosine_similarity_score=r["cosine_similarity_score"],
                academic_fit_score=r["academic_fit_score"],
                explanation=json.dumps(r["explanation"]),
                rank=r["rank"],
            )
            db.add(rec_obj)
            saved_recs.append(rec_obj)

        db.commit()
        for obj in saved_recs:
            db.refresh(obj)

        return (
            jsonify(
                {
                    "message": "Assessment completed and AI recommendations generated!",
                    "assessment": assessment.to_dict(include_answers=True),
                    "recommendations": [obj.to_dict() for obj in saved_recs],
                }
            ),
            201,
        )
    except ModelNotLoadedError as exc:
        db.rollback()
        return jsonify({"error": str(exc)}), 503
    except Exception as exc:
        db.rollback()
        return jsonify({"error": f"Failed to submit assessment: {str(exc)}"}), 500
    finally:
        db.close()


@student_bp.route("/assessments", methods=["GET"])
@student_required
def get_assessment_history():
    db = SessionLocal()
    try:
        profile = _get_or_create_profile(db, g.current_user_id)
        assessments = (
            db.query(Assessment)
            .filter(Assessment.student_id == profile.id)
            .order_by(Assessment.completed_at.desc())
            .all()
        )
        return jsonify({"assessments": [a.to_dict(include_answers=False) for a in assessments]}), 200
    finally:
        db.close()


@student_bp.route("/dashboard", methods=["GET"])
@student_required
def student_dashboard():
    db = SessionLocal()
    try:
        profile = _get_or_create_profile(db, g.current_user_id)
        db.refresh(profile)

        latest_assessment = (
            db.query(Assessment)
            .filter(Assessment.student_id == profile.id)
            .order_by(Assessment.completed_at.desc())
            .first()
        )
        assessment_count = db.query(Assessment).filter(Assessment.student_id == profile.id).count()

        if latest_assessment:
            top_recs = (
                db.query(CareerRecommendation)
                .filter(
                    CareerRecommendation.student_id == profile.id,
                    CareerRecommendation.assessment_id == latest_assessment.id,
                )
                .order_by(CareerRecommendation.rank.asc())
                .limit(5)
                .all()
            )
        else:
            top_recs = (
                db.query(CareerRecommendation)
                .filter(CareerRecommendation.student_id == profile.id)
                .order_by(CareerRecommendation.id.desc())
                .limit(5)
                .all()
            )
            top_recs.sort(key=lambda r: r.rank)

        # Skill level breakdown
        level_counts = {"beginner": 0, "intermediate": 0, "advanced": 0}
        for ss in profile.skills:
            lvl = (ss.proficiency_level or "beginner").lower()
            if lvl in level_counts:
                level_counts[lvl] += 1

        # Roadmap progress on top recommended career
        roadmap_summary = {"career_name": None, "career_id": None, "completed": 0, "in_progress": 0, "total": 0, "percentage": 0}
        progress_rows = db.query(LearningProgress).filter(LearningProgress.student_id == profile.id).all()
        progress_map = {p.resource_id: p for p in progress_rows}

        if top_recs and top_recs[0].career:
            top_career = top_recs[0].career
            resources = db.query(LearningResource).filter(LearningResource.career_id == top_career.id).all()
            completed = sum(1 for r in resources if progress_map.get(r.id) and progress_map[r.id].status == "completed")
            in_prog = sum(1 for r in resources if progress_map.get(r.id) and progress_map[r.id].status == "in_progress")
            total = len(resources)
            roadmap_summary = {
                "career_id": top_career.id,
                "career_name": top_career.name,
                "completed": completed,
                "in_progress": in_prog,
                "total": total,
                "percentage": int(round((completed / total) * 100)) if total > 0 else 0,
            }

        # Skill gap completion for top career
        top_skill_gap = 0
        if top_recs and top_recs[0].career:
            from services.skill_gap_service import analyze_skill_gap
            gap = analyze_skill_gap(profile, top_recs[0].career)
            top_skill_gap = gap["completion_percentage"]

        # Recent activities timeline
        activities = []
        if latest_assessment:
            activities.append(
                {
                    "type": "assessment",
                    "title": f"Completed Career Assessment ({round(latest_assessment.overall_score)}% overall)",
                    "timestamp": latest_assessment.completed_at.isoformat(),
                }
            )
        if top_recs:
            activities.append(
                {
                    "type": "recommendation",
                    "title": f"Top AI match: {top_recs[0].career.name} ({round(top_recs[0].match_score)}%)",
                    "timestamp": top_recs[0].created_at.isoformat(),
                }
            )
        for p in sorted(
            progress_rows,
            key=lambda x: (x.updated_at or x.completed_at).isoformat() if (x.updated_at or x.completed_at) else "",
            reverse=True,
        )[:4]:
            if p.resource:
                verb = "Completed" if p.status == "completed" else "Started" if p.status == "in_progress" else "Updated"
                activities.append(
                    {
                        "type": "learning",
                        "title": f"{verb} '{p.resource.title}'",
                        "timestamp": p.updated_at.isoformat() if p.updated_at else None,
                    }
                )
        if profile.updated_at:
            activities.append(
                {
                    "type": "profile",
                    "title": f"Profile completion at {profile.calculate_completion()}%",
                    "timestamp": profile.updated_at.isoformat(),
                }
            )
        activities.sort(key=lambda x: x["timestamp"] or "", reverse=True)

        return (
            jsonify(
                {
                    "profile": profile.to_dict(),
                    "profile_completion": profile.calculate_completion(),
                    "assessment_count": assessment_count,
                    "latest_assessment": latest_assessment.to_dict() if latest_assessment else None,
                    "top_recommendations": [r.to_dict() for r in top_recs],
                    "skill_summary": level_counts,
                    "skill_readiness": top_skill_gap,
                    "roadmap_summary": roadmap_summary,
                    "total_completed_resources": sum(1 for p in progress_rows if p.status == "completed"),
                    "recent_activities": activities[:6],
                }
            ),
            200,
        )
    finally:
        db.close()
