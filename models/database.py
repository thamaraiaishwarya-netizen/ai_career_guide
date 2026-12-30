from datetime import datetime, timezone
import json
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Text,
    Float,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker, scoped_session
from config import Config


def utcnow():
    return datetime.now(timezone.utc)


def _create_engine():
    uri = Config.SQLALCHEMY_DATABASE_URI
    if not uri:
        return None
    kwargs = {"future": True, "pool_pre_ping": True}
    connect_args = dict(getattr(Config, "SQLALCHEMY_CONNECT_ARGS", {}) or {})
    if uri.startswith("sqlite"):
        connect_args.setdefault("check_same_thread", False)
    else:
        kwargs["pool_recycle"] = 1800
    if connect_args:
        kwargs["connect_args"] = connect_args
    return create_engine(uri, **kwargs)


engine = _create_engine()
SessionLocal = scoped_session(
    sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)
) if engine is not None else scoped_session(sessionmaker())
Base = declarative_base()


def get_db():
    if engine is None:
        raise RuntimeError(
            "Database is not configured. Set DATABASE_URL in environment variables."
        )
    return SessionLocal()


def _parse_json_list(value):
    if not value:
        return []
    if isinstance(value, list):
        return value
    try:
        parsed = json.loads(value)
        return parsed if isinstance(parsed, list) else []
    except (ValueError, TypeError):
        return [item.strip() for item in str(value).split(",") if item.strip()]


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="student", index=True)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, default=utcnow, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    profile = relationship(
        "StudentProfile", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "role": self.role,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    phone = Column(String(30), default="")
    date_of_birth = Column(Date, nullable=True)
    education_qualification = Column(String(80), default="")
    college_name = Column(String(180), default="")
    department = Column(String(120), default="")
    graduation_year = Column(Integer, nullable=True)
    academic_percentage = Column(Float, nullable=True)
    soft_skills = Column(Text, default="[]")
    career_interests = Column(Text, default="[]")
    bio = Column(Text, default="")
    profile_completion = Column(Integer, default=15)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="profile")
    skills = relationship(
        "StudentSkill", back_populates="student", cascade="all, delete-orphan"
    )
    assessments = relationship(
        "Assessment", back_populates="student", cascade="all, delete-orphan"
    )
    recommendations = relationship(
        "CareerRecommendation", back_populates="student", cascade="all, delete-orphan"
    )
    learning_progress = relationship(
        "LearningProgress", back_populates="student", cascade="all, delete-orphan"
    )

    def calculate_completion(self):
        checks = [
            bool(self.user and self.user.full_name),
            bool(self.user and self.user.email),
            bool(self.phone),
            bool(self.date_of_birth),
            bool(self.education_qualification),
            bool(self.college_name),
            bool(self.department),
            bool(self.graduation_year),
            self.academic_percentage is not None,
            len(self.skills) > 0,
            len(_parse_json_list(self.soft_skills)) > 0,
            len(_parse_json_list(self.career_interests)) > 0,
        ]
        return int(round((sum(checks) / len(checks)) * 100))

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "full_name": self.user.full_name if self.user else "",
            "email": self.user.email if self.user else "",
            "phone": self.phone or "",
            "date_of_birth": self.date_of_birth.isoformat() if self.date_of_birth else "",
            "education_qualification": self.education_qualification or "",
            "college_name": self.college_name or "",
            "department": self.department or "",
            "graduation_year": self.graduation_year,
            "academic_percentage": self.academic_percentage,
            "soft_skills": _parse_json_list(self.soft_skills),
            "career_interests": _parse_json_list(self.career_interests),
            "bio": self.bio or "",
            "technical_skills": [s.to_dict() for s in self.skills],
            "profile_completion": self.calculate_completion(),
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    category = Column(String(60), nullable=False, index=True)
    description = Column(Text, default="")
    created_at = Column(DateTime, default=utcnow, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "description": self.description or "",
        }


