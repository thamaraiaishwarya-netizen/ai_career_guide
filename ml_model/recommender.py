import json
import logging
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from config import Config
from services.feature_config import (
    FEATURE_COLUMNS,
    DOMAIN_TO_FEATURE,
    SKILL_GROUPS,
    encode_education_level,
)

logger = logging.getLogger(__name__)

PROFICIENCY_WEIGHT = {
    "beginner": 0.55,
    "intermediate": 0.80,
    "advanced": 1.00,
}

WORK_PREF_MAP = {
    "coding & building systems": "coding",
    "coding": "coding",
    "analyzing data & insights": "analytical",
    "analytical": "analytical",
    "creative & visual design": "creative",
    "creative": "creative",
    "security & problem defense": "security",
    "security": "security",
    "business strategy & collaboration": "management",
    "management": "management",
}


class ModelNotLoadedError(RuntimeError):
    """Raised when the trained ML model artifact is unavailable."""


class CareerRecommender:
    def __init__(self, model_dir: str = None):
        self.model_dir = model_dir or Config.ML_MODEL_DIR
        self.model_path = os.path.join(self.model_dir, "career_model.joblib")
        self.rf_model = None
        self.dt_model = None
        self.scaler = None
        self.content_profiles = None
        self.metrics = {}
        self.loaded = False
        self.load_error = ""
        self.load_models()

    def load_models(self):
        self.loaded = False
        self.load_error = ""
        try:
            if os.path.exists(self.model_path):
                bundle = joblib.load(self.model_path)
                if isinstance(bundle, dict) and "rf_model" in bundle and "dt_model" in bundle:
                    self.rf_model = bundle["rf_model"]
                    self.dt_model = bundle["dt_model"]
                    self.scaler = bundle.get("scaler")
                    self.metrics = bundle.get("metrics", {})
                    self.content_profiles = {
                        "centroids": bundle.get("centroids", {}),
                        "features": bundle.get("features", FEATURE_COLUMNS),
                        "classes": bundle.get("classes", []),
                    }
                    self.loaded = True
                    return

            # Fallback to split Joblib artifacts if present
            rf_path = os.path.join(self.model_dir, "random_forest_model.joblib")
            dt_path = os.path.join(self.model_dir, "decision_tree_model.joblib")
            scaler_path = os.path.join(self.model_dir, "feature_scaler.joblib")
            profiles_path = os.path.join(self.model_dir, "content_profiles.joblib")
            metrics_path = os.path.join(self.model_dir, "model_metrics.json")

            if os.path.exists(rf_path) and os.path.exists(dt_path):
                self.rf_model = joblib.load(rf_path)
                self.dt_model = joblib.load(dt_path)
                if os.path.exists(scaler_path):
                    self.scaler = joblib.load(scaler_path)
                if os.path.exists(profiles_path):
                    self.content_profiles = joblib.load(profiles_path)
                if os.path.exists(metrics_path):
                    with open(metrics_path, "r", encoding="utf-8") as f:
                        self.metrics = json.load(f)
                self.loaded = True
                return

            self.load_error = (
                "ML model file not found at ml_model/career_model.joblib. "
                "Run `python ml_model/train_model.py` to generate it."
            )
            logger.warning(self.load_error)
        except Exception as exc:
            self.load_error = f"Failed to load ML model artifacts: {exc}"
            logger.exception(self.load_error)

    def ensure_loaded(self):
        if not self.loaded or self.rf_model is None or self.dt_model is None:
            raise ModelNotLoadedError(
                self.load_error or "ML recommendation model is not loaded."
            )

    def _student_skill_map(self, student_profile) -> dict:
        skill_map = {}
        for ss in getattr(student_profile, "skills", []):
            if ss.skill and ss.skill.name:
                skill_map[ss.skill.name.strip().lower()] = ss.proficiency_level.strip().lower()
        return skill_map

    def _parse_list(self, value) -> list:
        if not value:
            return []
        if isinstance(value, list):
            return [str(x).strip() for x in value if str(x).strip()]
        try:
            parsed = json.loads(value)
            if isinstance(parsed, list):
                return [str(x).strip() for x in parsed if str(x).strip()]
        except (ValueError, TypeError):
            pass
        return [x.strip() for x in str(value).split(",") if x.strip()]

    def build_feature_vector(self, student_profile, assessment=None) -> dict:
        skill_map = self._student_skill_map(student_profile)
        interests = [i.lower() for i in self._parse_list(student_profile.career_interests)]
        soft_skills = [s.lower() for s in self._parse_list(student_profile.soft_skills)]

        preferred_domains = []
        work_pref_raw = ""
        if assessment:
            preferred_domains = self._parse_list(assessment.preferred_domains)
            work_pref_raw = (assessment.work_preference or "").strip().lower()

        domain_flags = {col: 0 for col in DOMAIN_TO_FEATURE.values()}
        for dom in preferred_domains:
            for key, col in DOMAIN_TO_FEATURE.items():
                if key.lower() == dom.lower() or dom.lower() in key.lower():
                    domain_flags[col] = 1

        if sum(domain_flags.values()) == 0:
            interest_text = " ".join(interests)
            keyword_map = {
                "domain_software_dev": ["software", "programming", "coding", "backend", "testing", "developer"],
                "domain_data_science": ["data", "analytics", "statistics", "scientist", "analyst"],
                "domain_ai": ["artificial intelligence", "ai", "deep learning", "nlp", "llm"],
                "domain_ml": ["machine learning", "ml", "predictive", "modeling"],
                "domain_web_dev": ["web", "frontend", "react", "html", "full stack"],
                "domain_cybersecurity": ["security", "cyber", "hacking", "network"],
                "domain_cloud": ["cloud", "aws", "devops", "docker", "kubernetes"],
                "domain_uiux": ["ui", "ux", "design", "figma", "visual"],
                "domain_business_analytics": ["business", "strategy", "product", "bi", "management"],
            }
            for col, kws in keyword_map.items():
                if any(kw in interest_text for kw in kws):
                    domain_flags[col] = 1

        skill_scores = {}
        for group_col, skill_names in SKILL_GROUPS.items():
            matched = []
            for sk in skill_names:
                lvl = skill_map.get(sk.lower())
                if lvl:
                    matched.append(PROFICIENCY_WEIGHT.get(lvl, 0.55) * 100.0)
            if not matched:
                score = 0.0
            else:
                avg_prof = sum(matched) / len(matched)
                coverage = min(1.0, len(matched) / max(2.0, min(4.0, len(skill_names))))
                score = round(min(100.0, avg_prof * 0.6 + coverage * 100.0 * 0.4), 1)
            skill_scores[group_col] = score

        academic_pct = float(student_profile.academic_percentage or 70.0)
        if assessment:
            ti_score = float(assessment.technical_interest_score or 65.0)
            prog_score = float(assessment.programming_score or 60.0)
            log_score = float(assessment.logical_reasoning_score or 65.0)
            ps_score = float(assessment.problem_solving_score or 65.0)
            comm_score = float(assessment.communication_score or 65.0)
        else:
            has_code = max(skill_scores["skill_python"], skill_scores["skill_backend"], skill_scores["skill_web"])
            ti_score = max(55.0, min(92.0, 50.0 + len(skill_map) * 6.0))
            prog_score = max(40.0, min(90.0, has_code * 0.85 + 15.0))
            log_score = max(55.0, min(90.0, academic_pct * 0.9))
            ps_score = max(55.0, min(90.0, (academic_pct + prog_score) / 2.0))
            comm_score = 78.0 if any("comm" in s or "lead" in s or "present" in s for s in soft_skills) else 65.0

        mapped_wp = WORK_PREF_MAP.get(work_pref_raw, "")
        if not mapped_wp:
            interest_blob = " ".join(interests)
            if any(k in interest_blob for k in ["design", "creative", "ui", "ux"]):
                mapped_wp = "creative"
            elif any(k in interest_blob for k in ["security", "cyber", "hack"]):
                mapped_wp = "security"
            elif any(k in interest_blob for k in ["data", "analytic", "research", "math"]):
                mapped_wp = "analytical"
            elif any(k in interest_blob for k in ["business", "manage", "strategy", "lead"]):
                mapped_wp = "management"
            else:
                mapped_wp = "coding"

        features = {
            "academic_percentage": academic_pct,
            "education_level": float(encode_education_level(student_profile.education_qualification)),
            "technical_interest_score": ti_score,
            "programming_score": prog_score,
            "logical_reasoning_score": log_score,
            "problem_solving_score": ps_score,
            "communication_score": comm_score,
        }
        features.update(domain_flags)
        features.update(skill_scores)
        for wp in ["coding", "analytical", "creative", "security", "management"]:
            features[f"work_pref_{wp}"] = 1.0 if wp == mapped_wp else 0.0

        return features

    def _compute_cosine_similarity(self, student_profile, assessment, career, all_skills) -> tuple:
        skill_map = self._student_skill_map(student_profile)
        interests = set(i.lower() for i in self._parse_list(student_profile.career_interests))
        preferred_domains = set(
            d.lower() for d in (self._parse_list(assessment.preferred_domains) if assessment else [])
        )

        vocab_tokens = [sk.name.strip().lower() for sk in all_skills]
        career_kws = [k.lower() for k in self._parse_list(career.interest_keywords)]

        student_vec = []
        career_vec = []
        req_map = {}
        for req in career.requirements:
            if req.skill and req.skill.name:
                req_map[req.skill.name.strip().lower()] = (
                    float(req.importance_weight or 1.0),
                    req.required_level.strip().lower(),
                    req.is_core,
                )

        matched_skills = []
        missing_skills = []

        for sk_name in vocab_tokens:
            s_lvl = skill_map.get(sk_name)
            s_val = PROFICIENCY_WEIGHT.get(s_lvl, 0.0) if s_lvl else 0.0
            req_info = req_map.get(sk_name)
            if req_info:
                weight, _req_lvl, is_core = req_info
                c_val = weight * (1.25 if is_core else 0.85)
                if s_val > 0:
                    matched_skills.append(sk_name)
                else:
                    missing_skills.append(sk_name)
            else:
                c_val = 0.0
            student_vec.append(s_val)
            career_vec.append(c_val)

        c_domain_lower = career.domain.strip().lower()
        student_vec.append(1.6 if c_domain_lower in preferred_domains else 0.0)
        career_vec.append(1.6)

        interest_blob = " ".join(interests)
        matched_interests = []
        for kw in career_kws:
            hit = any(kw in inter or inter in kw for inter in interests) or (kw in interest_blob)
            if hit:
                matched_interests.append(kw.title())
            student_vec.append(0.85 if hit else 0.0)
            career_vec.append(0.85)

        sv = np.array([student_vec], dtype=float)
        cv = np.array([career_vec], dtype=float)

        if np.linalg.norm(sv) == 0 or np.linalg.norm(cv) == 0:
            cos_pct = 15.0
        else:
            sim = float(cosine_similarity(sv, cv)[0][0])
            cos_pct = max(0.0, min(100.0, sim * 100.0))

        return round(cos_pct, 1), matched_skills, missing_skills, matched_interests

    def _compute_academic_fit(self, student_profile, career) -> float:
        pct = float(student_profile.academic_percentage or 68.0)
        min_req = float(career.min_academic_percentage or 60.0)
        if pct >= min_req + 15:
            score = 96.0
        elif pct >= min_req + 5:
            score = 88.0
        elif pct >= min_req:
            score = 78.0
        elif pct >= min_req - 10:
            score = 62.0
        else:
            score = 48.0

        edu = (student_profile.education_qualification or "").strip().lower()
        edu_paths = [p.lower() for p in self._parse_list(career.education_paths)]
        if edu and any(edu in p or p in edu for p in edu_paths):
            score = min(100.0, score + 4.0)
        return round(score, 1)

    def _build_explanations(
        self,
        career,
        matched_skills_pretty,
        missing_skills_pretty,
        matched_interests,
        domain_aligned,
        rf_prob,
        dt_agree,
        academic_fit,
        student_pct,
        assessment,
    ) -> list:
        reasons = []
        if matched_skills_pretty:
            shown = ", ".join(matched_skills_pretty[:4])
            reasons.append(
                f"Your existing skills ({shown}) directly match core requirements for {career.name}."
            )
        if domain_aligned:
            reasons.append(
                f"Aligns with your selected domain preference in {career.domain}."
            )
        if matched_interests:
            reasons.append(
                f"Connects with your career interests: {', '.join(matched_interests[:3])}."
            )
        if assessment:
            top_scores = [
                ("programming knowledge", assessment.programming_score),
                ("logical reasoning", assessment.logical_reasoning_score),
                ("problem-solving", assessment.problem_solving_score),
                ("communication skills", assessment.communication_score),
                ("technical interest", assessment.technical_interest_score),
            ]
            top_scores.sort(key=lambda x: x[1], reverse=True)
            best_label, best_val = top_scores[0]
            reasons.append(
                f"Your strong {best_label} score ({round(best_val)}%) supports success in this role."
            )
        if academic_fit >= 78:
            reasons.append(
                f"Your academic percentage ({round(student_pct, 1)}%) exceeds the typical benchmark ({round(career.min_academic_percentage or 60)}%+)."
            )
        if dt_agree:
            reasons.append(
                "Both the Random Forest ensemble and Decision Tree classifier independently endorse this career path."
            )
        if missing_skills_pretty:
            reasons.append(
                f"Upskilling priority: strengthen {', '.join(missing_skills_pretty[:3])} to reach job-ready proficiency."
            )
        if not reasons:
            reasons.append(
                f"Identified as a promising career option based on your overall assessment profile ({round(rf_prob, 1)}% ML confidence)."
            )
        return reasons[:5]

    def recommend(self, student_profile, assessment, careers, all_skills, top_n: int = 5) -> list:
        self.ensure_loaded()
        feature_dict = self.build_feature_vector(student_profile, assessment)
        X_input = pd.DataFrame([feature_dict], columns=FEATURE_COLUMNS)

        rf_probs_arr = self.rf_model.predict_proba(X_input)[0]
        rf_classes = list(self.rf_model.classes_)
        rf_prob_map = {cls: float(prob) * 100.0 for cls, prob in zip(rf_classes, rf_probs_arr)}

        dt_pred = str(self.dt_model.predict(X_input)[0])
        preferred_domains_lower = set(
            d.lower() for d in (self._parse_list(assessment.preferred_domains) if assessment else [])
        )
        skill_pretty_map = {sk.name.strip().lower(): sk.name for sk in all_skills}
        career_by_name = {c.name: c for c in careers}
        dt_domain = career_by_name[dt_pred].domain.lower() if dt_pred in career_by_name else ""
        max_rf_prob = max(rf_prob_map.values()) if rf_prob_map else 1.0
        results = []

        for career in careers:
            raw_rf_prob = rf_prob_map.get(career.name, 0.0)
            rel_rf = (raw_rf_prob / max_rf_prob) * 100.0 if max_rf_prob > 0 else 0.0
            sqrt_rf = float(np.sqrt(max(0.0, raw_rf_prob) / 100.0)) * 100.0
            rf_score = min(100.0, sqrt_rf * 0.55 + rel_rf * 0.45)

            dt_exact = dt_pred == career.name
            if dt_exact:
                dt_score = 96.0
            elif dt_domain and career.domain.lower() == dt_domain:
                dt_score = 68.0
            else:
                dt_score = 32.0

            cos_score, matched_sk, missing_sk, matched_interests = self._compute_cosine_similarity(
                student_profile, assessment, career, all_skills
            )
            academic_fit = self._compute_academic_fit(student_profile, career)
            domain_aligned = career.domain.lower() in preferred_domains_lower

            raw_match = (
                0.40 * rf_score
                + 0.35 * cos_score
                + 0.15 * academic_fit
                + 0.10 * dt_score
            )
            if domain_aligned:
                raw_match = min(98.5, raw_match + 4.5)

            final_match = round(max(22.0, min(97.0, raw_match)), 1)
            matched_pretty = [skill_pretty_map.get(s, s.title()) for s in matched_sk]
            missing_pretty = [skill_pretty_map.get(s, s.title()) for s in missing_sk]

            explanation = self._build_explanations(
                career=career,
                matched_skills_pretty=matched_pretty,
                missing_skills_pretty=missing_pretty,
                matched_interests=matched_interests,
                domain_aligned=domain_aligned,
                rf_prob=raw_rf_prob,
                dt_agree=dt_exact,
                academic_fit=academic_fit,
                student_pct=float(student_profile.academic_percentage or 70.0),
                assessment=assessment,
            )

            results.append(
                {
                    "career": career,
                    "career_id": career.id,
                    "career_name": career.name,
                    "domain": career.domain,
                    "match_score": final_match,
                    "ml_probability": round(raw_rf_prob, 1),
                    "dt_prediction_match": round(dt_score, 1),
                    "cosine_similarity_score": round(cos_score, 1),
                    "academic_fit_score": round(academic_fit, 1),
                    "matched_skills": matched_pretty,
                    "missing_skills": missing_pretty,
                    "explanation": explanation,
                }
            )

        results.sort(key=lambda r: r["match_score"], reverse=True)
        top_results = results[:top_n]
        for idx, item in enumerate(top_results, start=1):
            item["rank"] = idx
        return top_results


_recommender_instance = None


def get_recommender() -> CareerRecommender:
    global _recommender_instance
    if _recommender_instance is None:
        _recommender_instance = CareerRecommender()
    return _recommender_instance


def reload_recommender() -> CareerRecommender:
    global _recommender_instance
    _recommender_instance = CareerRecommender()
    return _recommender_instance
