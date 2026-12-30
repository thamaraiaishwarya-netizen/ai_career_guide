# Canonical domains, skills, careers, feature encoding, and question bank definitions

DOMAINS = [
    "Software Development",
    "Data Science",
    "Artificial Intelligence",
    "Machine Learning",
    "Web Development",
    "Cybersecurity",
    "Cloud Computing",
    "UI/UX Design",
    "Business Analytics",
]

DOMAIN_TO_FEATURE = {
    "Software Development": "domain_software_dev",
    "Data Science": "domain_data_science",
    "Artificial Intelligence": "domain_ai",
    "Machine Learning": "domain_ml",
    "Web Development": "domain_web_dev",
    "Cybersecurity": "domain_cybersecurity",
    "Cloud Computing": "domain_cloud",
    "UI/UX Design": "domain_uiux",
    "Business Analytics": "domain_business_analytics",
}

EDUCATION_LEVEL_MAP = {
    "high school": 1,
    "diploma": 1,
    "bca": 2,
    "bsc cs": 2,
    "bsc computer science": 2,
    "bsc it": 2,
    "bsc": 2,
    "bcom": 2,
    "bba": 2,
    "ba": 2,
    "btech": 3,
    "b.tech": 3,
    "be": 3,
    "b.e": 3,
    "btech cs": 3,
    "btech it": 3,
    "mca": 4,
    "msc": 4,
    "msc cs": 4,
    "msc data science": 4,
    "mtech": 4,
    "m.tech": 4,
    "mba": 4,
    "phd": 5,
}

SKILL_GROUPS = {
    "skill_python": ["Python", "Flask", "Django"],
    "skill_web": ["HTML", "CSS", "JavaScript", "TypeScript", "React", "Node.js", "Tailwind CSS"],
    "skill_data_science": ["Pandas", "NumPy", "Statistics", "Data Visualization", "Excel", "Power BI", "Tableau"],
    "skill_ai_ml": ["Scikit-learn", "Deep Learning", "TensorFlow", "NLP", "PyTorch"],
    "skill_sql_db": ["SQL", "MongoDB", "PostgreSQL"],
    "skill_cloud_devops": ["AWS", "Docker", "Kubernetes", "CI/CD", "Terraform", "Linux"],
    "skill_security": ["Network Security", "Ethical Hacking", "Cryptography", "SIEM", "Linux"],
    "skill_uiux": ["Figma", "UI Design", "UX Research", "Wireframing", "Prototyping"],
    "skill_testing": ["Manual Testing", "Automated Testing", "Selenium", "Unit Testing"],
    "skill_business_bi": ["Excel", "Power BI", "Tableau", "Requirement Analysis", "Agile", "SQL"],
    "skill_backend": ["Python", "Java", "Node.js", "Flask", "Django", "REST APIs", "SQL", "PostgreSQL"],
    "skill_frontend": ["HTML", "CSS", "JavaScript", "TypeScript", "React", "Tailwind CSS"],
    "skill_dsa": ["Data Structures", "Algorithms", "C++", "Java", "Python", "Git"],
}

WORK_PREFERENCES = [
    "Coding & Building Systems",
    "Analyzing Data & Insights",
    "Creative & Visual Design",
    "Security & Problem Defense",
    "Business Strategy & Collaboration",
]

FEATURE_COLUMNS = [
    "academic_percentage",
    "education_level",
    "technical_interest_score",
    "programming_score",
    "logical_reasoning_score",
    "problem_solving_score",
    "communication_score",
    "domain_software_dev",
    "domain_data_science",
    "domain_ai",
    "domain_ml",
    "domain_web_dev",
    "domain_cybersecurity",
    "domain_cloud",
    "domain_uiux",
    "domain_business_analytics",
    "skill_python",
    "skill_web",
    "skill_data_science",
    "skill_ai_ml",
    "skill_sql_db",
    "skill_cloud_devops",
    "skill_security",
    "skill_uiux",
    "skill_testing",
    "skill_business_bi",
    "skill_backend",
    "skill_frontend",
    "skill_dsa",
    "work_pref_coding",
    "work_pref_analytical",
    "work_pref_creative",
    "work_pref_security",
    "work_pref_management",
]

