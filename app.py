import os
import sys
import threading
from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
from sqlalchemy import text

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from config import Config
from models import init_db, SessionLocal, engine
from services.seed_data import seed_database
from ml_model.recommender import get_recommender
from routes.auth_routes import auth_bp
from routes.student_routes import student_bp
from routes.career_routes import career_bp
from routes.admin_routes import admin_bp

_db_init_lock = threading.Lock()
_db_initialized = False


def ensure_db_ready():
    """Initialize tables and initial seed data once per app instance."""
    global _db_initialized
    if _db_initialized or engine is None or not Config.DB_AUTO_INIT:
        return
    with _db_init_lock:
        if _db_initialized:
            return
        init_db()
        seed_database()
        _db_initialized = True


def create_app():
    public_dir = Config.PUBLIC_DIR
    flask_app = Flask(__name__, static_folder=public_dir, static_url_path="")
    flask_app.config.from_object(Config)

    # Enable CORS only for configured dev/external origins on /api/*
    if Config.CORS_ORIGINS:
        CORS(
            flask_app,
            resources={r"/api/*": {"origins": Config.CORS_ORIGINS}},
            supports_credentials=False,
            allow_headers=["Content-Type", "Authorization"],
            methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        )

    flask_app.register_blueprint(auth_bp)
    flask_app.register_blueprint(student_bp)
    flask_app.register_blueprint(career_bp)
    flask_app.register_blueprint(admin_bp)

    @flask_app.before_request
    def _lazy_init_for_api():
        if request.path.startswith("/api/") and request.path != "/api/health":
            if engine is None:
                return (
                    jsonify(
                        {
                            "error": "Database is not configured. Set DATABASE_URL to your hosted MySQL connection string."
                        }
                    ),
                    503,
                )
            try:
                ensure_db_ready()
            except Exception as exc:
                return (
                    jsonify(
                        {
                            "error": f"Database connection failed during initialization. Verify DATABASE_URL and firewall/SSL settings. ({type(exc).__name__})"
                        }
                    ),
                    503,
                )

    @flask_app.route("/api/health", methods=["GET"])
    def health():
        db_ok = False
        db_error = ""
        db_engine = (
            Config.SQLALCHEMY_DATABASE_URI.split("://")[0]
            if Config.SQLALCHEMY_DATABASE_URI
            else "unconfigured"
        )
        if engine is not None:
            try:
                with engine.connect() as conn:
                    conn.execute(text("SELECT 1"))
                db_ok = True
            except Exception as exc:
                db_error = str(exc)
        else:
            db_error = "DATABASE_URL is not configured."

        recommender = get_recommender()
        status_code = 200 if db_ok else 503
        payload = {
            "status": "ok" if db_ok else "degraded",
            "service": "AI-Based Career Guidance System API",
            "environment": "vercel" if Config.IS_VERCEL else "local",
            "database_engine": db_engine,
            "database_connected": db_ok,
            "ml_model_loaded": recommender.loaded,
            "ml_model_accuracy": recommender.metrics.get("random_forest", {}).get("accuracy"),
        }
        if db_error:
            payload["database_error"] = db_error
        if recommender.load_error:
            payload["ml_model_error"] = recommender.load_error
        return jsonify(payload), status_code

    @flask_app.route("/api/<path:_subpath>")
    def api_not_found(_subpath):
        return jsonify({"error": "Requested API endpoint not found."}), 404

    # Serve built React frontend from public/ with SPA fallback for React Router
    @flask_app.route("/", defaults={"path": ""})
    @flask_app.route("/<path:path>")
    def serve_frontend(path):
        if path.startswith("api/"):
            return jsonify({"error": "Requested API endpoint not found."}), 404

        if path:
            candidate = os.path.join(public_dir, path)
            if os.path.isfile(candidate):
                return send_from_directory(public_dir, path)

        index_file = os.path.join(public_dir, "index.html")
        if os.path.isfile(index_file):
            return send_from_directory(public_dir, "index.html")

        return (
            jsonify(
                {
                    "message": "AI-Based Career Guidance System API is running.",
                    "hint": "Run `npm run build` to build the React frontend into public/.",
                }
            ),
            200,
        )

    @flask_app.errorhandler(404)
    def not_found(_err):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Requested API endpoint not found."}), 404
        index_file = os.path.join(public_dir, "index.html")
        if os.path.isfile(index_file):
            return send_from_directory(public_dir, "index.html")
        return jsonify({"error": "Resource not found."}), 404

    @flask_app.errorhandler(405)
    def method_not_allowed(_err):
        return jsonify({"error": "HTTP method not allowed for this endpoint."}), 405

    @flask_app.errorhandler(500)
    def server_error(_err):
        return jsonify({"error": "An internal server error occurred."}), 500

    @flask_app.teardown_appcontext
    def remove_session(_exc=None):
        SessionLocal.remove()

    # Load ML model once per application instance (safe even if file is missing)
    get_recommender()

    # Initialize local database eagerly when not running on Vercel build/serverless import
    if not Config.IS_VERCEL and engine is not None and Config.DB_AUTO_INIT:
        try:
            ensure_db_ready()
        except Exception as exc:
            print(f"[WARN] Database initialization deferred: {exc}")

    return flask_app


# Exported Flask application instance for Vercel Python Runtime
app = create_app()


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    print(f"Starting AI Career Guidance System at http://127.0.0.1:{port} ...")
    app.run(host="127.0.0.1", port=port, debug=debug)