class StudentSkill(Base):
    __tablename__ = "student_skills"
    __table_args__ = (UniqueConstraint("student_id", "skill_id", name="uq_student_skill"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False)
    proficiency_level = Column(String(20), nullable=False, default="beginner")
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    student = relationship("StudentProfile", back_populates="skills")
    skill = relationship("Skill")

    def to_dict(self):
        return {
            "id": self.id,
            "skill_id": self.skill_id,
            "name": self.skill.name if self.skill else "",
            "category": self.skill.category if self.skill else "",
            "proficiency_level": self.proficiency_level,
        }


class CareerCategory(Base):
    __tablename__ = "career_categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(120), unique=True, nullable=False, index=True)
    domain = Column(String(80), nullable=False, index=True)
    description = Column(Text, nullable=False)
    avg_salary_lpa = Column(String(40), default="6 - 14 LPA")
    avg_salary_usd = Column(String(40), default="$75k - $125k")
    growth_rate = Column(String(30), default="18% YoY")
    demand_level = Column(String(20), default="High")
    min_academic_percentage = Column(Float, default=60.0)
    education_paths = Column(Text, default="[]")
    interest_keywords = Column(Text, default="[]")
    key_responsibilities = Column(Text, default="[]")
    recommended_languages = Column(Text, default="[]")
    recommended_frameworks = Column(Text, default="[]")
    work_style = Column(String(40), default="Coding")
    created_at = Column(DateTime, default=utcnow, nullable=False)

    requirements = relationship(
        "CareerRequirement", back_populates="career", cascade="all, delete-orphan"
    )
    resources = relationship(
        "LearningResource", back_populates="career", cascade="all, delete-orphan"
    )

    def to_dict(self, include_requirements=True):
        data = {
            "id": self.id,
            "name": self.name,
            "domain": self.domain,
            "description": self.description,
            "avg_salary_lpa": self.avg_salary_lpa,
            "avg_salary_usd": self.avg_salary_usd,
            "growth_rate": self.growth_rate,
            "demand_level": self.demand_level,
            "min_academic_percentage": self.min_academic_percentage,
            "education_paths": _parse_json_list(self.education_paths),
            "interest_keywords": _parse_json_list(self.interest_keywords),
            "key_responsibilities": _parse_json_list(self.key_responsibilities),
            "recommended_languages": _parse_json_list(self.recommended_languages),
            "recommended_frameworks": _parse_json_list(self.recommended_frameworks),
            "work_style": self.work_style,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_requirements:
            data["required_skills"] = [req.to_dict() for req in self.requirements]
        return data


class CareerRequirement(Base):
    __tablename__ = "career_requirements"
    __table_args__ = (UniqueConstraint("career_id", "skill_id", name="uq_career_skill"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    career_id = Column(Integer, ForeignKey("career_categories.id", ondelete="CASCADE"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False)
    required_level = Column(String(20), nullable=False, default="intermediate")
    importance_weight = Column(Float, nullable=False, default=1.0)
    is_core = Column(Boolean, nullable=False, default=True)

    career = relationship("CareerCategory", back_populates="requirements")
    skill = relationship("Skill")

    def to_dict(self):
        return {
            "id": self.id,
            "skill_id": self.skill_id,
            "name": self.skill.name if self.skill else "",
            "category": self.skill.category if self.skill else "",
            "required_level": self.required_level,
            "importance_weight": self.importance_weight,
            "is_core": self.is_core,
        }


class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False)
    technical_interest_score = Column(Float, default=0.0)
    programming_score = Column(Float, default=0.0)
    logical_reasoning_score = Column(Float, default=0.0)
    problem_solving_score = Column(Float, default=0.0)
    communication_score = Column(Float, default=0.0)
    preferred_domains = Column(Text, default="[]")
    work_preference = Column(String(60), default="Hybrid")
    overall_score = Column(Float, default=0.0)
    completed_at = Column(DateTime, default=utcnow, nullable=False)

    student = relationship("StudentProfile", back_populates="assessments")
    answers = relationship(
        "AssessmentAnswer", back_populates="assessment", cascade="all, delete-orphan"
    )
    recommendations = relationship(
        "CareerRecommendation", back_populates="assessment", cascade="all, delete-orphan"
    )

    def to_dict(self, include_answers=False):
        data = {
            "id": self.id,
            "student_id": self.student_id,
            "technical_interest_score": round(self.technical_interest_score, 1),
            "programming_score": round(self.programming_score, 1),
            "logical_reasoning_score": round(self.logical_reasoning_score, 1),
            "problem_solving_score": round(self.problem_solving_score, 1),
            "communication_score": round(self.communication_score, 1),
            "preferred_domains": _parse_json_list(self.preferred_domains),
            "work_preference": self.work_preference,
            "overall_score": round(self.overall_score, 1),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }
        if include_answers:
            data["answers"] = [a.to_dict() for a in self.answers]
        return data


class AssessmentAnswer(Base):
    __tablename__ = "assessment_answers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False)
    question_id = Column(String(40), nullable=False)
    category = Column(String(50), nullable=False)
    question_text = Column(Text, nullable=False)
    selected_option = Column(String(255), nullable=False)
    score_value = Column(Float, default=0.0)

    assessment = relationship("Assessment", back_populates="answers")

    def to_dict(self):
        return {
            "id": self.id,
            "question_id": self.question_id,
            "category": self.category,
            "question_text": self.question_text,
            "selected_option": self.selected_option,
            "score_value": self.score_value,
        }


class CareerRecommendation(Base):
    __tablename__ = "career_recommendations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False)
    assessment_id = Column(Integer, ForeignKey("assessments.id", ondelete="SET NULL"), nullable=True)
    career_id = Column(Integer, ForeignKey("career_categories.id", ondelete="CASCADE"), nullable=False)
    match_score = Column(Float, nullable=False)
    ml_probability = Column(Float, default=0.0)
    dt_prediction_match = Column(Float, default=0.0)
    cosine_similarity_score = Column(Float, default=0.0)
    academic_fit_score = Column(Float, default=0.0)
    explanation = Column(Text, default="[]")
    rank = Column(Integer, default=1)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    student = relationship("StudentProfile", back_populates="recommendations")
    assessment = relationship("Assessment", back_populates="recommendations")
    career = relationship("CareerCategory")

    def to_dict(self):
        return {
            "id": self.id,
            "student_id": self.student_id,
            "assessment_id": self.assessment_id,
            "career_id": self.career_id,
            "career_name": self.career.name if self.career else "",
            "domain": self.career.domain if self.career else "",
            "career": self.career.to_dict(include_requirements=True) if self.career else None,
            "match_score": round(self.match_score, 1),
            "ml_probability": round(self.ml_probability, 1),
            "dt_prediction_match": round(self.dt_prediction_match, 1),
            "cosine_similarity_score": round(self.cosine_similarity_score, 1),
            "academic_fit_score": round(self.academic_fit_score, 1),
            "explanation": _parse_json_list(self.explanation),
            "rank": self.rank,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class LearningResource(Base):
    __tablename__ = "learning_resources"

    id = Column(Integer, primary_key=True, autoincrement=True)
    career_id = Column(Integer, ForeignKey("career_categories.id", ondelete="CASCADE"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(180), nullable=False)
    stage = Column(String(20), nullable=False, default="beginner")
    resource_type = Column(String(40), default="Course")
    provider = Column(String(80), default="Free Resource")
    url = Column(String(350), nullable=False)
    duration_hours = Column(Integer, default=4)
    description = Column(Text, default="")
    sort_order = Column(Integer, default=1)

    career = relationship("CareerCategory", back_populates="resources")
    skill = relationship("Skill")

    def to_dict(self, status="not_started", notes="", completed_at=None):
        return {
            "id": self.id,
            "career_id": self.career_id,
            "career_name": self.career.name if self.career else "",
            "skill_id": self.skill_id,
            "skill_name": self.skill.name if self.skill else "",
            "title": self.title,
            "stage": self.stage,
            "resource_type": self.resource_type,
            "provider": self.provider,
            "url": self.url,
            "duration_hours": self.duration_hours,
            "description": self.description or "",
            "sort_order": self.sort_order,
            "status": status,
            "notes": notes or "",
            "completed_at": completed_at.isoformat() if completed_at else None,
        }


class LearningProgress(Base):
    __tablename__ = "learning_progress"
    __table_args__ = (UniqueConstraint("student_id", "resource_id", name="uq_student_resource"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False)
    resource_id = Column(Integer, ForeignKey("learning_resources.id", ondelete="CASCADE"), nullable=False)
    status = Column(String(20), nullable=False, default="not_started")
    notes = Column(Text, default="")
    completed_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    student = relationship("StudentProfile", back_populates="learning_progress")
    resource = relationship("LearningResource")

    def to_dict(self):
        return {
            "id": self.id,
            "student_id": self.student_id,
            "resource_id": self.resource_id,
            "status": self.status,
            "notes": self.notes or "",
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class ContactMessage(Base):
    __tablename__ = "contact_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(120), nullable=False)
    email = Column(String(150), nullable=False)
    subject = Column(String(180), nullable=False)
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "subject": self.subject,
            "message": self.message,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


def init_db():
    Base.metadata.create_all(bind=engine)
