import json
from datetime import date, datetime, timezone
from models import (
    SessionLocal,
    User,
    StudentProfile,
    Skill,
    StudentSkill,
    CareerCategory,
    CareerRequirement,
    Assessment,
    AssessmentAnswer,
    CareerRecommendation,
    LearningResource,
    LearningProgress,
)
from utils.auth import hash_password
from config import Config

SKILLS_SEED = [
    ("Python", "Programming", "General-purpose language ideal for backend, automation, data science, and AI."),
    ("Java", "Programming", "Enterprise-grade object-oriented language for scalable backend systems."),
    ("JavaScript", "Programming", "Core scripting language of the web for interactive frontends and servers."),
    ("TypeScript", "Programming", "Typed superset of JavaScript for robust large-scale applications."),
    ("C++", "Programming", "High-performance systems programming and competitive algorithm language."),
    ("SQL", "Database", "Declarative language for querying and managing relational databases."),
    ("Data Structures", "Programming", "Arrays, trees, graphs, hash maps, and efficient data organization."),
    ("Algorithms", "Programming", "Problem-solving paradigms, complexity analysis, and optimization."),
    ("Git", "Tools", "Distributed version control system for collaborative development."),
    ("REST APIs", "Backend", "Architectural style for building interoperable HTTP web services."),
    ("HTML", "Web", "Standard markup language for structuring web pages and content."),
    ("CSS", "Web", "Styling language for layouts, responsive grids, and visual design."),
    ("React", "Web", "Component-based JavaScript library for building modern user interfaces."),
    ("Node.js", "Backend", "Server-side JavaScript runtime for fast, event-driven network apps."),
    ("Flask", "Backend", "Lightweight Python micro-framework for APIs and web services."),
    ("Django", "Backend", "Batteries-included Python web framework for rapid secure development."),
    ("Tailwind CSS", "Web", "Utility-first CSS framework for rapid custom UI styling."),
    ("MongoDB", "Database", "Document-oriented NoSQL database for flexible JSON-like storage."),
    ("PostgreSQL", "Database", "Advanced open-source relational database with rich indexing and JSON support."),
    ("Pandas", "Data & AI", "Python library for data manipulation, cleaning, and tabular analysis."),
    ("NumPy", "Data & AI", "Fundamental scientific computing package for numerical array operations."),
    ("Scikit-learn", "Data & AI", "Machine learning library for classification, regression, and clustering."),
    ("Deep Learning", "Data & AI", "Neural network architectures for vision, speech, and language tasks."),
    ("TensorFlow", "Data & AI", "End-to-end open-source platform for training and deploying ML models."),
    ("PyTorch", "Data & AI", "Flexible deep learning framework favored for research and production AI."),
    ("NLP", "Data & AI", "Natural Language Processing for text understanding, chatbots, and LLMs."),
    ("Statistics", "Data & AI", "Probability, hypothesis testing, distributions, and inferential analysis."),
    ("Data Visualization", "Data & AI", "Communicating insights via clear charts, plots, and interactive dashboards."),
    ("Excel", "Analytics", "Spreadsheet modeling, pivot tables, lookups, and business reporting."),
    ("Power BI", "Analytics", "Business intelligence platform for interactive dashboards and KPIs."),
    ("Tableau", "Analytics", "Visual analytics suite for storytelling with enterprise data."),
    ("Network Security", "Security", "Protecting network infrastructure from intrusion and unauthorized access."),
    ("Ethical Hacking", "Security", "Authorized penetration testing to discover and remediate vulnerabilities."),
    ("Linux", "Cloud & DevOps", "Open-source OS administration, shell scripting, and server operations."),
    ("Cryptography", "Security", "Encryption, hashing, PKI, and secure communication fundamentals."),
    ("SIEM", "Security", "Security Information and Event Management for threat detection and logs."),
    ("AWS", "Cloud & DevOps", "Amazon Web Services cloud compute, storage, IAM, and managed services."),
    ("Docker", "Cloud & DevOps", "Containerization platform for packaging portable, reproducible applications."),
    ("Kubernetes", "Cloud & DevOps", "Container orchestration for scaling, healing, and automating deployments."),
    ("CI/CD", "Cloud & DevOps", "Automated build, test, and deployment pipelines for rapid releases."),
    ("Terraform", "Cloud & DevOps", "Infrastructure-as-Code tool for provisioning reproducible cloud resources."),
    ("Manual Testing", "Testing", "Exploratory test cases, defect tracking, and QA documentation."),
    ("Automated Testing", "Testing", "Writing reliable automated regression and integration test suites."),
    ("Selenium", "Testing", "Browser automation framework for end-to-end web application testing."),
    ("Unit Testing", "Testing", "Verifying individual functions and modules with pytest or Jest."),
    ("Figma", "Design", "Collaborative interface design, component systems, and interactive prototyping."),
    ("UI Design", "Design", "Visual hierarchy, typography, color theory, and responsive layouts."),
    ("UX Research", "Design", "User interviews, usability testing, personas, and journey mapping."),
    ("Wireframing", "Design", "Low-fidelity structural blueprints for validating product flows quickly."),
    ("Prototyping", "Design", "Interactive mockups for testing usability before engineering build."),
    ("Requirement Analysis", "Business", "Eliciting, structuring, and validating stakeholder requirements."),
    ("Agile", "Business", "Iterative sprint planning, backlog grooming, and cross-functional delivery."),
]

