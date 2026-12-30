import os
import ssl
from urllib.parse import quote_plus, urlparse, parse_qs, urlencode, urlunparse
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

IS_VERCEL = os.getenv("VERCEL") == "1" or bool(os.getenv("VERCEL_ENV"))

# Query params emitted by hosted MySQL providers (Aiven, TiDB, Railway, PlanetScale)
# that PyMySQL rejects if left directly in the URL query string.
_SSL_QUERY_KEYS = {"ssl-mode", "sslmode", "ssl_mode", "tls"}


def parse_database_config(raw_url: str):
    """
    Normalize DATABASE_URL for SQLAlchemy + PyMySQL and extract SSL connect_args
    when hosted MySQL providers include ssl-mode / sslmode / tls query flags.
    Returns (sqlalchemy_uri, connect_args).
    """
    cleaned = raw_url.strip()
    if cleaned.startswith("mysql://"):
        cleaned = "mysql+pymysql://" + cleaned[len("mysql://"):]

    connect_args = {}
    if cleaned.startswith("sqlite"):
        connect_args["check_same_thread"] = False
        return cleaned, connect_args

    parsed = urlparse(cleaned)
    query_params = parse_qs(parsed.query, keep_blank_values=True)
    ssl_required = False

    for key in list(query_params.keys()):
        if key.lower() in _SSL_QUERY_KEYS:
            val = (query_params[key][0] or "").strip().lower()
            if val in ("required", "require", "true", "1", "verify_ca", "verify_full", "preferred"):
                ssl_required = True
            query_params.pop(key, None)

    if ssl_required:
        connect_args["ssl"] = ssl.create_default_context()

    new_query = urlencode(query_params, doseq=True)
    normalized = urlunparse(parsed._replace(query=new_query))
    return normalized, connect_args


def normalize_database_url(url: str) -> str:
    """Ensure SQLAlchemy uses PyMySQL driver for mysql:// URLs."""
    uri, _ = parse_database_config(url)
    return uri


def build_database_uri() -> str:
    uri, _ = build_database_settings()
    return uri


def build_database_settings():
    """Return (SQLALCHEMY_DATABASE_URI, connect_args)."""
    # 1. Explicit DATABASE_URL (recommended for hosted MySQL on Vercel & production)
    explicit_url = os.getenv("DATABASE_URL", "").strip()
    if explicit_url:
        uri, connect_args = parse_database_config(explicit_url)
        if IS_VERCEL and uri.startswith("sqlite"):
            raise RuntimeError(
                "SQLite cannot be used as persistent storage on Vercel. "
                "Set DATABASE_URL to a hosted MySQL connection string."
            )
        return uri, connect_args

    # 2. Explicit DB_* variables
    db_type = os.getenv("DB_TYPE", "").strip().lower()
    if db_type == "sqlite":
        if IS_VERCEL:
            raise RuntimeError(
                "SQLite is not allowed on Vercel production. "
                "Configure DATABASE_URL with your hosted MySQL database."
            )
        sqlite_path = os.getenv(
            "SQLITE_PATH", os.path.join(BASE_DIR, "ai_career_guidance.db")
        )
        return f"sqlite:///{sqlite_path}", {"check_same_thread": False}

    # If MySQL credentials are provided via DB_HOST / DB_PASSWORD
    if os.getenv("DB_PASSWORD") or db_type == "mysql":
        user = os.getenv("DB_USER", "root")
        password = quote_plus(os.getenv("DB_PASSWORD", ""))
        host = os.getenv("DB_HOST", "localhost")
        port = os.getenv("DB_PORT", "3306")
        db_name = os.getenv("DB_NAME", "ai_career_guidance")
        return f"mysql+pymysql://{user}:{password}@{host}:{port}/{db_name}?charset=utf8mb4", {}

    # 3. Local zero-config fallback (ONLY when not on Vercel)
    if not IS_VERCEL:
        sqlite_path = os.path.join(BASE_DIR, "ai_career_guidance.db")
        return f"sqlite:///{sqlite_path}", {"check_same_thread": False}

    # On Vercel without DATABASE_URL, leave empty so /api/health reports cleanly
    return "", {}


_DB_URI, _DB_CONNECT_ARGS = build_database_settings()


class Config:
    BASE_DIR = BASE_DIR
    IS_VERCEL = IS_VERCEL
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-in-production-9f8e7d6c")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-jwt-secret-change-in-production-3a2b1c")
    JWT_EXPIRES_HOURS = int(os.getenv("JWT_EXPIRES_HOURS", "24"))
    SQLALCHEMY_DATABASE_URI = _DB_URI
    SQLALCHEMY_CONNECT_ARGS = _DB_CONNECT_ARGS
    DB_AUTO_INIT = os.getenv("DB_AUTO_INIT", "true").strip().lower() in ("true", "1", "yes")
    # CORS only needed when running Vite dev server on a different origin
    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if origin.strip()
    ]
    DATASET_PATH = os.path.join(BASE_DIR, "dataset", "career_dataset.csv")
    ML_MODEL_DIR = os.path.join(BASE_DIR, "ml_model")
    ML_MODEL_PATH = os.path.join(ML_MODEL_DIR, "career_model.joblib")
    PUBLIC_DIR = os.path.join(BASE_DIR, "public")
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@careerguide.ai")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "Admin@12345")
    ADMIN_NAME = os.getenv("ADMIN_NAME", "System Administrator")