CAREER_LABELS = [
    "Python Developer",
    "Full Stack Developer",
    "Web Developer",
    "Backend Developer",
    "Software Tester",
    "Data Analyst",
    "Data Scientist",
    "AI Engineer",
    "Machine Learning Engineer",
    "Cybersecurity Analyst",
    "Cloud Engineer",
    "DevOps Engineer",
    "UI/UX Designer",
    "Business Analyst",
]


def encode_education_level(education: str) -> int:
    if not education:
        return 2
    key = education.strip().lower()
    if key in EDUCATION_LEVEL_MAP:
        return EDUCATION_LEVEL_MAP[key]
    for token, level in EDUCATION_LEVEL_MAP.items():
        if token in key:
            return level
    return 2


ASSESSMENT_QUESTIONS = [
    # 1. Technical Interest Questions
    {
        "id": "ti_1",
        "category": "technical_interest",
        "question": "Which activity excites you the most during a college project?",
        "options": [
            {"label": "Writing clean backend code, APIs, and automation scripts", "score": 95},
            {"label": "Exploring datasets to uncover hidden trends and insights", "score": 90},
            {"label": "Building interactive, responsive websites and user interfaces", "score": 88},
            {"label": "Coordinating project plans, timelines, and stakeholder goals", "score": 68},
        ],
    },
    {
        "id": "ti_2",
        "category": "technical_interest",
        "question": "How often do you explore new frameworks, AI tools, or tech blogs outside class?",
        "options": [
            {"label": "Almost every week — I love building mini side projects", "score": 96},
            {"label": "A few times a month when something interesting comes up", "score": 78},
            {"label": "Occasionally before exams or project submissions", "score": 58},
            {"label": "Rarely — I prefer focusing on non-technical subjects", "score": 35},
        ],
    },
    {
        "id": "ti_3",
        "category": "technical_interest",
        "question": "If given a weekend hackathon, which role would you pick?",
        "options": [
            {"label": "ML/AI Engineer or Backend Architect", "score": 95},
            {"label": "Full Stack / Frontend Developer or Security Analyst", "score": 90},
            {"label": "UI/UX Designer & Prototype Lead", "score": 72},
            {"label": "Business Pitch & Market Research Lead", "score": 60},
        ],
    },
    # 2. Programming Knowledge Assessment
    {
        "id": "prog_1",
        "category": "programming",
        "question": "What is the average time complexity of searching for a key in a well-balanced hash map?",
        "options": [
            {"label": "O(1)", "score": 100, "correct": True},
            {"label": "O(log n)", "score": 35},
            {"label": "O(n)", "score": 20},
            {"label": "O(n log n)", "score": 10},
        ],
    },
    {
        "id": "prog_2",
        "category": "programming",
        "question": "In SQL, which clause is used to filter aggregated group results?",
        "options": [
            {"label": "HAVING", "score": 100, "correct": True},
            {"label": "WHERE", "score": 40},
            {"label": "GROUP BY", "score": 25},
            {"label": "ORDER BY", "score": 10},
        ],
    },
    {
        "id": "prog_3",
        "category": "programming",
        "question": "Which HTTP method is idempotent and typically used to replace/update an existing resource?",
        "options": [
            {"label": "PUT", "score": 100, "correct": True},
            {"label": "POST", "score": 30},
            {"label": "CONNECT", "score": 10},
            {"label": "TRACE", "score": 10},
        ],
    },
    {
        "id": "prog_4",
        "category": "programming",
        "question": "In Python, which data structure is immutable and preserves insertion order?",
        "options": [
            {"label": "Tuple", "score": 100, "correct": True},
            {"label": "List", "score": 30},
            {"label": "Dictionary", "score": 20},
            {"label": "Set", "score": 15},
        ],
    },
    # 3. Logical Reasoning Questions
    {
        "id": "log_1",
        "category": "logical_reasoning",
        "question": "Complete the sequence: 2, 6, 12, 20, 30, ?",
        "options": [
            {"label": "42", "score": 100, "correct": True},
            {"label": "40", "score": 30},
            {"label": "38", "score": 15},
            {"label": "44", "score": 20},
        ],
    },
    {
        "id": "log_2",
        "category": "logical_reasoning",
        "question": "If all servers are machines and some machines are cloud nodes, which statement must be true?",
        "options": [
            {"label": "Some machines are servers", "score": 100, "correct": True},
            {"label": "All servers are cloud nodes", "score": 15},
            {"label": "All cloud nodes are servers", "score": 15},
            {"label": "No cloud node is a server", "score": 20},
        ],
    },
    {
        "id": "log_3",
        "category": "logical_reasoning",
        "question": "A bug occurs only when users submit an empty form on mobile Chrome. What is the best first diagnostic step?",
        "options": [
            {"label": "Reproduce the exact condition and inspect client/server validation logs", "score": 100, "correct": True},
            {"label": "Rewrite the entire authentication module from scratch", "score": 15},
            {"label": "Disable form validation for mobile users", "score": 10},
            {"label": "Upgrade the database server immediately", "score": 20},
        ],
    },
    # 4. Problem-Solving Assessment
    {
        "id": "ps_1",
        "category": "problem_solving",
        "question": "An API endpoint suddenly slowed down from 120ms to 4.5s in production. How do you approach it?",
        "options": [
            {"label": "Profile database queries, inspect slow logs, check indexing and caching", "score": 100, "correct": True},
            {"label": "Restart the server repeatedly until it stabilizes", "score": 25},
            {"label": "Ask users to refresh the page more slowly", "score": 5},
            {"label": "Change the frontend button color to distract users", "score": 5},
        ],
    },
    {
        "id": "ps_2",
        "category": "problem_solving",
        "question": "When facing an unfamiliar complex problem, what strategy works best for you?",
        "options": [
            {"label": "Break it into smaller subproblems, prototype quickly, and validate edge cases", "score": 96},
            {"label": "Research existing solutions and adapt the best pattern to fit", "score": 85},
            {"label": "Work through examples manually until the logic clicks", "score": 78},
            {"label": "Wait for detailed step-by-step instructions before starting", "score": 40},
        ],
    },
    {
        "id": "ps_3",
        "category": "problem_solving",
        "question": "A machine learning model scores 99% on training data but 61% on test data. What is happening?",
        "options": [
            {"label": "Overfitting — use regularization, more data, or simpler features", "score": 100, "correct": True},
            {"label": "Underfitting — make the model even more complex", "score": 20},
            {"label": "Perfect generalization — deploy immediately", "score": 5},
            {"label": "Slow CPU clock speed", "score": 5},
        ],
    },
    # 5. Communication Skills Assessment
    {
        "id": "comm_1",
        "category": "communication",
        "question": "How comfortable are you presenting a technical project to non-technical stakeholders?",
        "options": [
            {"label": "Very comfortable — I simplify jargon with visuals and clear outcomes", "score": 96},
            {"label": "Comfortable after rehearsing slides and talking points", "score": 80},
            {"label": "Somewhat nervous, I prefer written documentation", "score": 60},
            {"label": "Uncomfortable — I prefer avoiding presentations entirely", "score": 38},
        ],
    },
    {
        "id": "comm_2",
        "category": "communication",
        "question": "A teammate disagrees with your architecture choice during a sprint review. How do you respond?",
        "options": [
            {"label": "Listen objectively, compare trade-offs with data, and align on team goals", "score": 96},
            {"label": "Propose a quick prototype to test both ideas", "score": 88},
            {"label": "Agree quietly to avoid conflict", "score": 52},
            {"label": "Insist on my approach since I wrote the initial code", "score": 32},
        ],
    },
    {
        "id": "comm_3",
        "category": "communication",
        "question": "How do you typically document your work or project findings?",
        "options": [
            {"label": "Clear READMEs, structured diagrams, and concise executive summaries", "score": 95},
            {"label": "Inline code comments and basic bullet-point notes", "score": 76},
            {"label": "Short chat messages when someone asks", "score": 50},
            {"label": "I rarely write documentation", "score": 30},
        ],
    },
]