CAREERS_SEED = [
    {
        "name": "Python Developer",
        "domain": "Software Development",
        "description": "Design, build, and maintain scalable applications, automation scripts, and backend APIs using Python and modern frameworks.",
        "avg_salary_lpa": "5 - 15 LPA",
        "avg_salary_usd": "$80k - $130k",
        "growth_rate": "19% YoY",
        "demand_level": "Very High",
        "min_academic_percentage": 62.0,
        "education_paths": ["BCA", "BSc CS", "BTech", "BE", "MCA", "MSc CS"],
        "interest_keywords": ["Programming", "Problem Solving", "Python", "Automation", "Backend", "Software"],
        "key_responsibilities": [
            "Develop clean, reusable Python modules and REST APIs",
            "Integrate relational databases and third-party services",
            "Write automated unit tests and debug performance bottlenecks",
            "Collaborate on code reviews, Git workflows, and deployments",
        ],
        "recommended_languages": ["Python", "SQL", "Bash"],
        "recommended_frameworks": ["Flask", "Django", "FastAPI", "pytest"],
        "work_style": "Coding & Building Systems",
        "requirements": [
            ("Python", "advanced", 1.5, True),
            ("SQL", "intermediate", 1.2, True),
            ("Flask", "intermediate", 1.1, True),
            ("REST APIs", "intermediate", 1.2, True),
            ("Git", "intermediate", 0.9, True),
            ("Data Structures", "intermediate", 1.1, False),
            ("Unit Testing", "beginner", 0.8, False),
            ("Django", "beginner", 0.7, False),
        ],
        "resources": [
            ("beginner", "Python Official Tutorial", "Documentation", "Python.org", "https://docs.python.org/3/tutorial/", 10, "Master Python syntax, data types, functions, and modules from the ground up.", "Python"),
            ("beginner", "SQL Basics & Interactive Exercises", "Interactive Course", "SQLBolt", "https://sqlbolt.com/", 6, "Learn SELECT, JOINs, GROUP BY, and database modeling interactively.", "SQL"),
            ("intermediate", "CS50's Introduction to Programming with Python", "Video Course", "Harvard Online", "https://cs50.harvard.edu/python/", 24, "Build real-world Python projects covering OOP, testing, and file I/O.", "Python"),
            ("intermediate", "Flask Mega-Tutorial & REST APIs", "Guide", "Flask Docs", "https://flask.palletsprojects.com/en/stable/tutorial/", 12, "Create full REST APIs with routing, blueprints, auth, and database ORM.", "Flask"),
            ("advanced", "Testing Python Applications with pytest", "Documentation", "pytest.org", "https://docs.pytest.org/en/stable/getting-started.html", 8, "Write fixtures, mocks, and CI-ready automated test suites.", "Unit Testing"),
            ("advanced", "FastAPI & Production Backend Patterns", "Tutorial", "FastAPI Docs", "https://fastapi.tiangolo.com/tutorial/", 14, "Learn async Python APIs, validation schemas, OpenAPI docs, and deployment.", "REST APIs"),
        ],
    },
    {
        "name": "Full Stack Developer",
        "domain": "Web Development",
        "description": "Architect and ship complete web applications end-to-end, spanning modern responsive frontends, backend APIs, and databases.",
        "avg_salary_lpa": "6 - 18 LPA",
        "avg_salary_usd": "$85k - $140k",
        "growth_rate": "22% YoY",
        "demand_level": "Very High",
        "min_academic_percentage": 62.0,
        "education_paths": ["BCA", "BSc CS", "BTech", "BE", "MCA"],
        "interest_keywords": ["Web Development", "Full Stack", "Programming", "Frontend", "Backend", "Building Apps"],
        "key_responsibilities": [
            "Build responsive React/TypeScript user interfaces",
            "Engineer secure RESTful backend APIs and authentication flows",
            "Design database schemas and optimize query performance",
            "Deploy, monitor, and iterate on production web applications",
        ],
        "recommended_languages": ["JavaScript", "TypeScript", "Python", "SQL", "HTML", "CSS"],
        "recommended_frameworks": ["React", "Node.js", "Tailwind CSS", "Flask", "Express"],
        "work_style": "Coding & Building Systems",
        "requirements": [
            ("HTML", "advanced", 1.1, True),
            ("CSS", "advanced", 1.0, True),
            ("JavaScript", "advanced", 1.5, True),
            ("React", "intermediate", 1.4, True),
            ("Node.js", "intermediate", 1.2, True),
            ("SQL", "intermediate", 1.1, True),
            ("REST APIs", "intermediate", 1.2, True),
            ("Git", "intermediate", 0.9, False),
            ("Tailwind CSS", "beginner", 0.7, False),
            ("Docker", "beginner", 0.7, False),
        ],
        "resources": [
            ("beginner", "Responsive Web Design Certification", "Interactive Course", "freeCodeCamp", "https://www.freecodecamp.org/learn/2022/responsive-web-design/", 20, "Master semantic HTML5, Flexbox, CSS Grid, and accessible layouts.", "HTML"),
            ("beginner", "Modern JavaScript Fundamentals", "Guide", "MDN Web Docs", "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide", 16, "Learn ES6+, async/await, DOM APIs, and functional patterns.", "JavaScript"),
            ("intermediate", "Official React Documentation & Tutorial", "Documentation", "React.dev", "https://react.dev/learn", 18, "Build interactive UIs with hooks, state management, and reusable components.", "React"),
            ("intermediate", "Full Stack Open University Course", "Course", "University of Helsinki", "https://fullstackopen.com/en/", 35, "Deep dive into React, Node.js, REST APIs, databases, and testing.", "Node.js"),
            ("advanced", "Docker Getting Started Curriculum", "Documentation", "Docker Docs", "https://docs.docker.com/get-started/", 8, "Containerize frontend, backend, and database services cleanly.", "Docker"),
            ("advanced", "System Design Primer for Web Apps", "Open Book", "GitHub", "https://github.com/donnemartin/system-design-primer", 20, "Understand scaling, caching, load balancing, and production architecture.", "REST APIs"),
        ],
    },
    {
        "name": "Web Developer",
        "domain": "Web Development",
        "description": "Craft fast, accessible, and visually appealing websites and single-page web applications with modern HTML, CSS, and JavaScript.",
        "avg_salary_lpa": "4 - 12 LPA",
        "avg_salary_usd": "$70k - $115k",
        "growth_rate": "16% YoY",
        "demand_level": "High",
        "min_academic_percentage": 55.0,
        "education_paths": ["BCA", "BSc CS", "BSc IT", "Diploma", "BTech"],
        "interest_keywords": ["Web Development", "Frontend", "Design", "HTML", "JavaScript", "Creative Coding"],
        "key_responsibilities": [
            "Translate design wireframes into responsive, pixel-accurate pages",
            "Build interactive components with JavaScript and React",
            "Optimize page performance, SEO, and cross-browser compatibility",
            "Integrate frontend views with backend REST endpoints",
        ],
        "recommended_languages": ["HTML", "CSS", "JavaScript", "TypeScript"],
        "recommended_frameworks": ["React", "Tailwind CSS", "Vite", "Next.js"],
        "work_style": "Coding & Building Systems",
        "requirements": [
            ("HTML", "advanced", 1.5, True),
            ("CSS", "advanced", 1.4, True),
            ("JavaScript", "intermediate", 1.5, True),
            ("React", "intermediate", 1.2, True),
            ("Tailwind CSS", "intermediate", 1.0, False),
            ("Git", "beginner", 0.9, True),
            ("UI Design", "beginner", 0.8, False),
            ("REST APIs", "beginner", 0.8, False),
        ],
        "resources": [
            ("beginner", "Learn Web Development Track", "Course", "MDN Web Docs", "https://developer.mozilla.org/en-US/docs/Learn", 18, "Solidify web standards, forms, layout, and accessibility fundamentals.", "HTML"),
            ("beginner", "CSS Flexbox & Grid Interactive Guide", "Guide", "CSS-Tricks", "https://css-tricks.com/snippets/css/a-guide-to-flexbox/", 5, "Build responsive navigation bars, cards, and dashboard grids effortlessly.", "CSS"),
            ("intermediate", "JavaScript30: Build 30 Vanilla Projects", "Project Series", "Wes Bos", "https://javascript30.com/", 20, "Sharpen practical DOM, event handling, and async API skills.", "JavaScript"),
            ("intermediate", "Tailwind CSS Core Concepts", "Documentation", "Tailwind CSS", "https://tailwindcss.com/docs/utility-first", 6, "Style clean, responsive, dark/light web interfaces rapidly.", "Tailwind CSS"),
            ("advanced", "React Performance & Advanced Patterns", "Documentation", "React.dev", "https://react.dev/reference/react", 14, "Master memoization, custom hooks, routing, and state architecture.", "React"),
            ("advanced", "Web.dev Performance & Core Web Vitals", "Guide", "Google Web.dev", "https://web.dev/learn/performance", 10, "Optimize LCP, CLS, lazy loading, and bundle sizes for production.", "JavaScript"),
        ],
    },
    {
        "name": "Backend Developer",
        "domain": "Software Development",
        "description": "Engineer high-reliability server architectures, APIs, authentication layers, and optimized database systems powering web and mobile apps.",
        "avg_salary_lpa": "6 - 18 LPA",
        "avg_salary_usd": "$90k - $145k",
        "growth_rate": "19% YoY",
        "demand_level": "Very High",
        "min_academic_percentage": 65.0,
        "education_paths": ["BTech", "BE", "BCA", "MCA", "BSc CS"],
        "interest_keywords": ["Backend", "Databases", "APIs", "Architecture", "Programming", "Problem Solving"],
        "key_responsibilities": [
            "Design scalable REST/GraphQL APIs and microservices",
            "Model relational and NoSQL databases with proper indexing",
            "Implement authentication, authorization, and rate limiting",
            "Monitor latency, throughput, and system reliability",
        ],
        "recommended_languages": ["Python", "Java", "Node.js", "SQL"],
        "recommended_frameworks": ["Django", "Flask", "Spring Boot", "Express"],
        "work_style": "Coding & Building Systems",
        "requirements": [
            ("Python", "intermediate", 1.2, True),
            ("SQL", "advanced", 1.5, True),
            ("REST APIs", "advanced", 1.5, True),
            ("PostgreSQL", "intermediate", 1.1, True),
            ("Data Structures", "intermediate", 1.2, True),
            ("Algorithms", "intermediate", 1.0, False),
            ("Docker", "intermediate", 0.9, False),
            ("Git", "intermediate", 0.9, False),
            ("Linux", "beginner", 0.8, False),
        ],
        "resources": [
            ("beginner", "Backend Developer Roadmap", "Roadmap", "roadmap.sh", "https://roadmap.sh/backend", 4, "Visual step-by-step map of modern backend engineering concepts.", "REST APIs"),
            ("beginner", "PostgreSQL Tutorial for Beginners", "Tutorial", "PostgreSQL Docs", "https://www.postgresql.org/docs/current/tutorial.html", 10, "Learn joins, indexes, transactions, and relational constraints.", "PostgreSQL"),
            ("intermediate", "Django Official Getting Started", "Documentation", "Django Project", "https://docs.djangoproject.com/en/stable/intro/tutorial01/", 14, "Build secure database-backed web services with ORM and auth.", "Django"),
            ("intermediate", "Data Structures & Algorithms in Python", "Course", "freeCodeCamp", "https://www.freecodecamp.org/learn/scientific-computing-with-python/", 18, "Strengthen algorithmic thinking and backend efficiency.", "Data Structures"),
            ("advanced", "Microservices & API Security Best Practices", "Guide", "OWASP", "https://owasp.org/www-project-api-security/", 8, "Protect APIs against injection, broken auth, and rate abuse.", "REST APIs"),
            ("advanced", "Containerized Deployment with Docker", "Documentation", "Docker Docs", "https://docs.docker.com/guides/", 10, "Package and orchestrate multi-service backend environments.", "Docker"),
        ],
    },
    {
        "name": "Software Tester",
        "domain": "Software Development",
        "description": "Ensure software quality, reliability, and user trust by designing thorough manual and automated test strategies before release.",
        "avg_salary_lpa": "3.5 - 10 LPA",
        "avg_salary_usd": "$65k - $105k",
        "growth_rate": "12% YoY",
        "demand_level": "High",
        "min_academic_percentage": 55.0,
        "education_paths": ["BCA", "BSc CS", "BSc IT", "BTech", "MCA"],
        "interest_keywords": ["Testing", "Quality Assurance", "Problem Solving", "Attention to Detail", "Automation"],
        "key_responsibilities": [
            "Design comprehensive test plans, cases, and edge-case checklists",
            "Execute functional, regression, and API testing cycles",
            "Build automated UI test scripts with Selenium or Playwright",
            "Report clear bug reproductions and collaborate with developers",
        ],
        "recommended_languages": ["Python", "JavaScript", "SQL"],
        "recommended_frameworks": ["Selenium", "pytest", "Postman", "Playwright"],
        "work_style": "Analyzing Data & Insights",
        "requirements": [
            ("Manual Testing", "advanced", 1.5, True),
            ("Automated Testing", "intermediate", 1.4, True),
            ("Selenium", "intermediate", 1.3, True),
            ("Unit Testing", "intermediate", 1.0, False),
            ("SQL", "beginner", 0.9, True),
            ("Python", "beginner", 0.9, False),
            ("Git", "beginner", 0.7, False),
            ("Agile", "beginner", 0.8, False),
        ],
        "resources": [
            ("beginner", "Software Testing Fundamentals", "Guide", "Ministry of Testing", "https://www.ministryoftesting.com/articles", 8, "Understand SDLC, STLC, test plans, and effective bug reporting.", "Manual Testing"),
            ("beginner", "SQL for Testers Quick Start", "Interactive Course", "SQLBolt", "https://sqlbolt.com/", 6, "Validate database records and backend data integrity with SQL.", "SQL"),
            ("intermediate", "Selenium WebDriver Documentation", "Documentation", "Selenium.dev", "https://www.selenium.dev/documentation/", 14, "Automate browser flows, waits, assertions, and cross-browser runs.", "Selenium"),
            ("intermediate", "API Testing Learning Center", "Course", "Postman Academy", "https://academy.postman.com/", 10, "Test REST APIs, status codes, schemas, and automated collections.", "Automated Testing"),
            ("advanced", "Playwright End-to-End Automation", "Documentation", "Playwright.dev", "https://playwright.dev/docs/intro", 12, "Build modern, flake-free automated regression suites with CI hooks.", "Automated Testing"),
            ("advanced", "Quality Engineering & Test Automation", "Course", "Test Automation University", "https://testautomationu.applitools.com/", 18, "Master CI integration, BDD frameworks, and visual testing.", "Unit Testing"),
        ],
    },
    {
        "name": "Data Analyst",
        "domain": "Data Science",
        "description": "Transform raw datasets into actionable business insights using SQL, Python, statistics, and compelling interactive dashboards.",
        "avg_salary_lpa": "5 - 14 LPA",
        "avg_salary_usd": "$72k - $118k",
        "growth_rate": "23% YoY",
        "demand_level": "Very High",
        "min_academic_percentage": 62.0,
        "education_paths": ["BCA", "BSc CS", "BCom", "BBA", "BTech", "MCA", "MBA"],
        "interest_keywords": ["Data Analysis", "Statistics", "Problem Solving", "Visualization", "SQL", "Business Insights"],
        "key_responsibilities": [
            "Clean, transform, and join multi-source operational datasets",
            "Write analytical SQL queries to track KPIs and cohorts",
            "Create clear executive dashboards in Power BI or Tableau",
            "Present data-driven recommendations to business teams",
        ],
        "recommended_languages": ["SQL", "Python", "R"],
        "recommended_frameworks": ["Pandas", "NumPy", "Power BI", "Tableau", "Excel"],
        "work_style": "Analyzing Data & Insights",
        "requirements": [
            ("SQL", "advanced", 1.5, True),
            ("Excel", "advanced", 1.3, True),
            ("Python", "intermediate", 1.2, True),
            ("Pandas", "intermediate", 1.3, True),
            ("Data Visualization", "intermediate", 1.3, True),
            ("Statistics", "intermediate", 1.1, True),
            ("Power BI", "intermediate", 1.1, False),
            ("Tableau", "beginner", 0.8, False),
        ],
        "resources": [
            ("beginner", "Data Analysis with Python", "Course", "freeCodeCamp", "https://www.freecodecamp.org/learn/data-analysis-with-python/", 18, "Learn NumPy, Pandas, Matplotlib, and real exploratory analysis.", "Pandas"),
            ("beginner", "Interactive SQL Tutorial for Analytics", "Tutorial", "Mode Analytics", "https://mode.com/sql-tutorial/", 10, "Master window functions, CTEs, aggregations, and cohort SQL.", "SQL"),
            ("intermediate", "Pandas Data Wrangling Track", "Interactive Course", "Kaggle Learn", "https://www.kaggle.com/learn/pandas", 8, "Clean missing values, group, reshape, and analyze tabular datasets.", "Pandas"),
            ("intermediate", "Power BI Guided Learning Path", "Course", "Microsoft Learn", "https://learn.microsoft.com/en-us/training/powerplatform/power-bi/", 14, "Build interactive executive dashboards with DAX and data modeling.", "Power BI"),
            ("advanced", "Statistics & Probability Course", "Course", "Khan Academy", "https://www.khanacademy.org/math/statistics-probability", 20, "Deepen hypothesis testing, confidence intervals, and A/B test rigor.", "Statistics"),
            ("advanced", "Data Visualization Best Practices", "Interactive Course", "Kaggle Learn", "https://www.kaggle.com/learn/data-visualization", 8, "Design clear visual stories that drive business decisions.", "Data Visualization"),
        ],
    },
    {
        "name": "Data Scientist",
        "domain": "Data Science",
        "description": "Combine statistical modeling, machine learning, and domain expertise to extract predictive insights and build data products.",
        "avg_salary_lpa": "8 - 22 LPA",
        "avg_salary_usd": "$105k - $165k",
        "growth_rate": "28% YoY",
        "demand_level": "Very High",
        "min_academic_percentage": 72.0,
        "education_paths": ["BTech", "BE", "MSc Data Science", "MCA", "MTech", "BSc CS"],
        "interest_keywords": ["Data Science", "Statistics", "Machine Learning", "Python", "Research", "Predictions"],
        "key_responsibilities": [
            "Perform exploratory data analysis and feature engineering",
            "Train, evaluate, and validate predictive statistical & ML models",
            "Design A/B experiments and quantify business impact",
            "Communicate complex model findings to leadership",
        ],
        "recommended_languages": ["Python", "SQL", "R"],
        "recommended_frameworks": ["Pandas", "NumPy", "Scikit-learn", "TensorFlow", "Jupyter"],
        "work_style": "Analyzing Data & Insights",
        "requirements": [
            ("Python", "advanced", 1.5, True),
            ("Statistics", "advanced", 1.5, True),
            ("Pandas", "advanced", 1.3, True),
            ("NumPy", "intermediate", 1.2, True),
            ("Scikit-learn", "advanced", 1.4, True),
            ("SQL", "intermediate", 1.1, True),
            ("Data Visualization", "intermediate", 1.0, False),
            ("Deep Learning", "beginner", 0.9, False),
        ],
        "resources": [
            ("beginner", "Python for Data Science", "Interactive Course", "Kaggle Learn", "https://www.kaggle.com/learn/python", 8, "Fast-paced hands-on Python foundation tailored for data science.", "Python"),
            ("beginner", "Intro to Statistics & Probability", "Course", "Khan Academy", "https://www.khanacademy.org/math/statistics-probability", 18, "Master distributions, Bayesian reasoning, and statistical inference.", "Statistics"),
            ("intermediate", "Intro to Machine Learning", "Interactive Course", "Kaggle Learn", "https://www.kaggle.com/learn/intro-to-machine-learning", 10, "Train decision trees and random forests on real housing data.", "Scikit-learn"),
            ("intermediate", "Scikit-learn User Guide & Tutorials", "Documentation", "scikit-learn.org", "https://scikit-learn.org/stable/user_guide.html", 16, "Learn pipelines, cross-validation, regularization, and feature selection.", "Scikit-learn"),
            ("advanced", "Feature Engineering & Model Tuning", "Interactive Course", "Kaggle Learn", "https://www.kaggle.com/learn/feature-engineering", 10, "Boost predictive accuracy with encoding, target stats, and PCA.", "Pandas"),
            ("advanced", "StatQuest Video Library", "Video Series", "StatQuest", "https://statquest.org/", 20, "Visual intuition for gradient boosting, SVMs, neural nets, and stats.", "Statistics"),
        ],
    },
    {
        "name": "AI Engineer",
        "domain": "Artificial Intelligence",
        "description": "Design, train, and deploy intelligent AI systems spanning deep learning, computer vision, NLP, and generative AI applications.",
        "avg_salary_lpa": "10 - 28 LPA",
        "avg_salary_usd": "$120k - $195k",
        "growth_rate": "36% YoY",
        "demand_level": "Explosive",
        "min_academic_percentage": 75.0,
        "education_paths": ["BTech", "BE", "MTech", "MSc CS", "MCA", "PhD"],
        "interest_keywords": ["Artificial Intelligence", "Deep Learning", "NLP", "LLMs", "Research", "Python", "Innovation"],
        "key_responsibilities": [
            "Develop neural network, NLP, and LLM-powered workflows",
            "Build scalable inference APIs and RAG pipelines",
            "Evaluate model safety, latency, and accuracy benchmarks",
            "Deploy optimized AI models to cloud GPU/CPU infrastructure",
        ],
        "recommended_languages": ["Python", "C++", "SQL"],
        "recommended_frameworks": ["PyTorch", "TensorFlow", "Scikit-learn", "Hugging Face", "FastAPI"],
        "work_style": "Coding & Building Systems",
        "requirements": [
            ("Python", "advanced", 1.5, True),
            ("Deep Learning", "advanced", 1.5, True),
            ("NLP", "intermediate", 1.3, True),
            ("PyTorch", "intermediate", 1.3, True),
            ("Scikit-learn", "intermediate", 1.1, True),
            ("NumPy", "intermediate", 1.0, False),
            ("TensorFlow", "beginner", 0.9, False),
            ("Docker", "beginner", 0.8, False),
        ],
        "resources": [
            ("beginner", "Elements of AI", "Course", "University of Helsinki", "https://www.elementsofai.com/", 15, "Clear conceptual foundation in search, probability, and neural networks.", "Deep Learning"),
            ("beginner", "Practical Deep Learning for Coders", "Course", "fast.ai", "https://course.fast.ai/", 30, "Top-down hands-on approach building real vision and NLP models.", "PyTorch"),
            ("intermediate", "Hugging Face NLP Course", "Course", "Hugging Face", "https://huggingface.co/learn/nlp-course/", 20, "Master transformers, embeddings, fine-tuning, and text generation.", "NLP"),
            ("intermediate", "PyTorch Official Beginner Tutorials", "Documentation", "PyTorch.org", "https://pytorch.org/tutorials/beginner/basics/intro.html", 14, "Understand tensors, autograd, datasets, and training loops.", "PyTorch"),
            ("advanced", "DeepLearning.AI Short Courses (Free Audit)", "Course", "DeepLearning.AI", "https://www.deeplearning.ai/short-courses/", 16, "Learn prompt engineering, RAG systems, vector DBs, and AI agents.", "NLP"),
            ("advanced", "Full Stack Deep Learning", "Course", "FSDL", "https://fullstackdeeplearning.com/", 22, "Ship, monitor, and maintain production AI systems reliably.", "Docker"),
        ],
    },
    {
        "name": "Machine Learning Engineer",
        "domain": "Machine Learning",
        "description": "Operationalize machine learning models from experimentation to resilient, high-throughput production pipelines and MLOps.",
        "avg_salary_lpa": "9 - 25 LPA",
        "avg_salary_usd": "$115k - $180k",
        "growth_rate": "32% YoY",
        "demand_level": "Explosive",
        "min_academic_percentage": 74.0,
        "education_paths": ["BTech", "BE", "MTech", "MSc Data Science", "MCA"],
        "interest_keywords": ["Machine Learning", "Algorithms", "Python", "MLOps", "Data Science", "Problem Solving"],
        "key_responsibilities": [
            "Build reproducible feature pipelines and model training workflows",
            "Optimize hyperparameters, model drift monitoring, and serving",
            "Package ML models as low-latency Dockerized REST microservices",
            "Collaborate with data scientists and platform engineers",
        ],
        "recommended_languages": ["Python", "SQL", "C++"],
        "recommended_frameworks": ["Scikit-learn", "TensorFlow", "PyTorch", "MLflow", "Docker"],
        "work_style": "Analyzing Data & Insights",
        "requirements": [
            ("Python", "advanced", 1.5, True),
            ("Scikit-learn", "advanced", 1.5, True),
            ("Deep Learning", "intermediate", 1.2, True),
            ("TensorFlow", "intermediate", 1.1, False),
            ("NumPy", "intermediate", 1.1, True),
            ("Pandas", "intermediate", 1.1, True),
            ("Statistics", "intermediate", 1.1, False),
            ("Docker", "intermediate", 1.0, True),
            ("AWS", "beginner", 0.8, False),
        ],
        "resources": [
            ("beginner", "Google Machine Learning Crash Course", "Course", "Google Developers", "https://developers.google.com/machine-learning/crash-course", 15, "Core ML concepts: loss, gradient descent, regularization, and embeddings.", "Scikit-learn"),
            ("beginner", "Intermediate Machine Learning", "Interactive Course", "Kaggle Learn", "https://www.kaggle.com/learn/intermediate-machine-learning", 10, "Pipelines, cross-validation, XGBoost, and leakage prevention.", "Pandas"),
            ("intermediate", "TensorFlow Core Tutorials", "Documentation", "TensorFlow.org", "https://www.tensorflow.org/tutorials", 16, "Train, evaluate, and export neural networks cleanly.", "TensorFlow"),
            ("intermediate", "Made With ML (MLOps Curriculum)", "Guide", "Made With ML", "https://madewithml.com/", 25, "Production ML: experiment tracking, testing, CI/CD, and serving.", "Docker"),
            ("advanced", "AWS Machine Learning Learning Plan", "Course", "AWS Skill Builder", "https://skillbuilder.aws/", 18, "Learn cloud model training, hosting, and scalable inference.", "AWS"),
            ("advanced", "Designing Machine Learning Systems Notes", "Guide", "Chip Huyen Blog", "https://huyenchip.com/blog/", 12, "Real-world engineering trade-offs in production ML systems.", "Deep Learning"),
        ],
    },
    {
        "name": "Cybersecurity Analyst",
        "domain": "Cybersecurity",
        "description": "Defend organizations against cyber threats through proactive vulnerability assessments, incident response, and security monitoring.",
        "avg_salary_lpa": "6 - 18 LPA",
        "avg_salary_usd": "$88k - $145k",
        "growth_rate": "29% YoY",
        "demand_level": "Very High",
        "min_academic_percentage": 62.0,
        "education_paths": ["BTech", "BE", "BCA", "BSc CS", "BSc IT", "MCA"],
        "interest_keywords": ["Cybersecurity", "Ethical Hacking", "Networks", "Security", "Problem Solving", "Defense"],
        "key_responsibilities": [
            "Monitor SIEM alerts and investigate suspicious security events",
            "Conduct penetration testing and vulnerability remediation scans",
            "Harden Linux servers, cloud IAM policies, and network firewalls",
            "Document incident reports and security awareness playbooks",
        ],
        "recommended_languages": ["Python", "Bash", "SQL"],
        "recommended_frameworks": ["Wireshark", "Nmap", "Metasploit", "Splunk", "OWASP ZAP"],
        "work_style": "Security & Problem Defense",
        "requirements": [
            ("Network Security", "advanced", 1.5, True),
            ("Linux", "intermediate", 1.3, True),
            ("Ethical Hacking", "intermediate", 1.4, True),
            ("Cryptography", "intermediate", 1.1, True),
            ("SIEM", "intermediate", 1.2, False),
            ("Python", "beginner", 0.9, False),
            ("SQL", "beginner", 0.7, False),
        ],
        "resources": [
            ("beginner", "Introduction to Cybersecurity", "Course", "Cisco NetAcad", "https://www.netacad.com/courses/cybersecurity", 12, "Learn threat landscapes, network defense, and security fundamentals.", "Network Security"),
            ("beginner", "OverTheWire: Bandit Linux Wargame", "Hands-On Lab", "OverTheWire", "https://overthewire.org/wargames/bandit/", 10, "Practice essential Linux command-line and SSH skills interactively.", "Linux"),
            ("intermediate", "TryHackMe Pre-Security & SOC Path", "Interactive Labs", "TryHackMe", "https://tryhackme.com/paths", 24, "Hands-on rooms covering networking, web exploits, and SOC analysis.", "Ethical Hacking"),
            ("intermediate", "OWASP Web Security Top 10", "Documentation", "OWASP", "https://owasp.org/www-project-top-ten/", 10, "Master the most critical web vulnerabilities and defenses.", "Ethical Hacking"),
            ("advanced", "PortSwigger Web Security Academy", "Free Labs", "PortSwigger", "https://portswigger.net/web-security", 30, "Industry-gold practical labs for SQLi, XSS, SSRF, and auth flaws.", "Cryptography"),
            ("advanced", "Microsoft Sentinel & SIEM Basics", "Course", "Microsoft Learn", "https://learn.microsoft.com/en-us/training/modules/intro-to-azure-sentinel/", 8, "Configure detection rules, log queries, and incident triage.", "SIEM"),
        ],
    },
    {
        "name": "Cloud Engineer",
        "domain": "Cloud Computing",
        "description": "Design, migrate, and operate resilient cloud infrastructure using AWS, containers, networking, and Infrastructure as Code.",
        "avg_salary_lpa": "7 - 20 LPA",
        "avg_salary_usd": "$95k - $155k",
        "growth_rate": "25% YoY",
        "demand_level": "Very High",
        "min_academic_percentage": 64.0,
        "education_paths": ["BTech", "BE", "BCA", "BSc IT", "MCA"],
        "interest_keywords": ["Cloud Computing", "AWS", "Infrastructure", "Linux", "Networking", "Scalability"],
        "key_responsibilities": [
            "Provision VPCs, IAM roles, compute clusters, and managed databases",
            "Automate infrastructure with Terraform and cloud templates",
            "Monitor availability, cost optimization, and security compliance",
            "Support scalable microservice deployments on Docker & Kubernetes",
        ],
        "recommended_languages": ["Python", "Bash", "YAML", "HCL"],
        "recommended_frameworks": ["AWS", "Docker", "Kubernetes", "Terraform", "GitHub Actions"],
        "work_style": "Coding & Building Systems",
        "requirements": [
            ("AWS", "advanced", 1.5, True),
            ("Linux", "intermediate", 1.3, True),
            ("Docker", "intermediate", 1.3, True),
            ("Kubernetes", "intermediate", 1.1, False),
            ("Terraform", "intermediate", 1.1, False),
            ("CI/CD", "intermediate", 1.0, True),
            ("Network Security", "beginner", 0.9, False),
            ("Python", "beginner", 0.8, False),
        ],
        "resources": [
            ("beginner", "AWS Cloud Practitioner Essentials", "Course", "AWS Skill Builder", "https://explore.skillbuilder.aws/learn", 12, "Core cloud concepts, compute, storage, billing, and shared security.", "AWS"),
            ("beginner", "Linux Journey Interactive Guide", "Guide", "LinuxJourney", "https://linuxjourney.com/", 10, "Master shell, processes, permissions, systemd, and networking.", "Linux"),
            ("intermediate", "Docker Curriculum for Beginners", "Tutorial", "Docker Curriculum", "https://docker-curriculum.com/", 8, "Build images, compose multi-container stacks, and push registries.", "Docker"),
            ("intermediate", "Terraform Tutorials & IaC Basics", "Documentation", "HashiCorp Developer", "https://developer.hashicorp.com/terraform/tutorials", 12, "Write declarative cloud infrastructure modules with state management.", "Terraform"),
            ("advanced", "Kubernetes Official Interactive Basics", "Documentation", "Kubernetes.io", "https://kubernetes.io/docs/tutorials/kubernetes-basics/", 16, "Deploy, scale, update, and troubleshoot clustered workloads.", "Kubernetes"),
            ("advanced", "Cloud Resume Challenge", "Capstone Project", "CloudResume", "https://cloudresumechallenge.dev/", 20, "Build a full CI/CD serverless cloud portfolio project.", "CI/CD"),
        ],
    },
    {
        "name": "DevOps Engineer",
        "domain": "Cloud Computing",
        "description": "Bridge development and operations by automating CI/CD pipelines, container orchestration, observability, and reliable releases.",
        "avg_salary_lpa": "7 - 22 LPA",
        "avg_salary_usd": "$100k - $160k",
        "growth_rate": "24% YoY",
        "demand_level": "Very High",
        "min_academic_percentage": 64.0,
        "education_paths": ["BTech", "BE", "BCA", "MCA", "BSc CS"],
        "interest_keywords": ["DevOps", "Automation", "Cloud Computing", "Docker", "CI/CD", "Infrastructure"],
        "key_responsibilities": [
            "Design zero-downtime CI/CD build, test, and release pipelines",
            "Manage Docker/Kubernetes production clusters and Helm charts",
            "Automate server configuration and infrastructure provisioning",
            "Implement structured logging, alerting, and SRE practices",
        ],
        "recommended_languages": ["Bash", "Python", "YAML", "Go"],
        "recommended_frameworks": ["Docker", "Kubernetes", "Jenkins", "GitHub Actions", "Terraform"],
        "work_style": "Coding & Building Systems",
        "requirements": [
            ("CI/CD", "advanced", 1.5, True),
            ("Docker", "advanced", 1.4, True),
            ("Linux", "advanced", 1.3, True),
            ("Kubernetes", "intermediate", 1.2, True),
            ("Terraform", "intermediate", 1.1, False),
            ("AWS", "intermediate", 1.1, False),
            ("Git", "intermediate", 1.0, True),
            ("Python", "beginner", 0.8, False),
        ],
        "resources": [
            ("beginner", "DevOps Engineer Roadmap", "Roadmap", "roadmap.sh", "https://roadmap.sh/devops", 4, "Clear map spanning Linux, Git, CI/CD, containers, and observability.", "CI/CD"),
            ("beginner", "GitHub Actions Quickstart Guide", "Documentation", "GitHub Docs", "https://docs.github.com/en/actions/quickstart", 6, "Automate builds, linters, tests, and deployments on every push.", "CI/CD"),
            ("intermediate", "Docker & Compose Deep Dive", "Documentation", "Docker Docs", "https://docs.docker.com/compose/", 10, "Run reliable multi-service staging and local dev stacks.", "Docker"),
            ("intermediate", "Kubernetes Production Guide", "Documentation", "Kubernetes.io", "https://kubernetes.io/docs/home/", 18, "Learn deployments, services, ingress, secrets, and autoscaling.", "Kubernetes"),
            ("advanced", "Google SRE Workbook (Free Online)", "Book", "Google SRE", "https://sre.google/books/", 20, "Industry best practices on SLOs, alerting, incident response, and toil.", "Linux"),
            ("advanced", "Terraform Cloud Provisioning Labs", "Documentation", "HashiCorp Developer", "https://developer.hashicorp.com/terraform/tutorials", 12, "Automate repeatable VPCs, EKS clusters, and cloud policies.", "Terraform"),
        ],
    },
    {
        "name": "UI/UX Designer",
        "domain": "UI/UX Design",
        "description": "Design intuitive, accessible, and delightful digital products through user research, wireframing, visual craft, and interactive prototyping.",
        "avg_salary_lpa": "5 - 16 LPA",
        "avg_salary_usd": "$75k - $132k",
        "growth_rate": "18% YoY",
        "demand_level": "High",
        "min_academic_percentage": 55.0,
        "education_paths": ["BDes", "BCA", "BSc CS", "BA", "BTech", "MCA"],
        "interest_keywords": ["UI/UX", "Design", "Creativity", "Figma", "User Experience", "Visual Design"],
        "key_responsibilities": [
            "Conduct user interviews, journey maps, and usability tests",
            "Create low-fidelity wireframes and high-fidelity Figma prototypes",
            "Maintain scalable design systems, typography, and color tokens",
            "Collaborate closely with frontend developers during handoff",
        ],
        "recommended_languages": ["HTML", "CSS"],
        "recommended_frameworks": ["Figma", "FigJam", "Framer", "Storybook"],
        "work_style": "Creative & Visual Design",
        "requirements": [
            ("Figma", "advanced", 1.5, True),
            ("UI Design", "advanced", 1.5, True),
            ("UX Research", "intermediate", 1.4, True),
            ("Wireframing", "intermediate", 1.2, True),
            ("Prototyping", "intermediate", 1.2, True),
            ("HTML", "beginner", 0.7, False),
            ("CSS", "beginner", 0.7, False),
        ],
        "resources": [
            ("beginner", "Figma Learn: Design Basics", "Video Series", "Figma Help Center", "https://help.figma.com/hc/en-us/categories/360002051613-Get-started", 8, "Master frames, auto-layout, components, and interactive flows.", "Figma"),
            ("beginner", "UX Design Foundations Articles", "Guide", "Nielsen Norman Group", "https://www.nngroup.com/articles/", 10, "Learn usability heuristics, cognitive load, and research methods.", "UX Research"),
            ("intermediate", "Material Design 3 Guidelines", "Design System", "Google Material", "https://m3.material.io/", 12, "Study accessibility, spacing scales, elevation, and color tokens.", "UI Design"),
            ("intermediate", "Laws of UX Interactive Reference", "Guide", "Laws of UX", "https://lawsofux.com/", 4, "Apply psychology principles like Hick's Law and Fitts's Law.", "UX Research"),
            ("advanced", "Figma Design Systems & Variables", "Guide", "Figma.com", "https://www.figma.com/resource-library/design-systems/", 10, "Architect multi-theme component libraries for engineering teams.", "Prototyping"),
            ("advanced", "Web Accessibility (WCAG) Fundamentals", "Guide", "MDN Web Docs", "https://developer.mozilla.org/en-US/docs/Web/Accessibility", 8, "Design inclusive, keyboard-friendly, contrast-compliant products.", "UI Design"),
        ],
    },
    {
        "name": "Business Analyst",
        "domain": "Business Analytics",
        "description": "Connect business strategy with technology by translating stakeholder needs into clear requirements, metrics, and data-backed plans.",
        "avg_salary_lpa": "5 - 15 LPA",
        "avg_salary_usd": "$75k - $125k",
        "growth_rate": "17% YoY",
        "demand_level": "High",
        "min_academic_percentage": 60.0,
        "education_paths": ["BBA", "BCom", "BCA", "MBA", "BTech", "MCA"],
        "interest_keywords": ["Business Analytics", "Strategy", "Communication", "Management", "Data Insights", "Product"],
        "key_responsibilities": [
            "Elicit stakeholder requirements and author crisp user stories",
            "Analyze operational metrics using SQL, Excel, and BI tools",
            "Facilitate Agile sprint planning, demos, and process mapping",
            "Measure ROI and recommend workflow improvements",
        ],
        "recommended_languages": ["SQL", "Excel"],
        "recommended_frameworks": ["Power BI", "Tableau", "Jira", "Confluence"],
        "work_style": "Business Strategy & Collaboration",
        "requirements": [
            ("Requirement Analysis", "advanced", 1.5, True),
            ("Excel", "advanced", 1.3, True),
            ("SQL", "intermediate", 1.2, True),
            ("Power BI", "intermediate", 1.2, True),
            ("Agile", "intermediate", 1.2, True),
            ("Data Visualization", "intermediate", 1.0, False),
            ("Tableau", "beginner", 0.8, False),
        ],
        "resources": [
            ("beginner", "Excel Skills for Business Fundamentals", "Guide", "Microsoft Support", "https://support.microsoft.com/en-us/excel", 10, "Master formulas, pivot tables, XLOOKUP, and financial dashboards.", "Excel"),
            ("beginner", "Agile & Scrum Official Guide", "Documentation", "Scrum.org", "https://scrumguides.org/scrum-guide.html", 4, "Learn sprint rituals, user stories, velocity, and backlog refinement.", "Agile"),
            ("intermediate", "SQL for Business Analysis", "Interactive Course", "SQLBolt", "https://sqlbolt.com/", 8, "Query sales, retention, and funnel metrics directly from databases.", "SQL"),
            ("intermediate", "Power BI Business Reporting Path", "Course", "Microsoft Learn", "https://learn.microsoft.com/en-us/training/powerplatform/power-bi/", 14, "Transform spreadsheets into interactive executive KPI reports.", "Power BI"),
            ("advanced", "Business Analysis Body of Knowledge Overview", "Guide", "IIBA", "https://www.iiba.org/", 10, "Structure stakeholder interviews, BPMN diagrams, and gap analyses.", "Requirement Analysis"),
            ("advanced", "Storytelling with Data Guides", "Articles", "Storytelling with Data", "https://www.storytellingwithdata.com/blog", 8, "Present recommendations visually so leadership takes immediate action.", "Data Visualization"),
        ],
    },
]


