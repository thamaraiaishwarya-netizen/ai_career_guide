import os
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from services.feature_config import (
    FEATURE_COLUMNS,
    CAREER_LABELS,
    DOMAIN_TO_FEATURE,
)

# Realistic archetype profiles for each career:
# (primary_domain, secondary_domain, work_pref, score_means, skill_means)
CAREER_PROFILES = {
    "Python Developer": {
        "domains": ["Software Development", "Web Development"],
        "work_pref": "coding",
        "academic": (74, 10),
        "edu_probs": [0.05, 0.35, 0.40, 0.20],
        "scores": {"ti": 84, "prog": 86, "log": 80, "ps": 82, "comm": 68},
        "skills": {
            "skill_python": 88, "skill_backend": 76, "skill_sql_db": 72,
            "skill_dsa": 74, "skill_web": 48, "skill_testing": 45,
            "skill_data_science": 36, "skill_ai_ml": 28, "skill_cloud_devops": 36,
            "skill_security": 20, "skill_uiux": 18, "skill_frontend": 38, "skill_business_bi": 25,
        },
    },
    "Full Stack Developer": {
        "domains": ["Web Development", "Software Development"],
        "work_pref": "coding",
        "academic": (75, 10),
        "edu_probs": [0.04, 0.28, 0.46, 0.22],
        "scores": {"ti": 86, "prog": 84, "log": 78, "ps": 80, "comm": 74},
        "skills": {
            "skill_web": 90, "skill_frontend": 86, "skill_backend": 84,
            "skill_sql_db": 74, "skill_python": 48, "skill_dsa": 64,
            "skill_cloud_devops": 46, "skill_testing": 42, "skill_uiux": 48,
            "skill_data_science": 22, "skill_ai_ml": 18, "skill_security": 26, "skill_business_bi": 24,
        },
    },
    "Web Developer": {
        "domains": ["Web Development"],
        "work_pref": "coding",
        "academic": (70, 11),
        "edu_probs": [0.10, 0.42, 0.34, 0.14],
        "scores": {"ti": 78, "prog": 74, "log": 70, "ps": 72, "comm": 72},
        "skills": {
            "skill_web": 86, "skill_frontend": 88, "skill_uiux": 58,
            "skill_sql_db": 52, "skill_backend": 52, "skill_python": 34,
            "skill_dsa": 46, "skill_testing": 34, "skill_cloud_devops": 24,
            "skill_data_science": 15, "skill_ai_ml": 12, "skill_security": 18, "skill_business_bi": 20,
        },
    },
    "Backend Developer": {
        "domains": ["Software Development"],
        "work_pref": "coding",
        "academic": (77, 10),
        "edu_probs": [0.04, 0.22, 0.50, 0.24],
        "scores": {"ti": 86, "prog": 88, "log": 84, "ps": 85, "comm": 66},
        "skills": {
            "skill_backend": 90, "skill_sql_db": 84, "skill_dsa": 82,
            "skill_python": 68, "skill_cloud_devops": 60, "skill_testing": 48,
            "skill_web": 42, "skill_security": 40, "skill_frontend": 24,
            "skill_data_science": 22, "skill_ai_ml": 18, "skill_uiux": 12, "skill_business_bi": 20,
        },
    },
    "Software Tester": {
        "domains": ["Software Development"],
        "work_pref": "analytical",
        "academic": (68, 10),
        "edu_probs": [0.12, 0.44, 0.30, 0.14],
        "scores": {"ti": 70, "prog": 64, "log": 78, "ps": 76, "comm": 78},
        "skills": {
            "skill_testing": 90, "skill_sql_db": 56, "skill_python": 44,
            "skill_web": 46, "skill_backend": 34, "skill_dsa": 40,
            "skill_cloud_devops": 28, "skill_security": 32, "skill_business_bi": 38,
            "skill_frontend": 32, "skill_data_science": 18, "skill_ai_ml": 12, "skill_uiux": 24,
        },
    },
    "Data Analyst": {
        "domains": ["Data Science", "Business Analytics"],
        "work_pref": "analytical",
        "academic": (76, 10),
        "edu_probs": [0.05, 0.34, 0.36, 0.25],
        "scores": {"ti": 78, "prog": 68, "log": 84, "ps": 80, "comm": 82},
        "skills": {
            "skill_data_science": 86, "skill_sql_db": 84, "skill_business_bi": 82,
            "skill_python": 66, "skill_ai_ml": 32, "skill_backend": 26,
            "skill_dsa": 38, "skill_web": 22, "skill_cloud_devops": 24,
            "skill_security": 14, "skill_uiux": 26, "skill_frontend": 18, "skill_testing": 22,
        },
    },
    "Data Scientist": {
        "domains": ["Data Science", "Machine Learning"],
        "work_pref": "analytical",
        "academic": (84, 8),
        "edu_probs": [0.02, 0.14, 0.42, 0.42],
        "scores": {"ti": 88, "prog": 82, "log": 90, "ps": 88, "comm": 78},
        "skills": {
            "skill_data_science": 92, "skill_ai_ml": 84, "skill_python": 88,
            "skill_sql_db": 74, "skill_business_bi": 58, "skill_dsa": 64,
            "skill_cloud_devops": 42, "skill_backend": 40, "skill_web": 20,
            "skill_security": 14, "skill_uiux": 18, "skill_frontend": 14, "skill_testing": 18,
        },
    },
    "AI Engineer": {
        "domains": ["Artificial Intelligence", "Machine Learning"],
        "work_pref": "coding",
        "academic": (86, 8),
        "edu_probs": [0.02, 0.12, 0.44, 0.42],
        "scores": {"ti": 92, "prog": 88, "log": 91, "ps": 90, "comm": 72},
        "skills": {
            "skill_ai_ml": 94, "skill_python": 92, "skill_data_science": 78,
            "skill_dsa": 76, "skill_backend": 64, "skill_cloud_devops": 54,
            "skill_sql_db": 52, "skill_web": 26, "skill_security": 22,
            "skill_uiux": 14, "skill_frontend": 16, "skill_testing": 26, "skill_business_bi": 24,
        },
    },
    "Machine Learning Engineer": {
        "domains": ["Machine Learning", "Artificial Intelligence"],
        "work_pref": "analytical",
        "academic": (85, 8),
        "edu_probs": [0.02, 0.14, 0.44, 0.40],
        "scores": {"ti": 90, "prog": 86, "log": 90, "ps": 88, "comm": 70},
        "skills": {
            "skill_ai_ml": 92, "skill_python": 90, "skill_data_science": 84,
            "skill_dsa": 78, "skill_cloud_devops": 62, "skill_sql_db": 60,
            "skill_backend": 58, "skill_testing": 32, "skill_web": 20,
            "skill_security": 18, "skill_uiux": 12, "skill_frontend": 14, "skill_business_bi": 26,
        },
    },
    "Cybersecurity Analyst": {
        "domains": ["Cybersecurity"],
        "work_pref": "security",
        "academic": (75, 10),
        "edu_probs": [0.06, 0.24, 0.46, 0.24],
        "scores": {"ti": 84, "prog": 72, "log": 86, "ps": 86, "comm": 74},
        "skills": {
            "skill_security": 94, "skill_cloud_devops": 64, "skill_python": 56,
            "skill_backend": 46, "skill_sql_db": 46, "skill_testing": 44,
            "skill_dsa": 46, "skill_web": 34, "skill_data_science": 24,
            "skill_ai_ml": 18, "skill_uiux": 12, "skill_frontend": 16, "skill_business_bi": 22,
        },
    },
    "Cloud Engineer": {
        "domains": ["Cloud Computing"],
        "work_pref": "coding",
        "academic": (76, 9),
        "edu_probs": [0.04, 0.20, 0.50, 0.26],
        "scores": {"ti": 84, "prog": 74, "log": 82, "ps": 84, "comm": 72},
        "skills": {
            "skill_cloud_devops": 94, "skill_security": 58, "skill_backend": 62,
            "skill_python": 58, "skill_sql_db": 52, "skill_testing": 38,
            "skill_dsa": 48, "skill_web": 32, "skill_data_science": 22,
            "skill_ai_ml": 18, "skill_uiux": 10, "skill_frontend": 16, "skill_business_bi": 24,
        },
    },
    "DevOps Engineer": {
        "domains": ["Cloud Computing", "Software Development"],
        "work_pref": "coding",
        "academic": (75, 9),
        "edu_probs": [0.04, 0.20, 0.52, 0.24],
        "scores": {"ti": 84, "prog": 78, "log": 82, "ps": 86, "comm": 74},
        "skills": {
            "skill_cloud_devops": 94, "skill_backend": 68, "skill_testing": 62,
            "skill_python": 64, "skill_security": 56, "skill_dsa": 52,
            "skill_sql_db": 48, "skill_web": 36, "skill_data_science": 18,
            "skill_ai_ml": 14, "skill_uiux": 10, "skill_frontend": 18, "skill_business_bi": 20,
        },
    },
    "UI/UX Designer": {
        "domains": ["UI/UX Design", "Web Development"],
        "work_pref": "creative",
        "academic": (72, 11),
        "edu_probs": [0.10, 0.36, 0.32, 0.22],
        "scores": {"ti": 72, "prog": 48, "log": 68, "ps": 76, "comm": 88},
        "skills": {
            "skill_uiux": 94, "skill_frontend": 68, "skill_web": 62,
            "skill_business_bi": 38, "skill_testing": 26, "skill_python": 14,
            "skill_backend": 14, "skill_sql_db": 18, "skill_data_science": 20,
            "skill_ai_ml": 12, "skill_cloud_devops": 12, "skill_security": 10, "skill_dsa": 18,
        },
    },
    "Business Analyst": {
        "domains": ["Business Analytics", "Data Science"],
        "work_pref": "management",
        "academic": (74, 10),
        "edu_probs": [0.04, 0.30, 0.30, 0.36],
        "scores": {"ti": 66, "prog": 50, "log": 78, "ps": 82, "comm": 92},
        "skills": {
            "skill_business_bi": 92, "skill_data_science": 72, "skill_sql_db": 70,
            "skill_uiux": 38, "skill_testing": 38, "skill_python": 34,
            "skill_web": 22, "skill_backend": 18, "skill_dsa": 22,
            "skill_ai_ml": 20, "skill_cloud_devops": 18, "skill_security": 14, "skill_frontend": 18,
        },
    },
}


