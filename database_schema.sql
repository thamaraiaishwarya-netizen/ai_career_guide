-- ============================================================
-- AI-Based Career Guidance System — MySQL 8.0 Database Schema
-- ============================================================

CREATE DATABASE IF NOT EXISTS ai_career_guidance
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE ai_career_guidance;

-- 1. Users (students and administrators)
CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(150) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role VARCHAR(20) NOT NULL DEFAULT 'student',
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_users_email (email),
  INDEX idx_users_role (role)
) ENGINE=InnoDB;

-- 2. Student Profiles
CREATE TABLE IF NOT EXISTS student_profiles (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL UNIQUE,
  phone VARCHAR(30) DEFAULT '',
  date_of_birth DATE NULL,
  education_qualification VARCHAR(80) DEFAULT '',
  college_name VARCHAR(180) DEFAULT '',
  department VARCHAR(120) DEFAULT '',
  graduation_year INT NULL,
  academic_percentage FLOAT NULL,
  soft_skills TEXT,
  career_interests TEXT,
  bio TEXT,
  profile_completion INT DEFAULT 15,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_profile_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 3. Technical Skills Catalog
CREATE TABLE IF NOT EXISTS skills (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL UNIQUE,
  category VARCHAR(60) NOT NULL,
  description TEXT,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_skills_name (name),
  INDEX idx_skills_category (category)
) ENGINE=InnoDB;

-- 4. Student Skills Mapping
CREATE TABLE IF NOT EXISTS student_skills (
  id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT NOT NULL,
  skill_id INT NOT NULL,
  proficiency_level VARCHAR(20) NOT NULL DEFAULT 'beginner',
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_student_skill (student_id, skill_id),
  CONSTRAINT fk_student_skills_student FOREIGN KEY (student_id) REFERENCES student_profiles(id) ON DELETE CASCADE,
  CONSTRAINT fk_student_skills_skill FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 5. Career Categories
CREATE TABLE IF NOT EXISTS career_categories (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL UNIQUE,
  domain VARCHAR(80) NOT NULL,
  description TEXT NOT NULL,
  avg_salary_lpa VARCHAR(40) DEFAULT '6 - 14 LPA',
  avg_salary_usd VARCHAR(40) DEFAULT '$75k - $125k',
  growth_rate VARCHAR(30) DEFAULT '18% YoY',
  demand_level VARCHAR(20) DEFAULT 'High',
  min_academic_percentage FLOAT DEFAULT 60.0,
  education_paths TEXT,
  interest_keywords TEXT,
  key_responsibilities TEXT,
  recommended_languages TEXT,
  recommended_frameworks TEXT,
  work_style VARCHAR(40) DEFAULT 'Coding & Building Systems',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_careers_domain (domain)
) ENGINE=InnoDB;

-- 6. Career Skill Requirements
CREATE TABLE IF NOT EXISTS career_requirements (
  id INT AUTO_INCREMENT PRIMARY KEY,
  career_id INT NOT NULL,
  skill_id INT NOT NULL,
  required_level VARCHAR(20) NOT NULL DEFAULT 'intermediate',
  importance_weight FLOAT NOT NULL DEFAULT 1.0,
  is_core TINYINT(1) NOT NULL DEFAULT 1,
  UNIQUE KEY uq_career_skill (career_id, skill_id),
  CONSTRAINT fk_req_career FOREIGN KEY (career_id) REFERENCES career_categories(id) ON DELETE CASCADE,
  CONSTRAINT fk_req_skill FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 7. Career Assessments
CREATE TABLE IF NOT EXISTS assessments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT NOT NULL,
  technical_interest_score FLOAT DEFAULT 0.0,
  programming_score FLOAT DEFAULT 0.0,
  logical_reasoning_score FLOAT DEFAULT 0.0,
  problem_solving_score FLOAT DEFAULT 0.0,
  communication_score FLOAT DEFAULT 0.0,
  preferred_domains TEXT,
  work_preference VARCHAR(60) DEFAULT 'Coding & Building Systems',
  overall_score FLOAT DEFAULT 0.0,
  completed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_assessment_student FOREIGN KEY (student_id) REFERENCES student_profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 8. Assessment Answers
CREATE TABLE IF NOT EXISTS assessment_answers (
  id INT AUTO_INCREMENT PRIMARY KEY,
  assessment_id INT NOT NULL,
  question_id VARCHAR(40) NOT NULL,
  category VARCHAR(50) NOT NULL,
  question_text TEXT NOT NULL,
  selected_option VARCHAR(255) NOT NULL,
  score_value FLOAT DEFAULT 0.0,
  CONSTRAINT fk_answers_assessment FOREIGN KEY (assessment_id) REFERENCES assessments(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 9. AI Career Recommendations
CREATE TABLE IF NOT EXISTS career_recommendations (
  id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT NOT NULL,
  assessment_id INT NULL,
  career_id INT NOT NULL,
  match_score FLOAT NOT NULL,
  ml_probability FLOAT DEFAULT 0.0,
  dt_prediction_match FLOAT DEFAULT 0.0,
  cosine_similarity_score FLOAT DEFAULT 0.0,
  academic_fit_score FLOAT DEFAULT 0.0,
  explanation TEXT,
  `rank` INT DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_rec_student FOREIGN KEY (student_id) REFERENCES student_profiles(id) ON DELETE CASCADE,
  CONSTRAINT fk_rec_assessment FOREIGN KEY (assessment_id) REFERENCES assessments(id) ON DELETE SET NULL,
  CONSTRAINT fk_rec_career FOREIGN KEY (career_id) REFERENCES career_categories(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 10. Learning Resources
CREATE TABLE IF NOT EXISTS learning_resources (
  id INT AUTO_INCREMENT PRIMARY KEY,
  career_id INT NOT NULL,
  skill_id INT NULL,
  title VARCHAR(180) NOT NULL,
  stage VARCHAR(20) NOT NULL DEFAULT 'beginner',
  resource_type VARCHAR(40) DEFAULT 'Course',
  provider VARCHAR(80) DEFAULT 'Free Resource',
  url VARCHAR(350) NOT NULL,
  duration_hours INT DEFAULT 4,
  description TEXT,
  sort_order INT DEFAULT 1,
  CONSTRAINT fk_res_career FOREIGN KEY (career_id) REFERENCES career_categories(id) ON DELETE CASCADE,
  CONSTRAINT fk_res_skill FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- 11. Learning Progress Tracking
CREATE TABLE IF NOT EXISTS learning_progress (
  id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT NOT NULL,
  resource_id INT NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'not_started',
  notes TEXT,
  completed_at DATETIME NULL,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_student_resource (student_id, resource_id),
  CONSTRAINT fk_prog_student FOREIGN KEY (student_id) REFERENCES student_profiles(id) ON DELETE CASCADE,
  CONSTRAINT fk_prog_resource FOREIGN KEY (resource_id) REFERENCES learning_resources(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Bonus: Contact Inquiries
CREATE TABLE IF NOT EXISTS contact_messages (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  email VARCHAR(150) NOT NULL,
  subject VARCHAR(180) NOT NULL,
  message TEXT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- Note: Running `python backend/app.py` automatically seeds the initial
-- Admin account, 52 technical skills, 14 career categories, 84 learning resources,
-- and 3 realistic demo student accounts with real ML recommendations.
