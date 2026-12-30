# Project Documentation — AI-Based Career Guidance System

## 1. Abstract
Choosing a career path in technology is challenging for students due to rapidly evolving job roles, overlapping skill requirements, and limited individualized mentoring. **CareerAI (AI-Based Career Guidance System)** is a full-stack AI/ML web application that analyzes a student's education qualification, academic marks, technical skill proficiency, soft skills, aptitude assessment results, and domain preferences to generate **explainable Top-5 career recommendations**. Beyond prediction, the platform bridges recommendations to action via **Skill Gap Analysis** and **staged Learning Roadmaps** with curated free resources and progress tracking.

---

## 2. System Objectives
1. Collect structured student profiles including academic percentage, technical skills (Beginner/Intermediate/Advanced), soft skills, and interests.
2. Evaluate aptitude across programming knowledge, logical reasoning, problem-solving, technical interest, communication, domain preference, and work style.
3. Combine supervised ML classifiers (**Random Forest** & **Decision Tree**) with **Content-Based Cosine Similarity** to produce transparent, reproducible career match scores.
4. Provide natural-language explanations detailing *why* each career is recommended.
5. Identify missing skills and compute role-readiness percentages.
6. Generate career-specific Beginner → Intermediate → Advanced learning roadmaps with progress persistence.
7. Provide an Admin Console for analytics, student/career/skill/resource CRUD, dataset inspection, and live ML retraining.

---

## 3. System Architecture
```text
┌───────────────────────────┐        REST JSON + JWT        ┌──────────────────────────┐
│   React.js Frontend       │ ◄───────────────────────────► │   Python Flask API       │
│  (Vite + Tailwind CSS +   │        Axios Client           │  (Blueprints + CORS +    │
│   Recharts + Lucide)      │                               │   Validators + JWT)      │
└───────────────────────────┘                               └────────────┬─────────────┘
                                                                         │
                                           ┌─────────────────────────────┼─────────────────────────────┐
                                           ▼                                                           ▼
                              ┌─────────────────────────┐                              ┌──────────────────────────┐
                              │  SQLAlchemy ORM         │                              │   ML Recommendation Engine │
                              │  MySQL 8.0 Database     │                              │  - Random Forest (Joblib)│
                              │  (11 Core Tables +      │                              │  - Decision Tree (Joblib)│
                              │   Contact Messages)     │                              │  - Cosine Similarity     │
                              └─────────────────────────┘                              └──────────────────────────┘
```

---

## 4. Machine Learning Methodology
### 4.1 Dataset
- Location: `backend/dataset/career_dataset.csv`
- Generator: `backend/dataset/generate_dataset.py`
- Size: **1,750 labeled profiles** (125 balanced rows × 14 career categories across 9 domains)
- Features (**34 numerical features**): `academic_percentage`, `education_level`, 5 assessment category scores, 9 domain preference flags, 13 proficiency-weighted skill group scores, and 5 work-preference flags.

### 4.2 Algorithms & Hybrid Scoring
1. **Random Forest Classifier** (`n_estimators=220, max_depth=18`): Primary ensemble estimator achieving **94.0% test accuracy**, **100.0% Top-3 accuracy**, and **93.89% 5-fold cross-validation accuracy**.
2. **Decision Tree Classifier** (`max_depth=14`): Interpretable baseline achieving **81.14% test accuracy**, used as an independent agreement signal.
3. **Content-Based Filtering & Cosine Similarity**: Constructs fine-grained vectors over all 52 database skills (proficiency weighted: Beginner = 0.55, Intermediate = 0.80, Advanced = 1.00), career interest keywords, and preferred domains, computing true `sklearn.metrics.pairwise.cosine_similarity`.
4. **Academic Fit Score**: Compares student academic percentage and education path against each career's benchmark requirement.