def generate_dataset(rows_per_career: int = 125, seed: int = 42, output_path: str = None):
    rng = np.random.default_rng(seed)
    records = []

    work_pref_keys = ["coding", "analytical", "creative", "security", "management"]
    all_domain_feats = list(DOMAIN_TO_FEATURE.values())

    for career in CAREER_LABELS:
        profile = CAREER_PROFILES[career]
        primary_domains = [DOMAIN_TO_FEATURE[d] for d in profile["domains"]]

        for _ in range(rows_per_career):
            row = {}
            row["academic_percentage"] = float(
                np.clip(rng.normal(profile["academic"][0], profile["academic"][1]), 48, 99)
            )
            row["education_level"] = int(rng.choice([1, 2, 3, 4], p=profile["edu_probs"]))

            # Scores with natural variance
            row["technical_interest_score"] = float(
                np.clip(rng.normal(profile["scores"]["ti"], 11), 25, 100)
            )
            row["programming_score"] = float(
                np.clip(rng.normal(profile["scores"]["prog"], 12), 20, 100)
            )
            row["logical_reasoning_score"] = float(
                np.clip(rng.normal(profile["scores"]["log"], 11), 25, 100)
            )
            row["problem_solving_score"] = float(
                np.clip(rng.normal(profile["scores"]["ps"], 11), 25, 100)
            )
            row["communication_score"] = float(
                np.clip(rng.normal(profile["scores"]["comm"], 11), 25, 100)
            )

            # Domain flags with realistic cross-domain curiosity
            for df_col in all_domain_feats:
                if df_col == primary_domains[0]:
                    row[df_col] = int(rng.random() < 0.88)
                elif df_col in primary_domains:
                    row[df_col] = int(rng.random() < 0.62)
                else:
                    row[df_col] = int(rng.random() < 0.14)

            # Ensure at least one domain is active
            if sum(row[c] for c in all_domain_feats) == 0:
                row[primary_domains[0]] = 1

            # Skill group strengths (0-100) with overlap noise
            for skill_col, mean_val in profile["skills"].items():
                val = rng.normal(mean_val, 15)
                row[skill_col] = float(np.clip(round(val, 1), 0, 100))

            # Work preference one-hot with slight exploration noise
            pref = profile["work_pref"]
            if rng.random() < 0.16:
                pref = rng.choice(work_pref_keys)
            for wp in work_pref_keys:
                row[f"work_pref_{wp}"] = 1 if wp == pref else 0

            row["career"] = career
            records.append(row)

    df = pd.DataFrame(records)
    # Shuffle deterministically
    df = df.sample(frac=1.0, random_state=seed).reset_index(drop=True)

    ordered_cols = FEATURE_COLUMNS + ["career"]
    df = df[ordered_cols]

    if output_path is None:
        output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "career_dataset.csv")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Generated dataset: {output_path} with {len(df)} rows across {df['career'].nunique()} careers.")
    return df


if __name__ == "__main__":
    generate_dataset()