def seed_database():
    db = SessionLocal()
    try:
        # 1. Seed Admin User
        admin = db.query(User).filter(User.email == Config.ADMIN_EMAIL).first()
        if not admin:
            admin = User(
                full_name=Config.ADMIN_NAME,
                email=Config.ADMIN_EMAIL,
                password_hash=hash_password(Config.ADMIN_PASSWORD),
                role="admin",
                is_active=True,
            )
            db.add(admin)
            db.flush()

        # 2. Seed Skills
        skill_by_name = {}
        for name, category, desc in SKILLS_SEED:
            skill = db.query(Skill).filter(Skill.name == name).first()
            if not skill:
                skill = Skill(name=name, category=category, description=desc)
                db.add(skill)
                db.flush()
            skill_by_name[name] = skill

        # 3. Seed Careers, Requirements, and Learning Resources
        career_by_name = {}
        for c_data in CAREERS_SEED:
            career = db.query(CareerCategory).filter(CareerCategory.name == c_data["name"]).first()
            if not career:
                career = CareerCategory(
                    name=c_data["name"],
                    domain=c_data["domain"],
                    description=c_data["description"],
                    avg_salary_lpa=c_data["avg_salary_lpa"],
                    avg_salary_usd=c_data["avg_salary_usd"],
                    growth_rate=c_data["growth_rate"],
                    demand_level=c_data["demand_level"],
                    min_academic_percentage=c_data["min_academic_percentage"],
                    education_paths=json.dumps(c_data["education_paths"]),
                    interest_keywords=json.dumps(c_data["interest_keywords"]),
                    key_responsibilities=json.dumps(c_data["key_responsibilities"]),
                    recommended_languages=json.dumps(c_data["recommended_languages"]),
                    recommended_frameworks=json.dumps(c_data["recommended_frameworks"]),
                    work_style=c_data["work_style"],
                )
                db.add(career)
                db.flush()

                for sk_name, req_lvl, weight, is_core in c_data["requirements"]:
                    sk = skill_by_name.get(sk_name)
                    if sk:
                        db.add(
                            CareerRequirement(
                                career_id=career.id,
                                skill_id=sk.id,
                                required_level=req_lvl,
                                importance_weight=weight,
                                is_core=is_core,
                            )
                        )

                for idx, res in enumerate(c_data["resources"], start=1):
                    stage, title, r_type, provider, url, hours, desc, sk_name = res
                    sk = skill_by_name.get(sk_name)
                    db.add(
                        LearningResource(
                            career_id=career.id,
                            skill_id=sk.id if sk else None,
                            title=title,
                            stage=stage,
                            resource_type=r_type,
                            provider=provider,
                            url=url,
                            duration_hours=hours,
                            description=desc,
                            sort_order=idx,
                        )
                    )
            career_by_name[c_data["name"]] = career

        db.commit()

        # 4. Seed realistic demo students (only if no students exist yet)
        existing_students = db.query(User).filter(User.role == "student").count()
        if existing_students == 0:
            from ml_model.recommender import get_recommender

            demo_students = [
                {
                    "full_name": "Aarav Sharma",
                    "email": "aarav.sharma@student.edu",
                    "password": "Student@123",
                    "phone": "+91 9876543210",
                    "dob": date(2004, 5, 14),
                    "education": "BCA",
                    "college": "National Institute of Computer Studies",
                    "department": "Computer Applications",
                    "grad_year": 2026,
                    "pct": 84.5,
                    "soft_skills": ["Problem Solving", "Teamwork", "Communication", "Time Management"],
                    "interests": ["Programming", "Problem Solving", "Python", "Data Analysis"],
                    "bio": "Final-year BCA student passionate about Python backend development and data-driven applications.",
                    "skills": [
                        ("Python", "intermediate"),
                        ("HTML", "intermediate"),
                        ("SQL", "intermediate"),
                        ("Flask", "beginner"),
                        ("Git", "beginner"),
                    ],
                    "assessment": {
                        "ti": 88.0, "prog": 85.0, "log": 82.0, "ps": 86.0, "comm": 76.0,
                        "domains": ["Software Development", "Data Science"],
                        "work_pref": "Coding & Building Systems",
                    },
                    "completed_count": 2,
                },
                {
                    "full_name": "Priya Nair",
                    "email": "priya.nair@student.edu",
                    "password": "Student@123",
                    "phone": "+91 9812345678",
                    "dob": date(2003, 11, 22),
                    "education": "BTech CS",
                    "college": "St. Joseph College of Engineering",
                    "department": "Computer Science & Engineering",
                    "grad_year": 2026,
                    "pct": 89.2,
                    "soft_skills": ["Analytical Thinking", "Presentation", "Leadership", "Research"],
                    "interests": ["Machine Learning", "Artificial Intelligence", "Data Science", "Statistics"],
                    "bio": "Aspiring ML Engineer exploring deep learning, NLP, and real-world predictive modeling.",
                    "skills": [
                        ("Python", "advanced"),
                        ("Pandas", "intermediate"),
                        ("NumPy", "intermediate"),
                        ("Scikit-learn", "intermediate"),
                        ("Statistics", "intermediate"),
                        ("SQL", "beginner"),
                    ],
                    "assessment": {
                        "ti": 94.0, "prog": 86.0, "log": 92.0, "ps": 90.0, "comm": 82.0,
                        "domains": ["Artificial Intelligence", "Machine Learning", "Data Science"],
                        "work_pref": "Analyzing Data & Insights",
                    },
                    "completed_count": 3,
                },
                {
                    "full_name": "Rohan Verma",
                    "email": "rohan.verma@student.edu",
                    "password": "Student@123",
                    "phone": "+91 9988776655",
                    "dob": date(2004, 2, 9),
                    "education": "BSc CS",
                    "college": "Metro University of Technology",
                    "department": "Computer Science",
                    "grad_year": 2027,
                    "pct": 76.8,
                    "soft_skills": ["Creativity", "Empathy", "Communication", "Adaptability"],
                    "interests": ["Web Development", "UI/UX", "Design", "Frontend"],
                    "bio": "Creative computer science student focused on intuitive web interfaces and modern React apps.",
                    "skills": [
                        ("HTML", "advanced"),
                        ("CSS", "advanced"),
                        ("JavaScript", "intermediate"),
                        ("React", "intermediate"),
                        ("Figma", "intermediate"),
                        ("UI Design", "beginner"),
                    ],
                    "assessment": {
                        "ti": 79.0, "prog": 72.0, "log": 74.0, "ps": 78.0, "comm": 88.0,
                        "domains": ["Web Development", "UI/UX Design"],
                        "work_pref": "Creative & Visual Design",
                    },
                    "completed_count": 1,
                },
            ]

            all_skills = db.query(Skill).all()
            all_careers = db.query(CareerCategory).all()
            recommender = get_recommender()

            for sd in demo_students:
                u = User(
                    full_name=sd["full_name"],
                    email=sd["email"],
                    password_hash=hash_password(sd["password"]),
                    role="student",
                    is_active=True,
                )
                db.add(u)
                db.flush()

                prof = StudentProfile(
                    user_id=u.id,
                    phone=sd["phone"],
                    date_of_birth=sd["dob"],
                    education_qualification=sd["education"],
                    college_name=sd["college"],
                    department=sd["department"],
                    graduation_year=sd["grad_year"],
                    academic_percentage=sd["pct"],
                    soft_skills=json.dumps(sd["soft_skills"]),
                    career_interests=json.dumps(sd["interests"]),
                    bio=sd["bio"],
                )
                db.add(prof)
                db.flush()

                for sk_name, lvl in sd["skills"]:
                    sk = skill_by_name.get(sk_name)
                    if sk:
                        db.add(
                            StudentSkill(
                                student_id=prof.id, skill_id=sk.id, proficiency_level=lvl
                            )
                        )
                db.flush()
                db.refresh(prof)
                prof.profile_completion = prof.calculate_completion()

                a_info = sd["assessment"]
                overall = round(
                    (a_info["ti"] + a_info["prog"] + a_info["log"] + a_info["ps"] + a_info["comm"]) / 5.0,
                    1,
                )
                assessment = Assessment(
                    student_id=prof.id,
                    technical_interest_score=a_info["ti"],
                    programming_score=a_info["prog"],
                    logical_reasoning_score=a_info["log"],
                    problem_solving_score=a_info["ps"],
                    communication_score=a_info["comm"],
                    preferred_domains=json.dumps(a_info["domains"]),
                    work_preference=a_info["work_pref"],
                    overall_score=overall,
                )
                db.add(assessment)
                db.flush()

                # Generate REAL ML recommendations for seeded demo student when model is loaded
                if recommender.loaded:
                    recs = recommender.recommend(prof, assessment, all_careers, all_skills, top_n=5)
                else:
                    recs = []
                for r in recs:
                    db.add(
                        CareerRecommendation(
                            student_id=prof.id,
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
                    )

                # Seed sample learning progress on top recommended career
                if recs:
                    top_career_id = recs[0]["career_id"]
                    resources = (
                        db.query(LearningResource)
                        .filter(LearningResource.career_id == top_career_id)
                        .order_by(LearningResource.sort_order)
                        .all()
                    )
                    for idx, res in enumerate(resources):
                        if idx < sd["completed_count"]:
                            db.add(
                                LearningProgress(
                                    student_id=prof.id,
                                    resource_id=res.id,
                                    status="completed",
                                    completed_at=datetime.now(timezone.utc),
                                )
                            )
                        elif idx == sd["completed_count"]:
                            db.add(
                                LearningProgress(
                                    student_id=prof.id,
                                    resource_id=res.id,
                                    status="in_progress",
                                )
                            )

            db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