**Composite Match Formula:**
```text
Final Match Score = 0.40 × RF_Calibrated_Score
                  + 0.35 × Cosine_Similarity_Score
                  + 0.15 × Academic_Fit_Score
                  + 0.10 × Decision_Tree_Agreement
                  (+ domain preference alignment bonus when selected)
```

---

## 5. Database Schema (11 Core Tables)
1. `users` — authentication credentials, PBKDF2 password hashes, roles (`student`, `admin`).
2. `student_profiles` — personal details, education, college, marks, soft skills, career interests, profile completion %.
3. `skills` — master catalog of 52 technical skills across 12 categories.
4. `student_skills` — junction table storing each student's proficiency level per skill.
5. `career_categories` — 14 career tracks across 9 domains with salaries, growth rates, languages, frameworks.
6. `career_requirements` — required skills, proficiency targets, importance weights, and core flags per career.
7. `assessments` — completed aptitude & interest assessment scores, preferred domains, work preference.
8. `assessment_answers` — granular per-question answers linked to each assessment.
9. `career_recommendations` — Top-5 ML recommendation snapshots with RF, DT, cosine, academic scores & explanations.
10. `learning_resources` — 84 curated free learning resources staged across Beginner, Intermediate, and Advanced.
11. `learning_progress` — per-student completion status (`not_started`, `in_progress`, `completed`) and notes.
*(Plus `contact_messages` to store Contact page submissions.)*

---

## 6. REST API Reference
| Module | Method | Endpoint | Access |
| :--- | :--- | :--- | :--- |
| Auth | POST | `/api/auth/register` | Public |
| Auth | POST | `/api/auth/login` | Public |
| Auth | GET | `/api/auth/profile` | JWT |
| Auth | POST | `/api/auth/logout` | JWT |
| Student | GET/PUT | `/api/student/profile` | Student |
| Student | GET | `/api/student/assessment-questions` | Student |
| Student | POST | `/api/student/assessment` | Student |
| Student | GET | `/api/student/assessments` | Student |
| Student | GET | `/api/student/dashboard` | Student |
| Career | GET | `/api/careers` | Public |
| Career | POST | `/api/career/recommend` | Student |
| Career | GET | `/api/career/recommendations` | Student |
| Career | GET | `/api/career/details` | Public |
| Skills | GET | `/api/skills` | Public |
| Skills | POST | `/api/skills/analyze` | Student |
| Roadmap | GET | `/api/roadmap` | Student |
| Roadmap | PUT | `/api/roadmap/progress` | Student |
| Admin | GET | `/api/admin/dashboard` | Admin |
| Admin | GET/PUT/DELETE | `/api/admin/students` | Admin |
| Admin | GET/POST/PUT/DELETE | `/api/admin/careers` | Admin |
| Admin | POST/PUT/DELETE | `/api/admin/skills` | Admin |
| Admin | GET/POST/DELETE | `/api/admin/resources` | Admin |
| Admin | GET | `/api/admin/dataset` | Admin |
| Admin | POST | `/api/admin/dataset/retrain` | Admin |
| Contact | POST | `/api/contact` | Public |
| Health | GET | `/api/health` | Public |

---

## 7. Security Implementation
- **Password Hashing**: PBKDF2-SHA256 with random 16-byte salt via `werkzeug.security`.
- **Stateless Auth**: Signed HS256 JWT tokens with expiration checks.
- **Role-Based Access Control**: `@student_required` and `@admin_required` decorators enforce authorization on every protected endpoint (verified returning HTTP 403 when a student accesses admin routes).
- **Input Validation**: Email regex, password length, phone validation, numeric clamping, and SQLAlchemy parameterized queries prevent injection and malformed data.
- **Environment Secrets**: Database credentials and JWT secrets loaded via `python-dotenv` from `.env`.

---

## 8. Future Enhancements
- Resume PDF parsing to auto-populate student technical skills.
- Job-board API integration showing live openings matching top career recommendations.
- SHAP explainability charts visualizing per-feature contributions for individual predictions.
- Automated email reports summarizing career recommendations and weekly roadmap progress.
