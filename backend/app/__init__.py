from flask import Flask, jsonify
from dotenv import load_dotenv

from .config import Config, DevelopmentConfig, ProductionConfig
from .extensions import cors, db, jwt, migrate


def create_app(config_object=None):
    load_dotenv()
    app = Flask(__name__)
    app.config.from_object(config_object or (ProductionConfig if __import__('os').getenv("FLASK_ENV") == "production" else DevelopmentConfig))
    if __import__('os').getenv("FLASK_ENV") == "production" and (app.config["SECRET_KEY"] == "development-secret-change-me" or app.config["JWT_SECRET_KEY"] == "jwt-development-secret-change-me"):
        raise RuntimeError("Production SECRET_KEY and JWT_SECRET_KEY must be set through environment variables.")
    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        app.config["SQLALCHEMY_DATABASE_URI"] = Config.database_uri()
    if app.config["SQLALCHEMY_DATABASE_URI"].startswith("sqlite"):
        app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {}

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    # Import model metadata before Flask-Migrate discovers it.
    from . import models  # noqa: F401
    from .routes.auth_routes import auth_bp
    from .routes.appointment_routes import appointments_bp
    from .routes.doctor_routes import doctors_bp
    from .routes.patient_routes import patients_bp
    from .routes.medical_record_routes import records_bp
    from .routes.prescription_routes import prescriptions_bp
    from .routes.reminder_routes import reminders_bp
    from .routes.ai_routes import ai_bp
    from .routes.admin_routes import admin_bp
    from .routes.notification_routes import notifications_bp
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(appointments_bp, url_prefix="/api/appointments")
    app.register_blueprint(doctors_bp, url_prefix="/api/doctors")
    app.register_blueprint(patients_bp, url_prefix="/api/patients")
    app.register_blueprint(records_bp, url_prefix="/api/medical-records")
    app.register_blueprint(prescriptions_bp, url_prefix="/api/prescriptions")
    app.register_blueprint(reminders_bp, url_prefix="/api/reminders")
    app.register_blueprint(ai_bp, url_prefix="/api/ai")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(notifications_bp, url_prefix="/api/notifications")

    @app.get("/api/health")
    def health_check():
        return jsonify({"status": "ok"})

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(413)
    def file_too_large(_error):
        return jsonify({"error": {"code": "FILE_TOO_LARGE", "message": "File exceeds the upload size limit.", "details": {}}}), 413

    return app
