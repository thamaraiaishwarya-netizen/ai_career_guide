LEVEL_SCORE = {
    "missing": 0,
    "beginner": 1,
    "intermediate": 2,
    "advanced": 3,
}


def analyze_skill_gap(student_profile, career):
    """Compare student's existing skills against a career's required skills."""
    student_skill_map = {}
    for ss in student_profile.skills:
        if ss.skill:
            student_skill_map[ss.skill.id] = {
                "skill_id": ss.skill.id,
                "name": ss.skill.name,
                "category": ss.skill.category,
                "level": ss.proficiency_level.strip().lower(),
            }

    requirements = sorted(
        career.requirements,
        key=lambda r: (not r.is_core, -float(r.importance_weight or 1.0)),
    )

    skills_comparison = []
    missing_skills = []
    matched_skills = []
    improve_skills = []
    total_weight = 0.0
    achieved_weight = 0.0

    for req in requirements:
        if not req.skill:
            continue
        weight = float(req.importance_weight or 1.0)
        total_weight += weight
        req_level = (req.required_level or "intermediate").strip().lower()
        req_num = LEVEL_SCORE.get(req_level, 2)

        stud = student_skill_map.get(req.skill_id)
        stud_level = stud["level"] if stud else "missing"
        stud_num = LEVEL_SCORE.get(stud_level, 0)

        ratio = min(1.0, stud_num / req_num) if req_num > 0 else 1.0
        achieved_weight += weight * ratio

        if stud_num == 0:
            status = "missing"
            gap_points = req_num
        elif stud_num < req_num:
            status = "needs_improvement"
            gap_points = req_num - stud_num
        else:
            status = "matched"
            gap_points = 0

        item = {
            "skill_id": req.skill_id,
            "name": req.skill.name,
            "category": req.skill.category,
            "required_level": req_level,
            "required_score": req_num,
            "student_level": stud_level,
            "student_score": stud_num,
            "status": status,
            "is_core": bool(req.is_core),
            "importance_weight": weight,
            "gap_points": gap_points,
            "completion_percent": int(round(ratio * 100)),
            "priority": "High" if (req.is_core and status == "missing") else ("Medium" if status != "matched" else "Maintained"),
        }
        skills_comparison.append(item)
        if status == "missing":
            missing_skills.append(item)
        elif status == "needs_improvement":
            improve_skills.append(item)
        else:
            matched_skills.append(item)

    completion_pct = int(round((achieved_weight / total_weight) * 100)) if total_weight > 0 else 0

    recommended_to_improve = sorted(
        missing_skills + improve_skills,
        key=lambda x: (0 if x["priority"] == "High" else 1, -x["importance_weight"], -x["gap_points"]),
    )

    return {
        "career_id": career.id,
        "career_name": career.name,
        "domain": career.domain,
        "completion_percentage": completion_pct,
        "total_required": len(skills_comparison),
        "matched_count": len(matched_skills),
        "improve_count": len(improve_skills),
        "missing_count": len(missing_skills),
        "skills_comparison": skills_comparison,
        "matched_skills": matched_skills,
        "improve_skills": improve_skills,
        "missing_skills": missing_skills,
        "recommended_to_improve": recommended_to_improve,
        "student_skill_summary": {
            "beginner": sum(1 for s in student_skill_map.values() if s["level"] == "beginner"),
            "intermediate": sum(1 for s in student_skill_map.values() if s["level"] == "intermediate"),
            "advanced": sum(1 for s in student_skill_map.values() if s["level"] == "advanced"),
            "total": len(student_skill_map),
        },
    }
