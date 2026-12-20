import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "development-secret-change-me")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "jwt-development-secret-change-me")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_ACCESS_TOKEN_EXPIRES = 3600
    JWT_REFRESH_TOKEN_EXPIRES = 60 * 60 * 24 * 30
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_UPLOAD_BYTES", 10 * 1024 * 1024))
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", os.path.join(os.getcwd(), "uploads", "medical_records"))
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
    _ssl_ca = os.getenv("MYSQL_SSL_CA", "")
    SQLALCHEMY_ENGINE_OPTIONS = {"connect_args": {"ssl": {"ca": _ssl_ca}}} if _ssl_ca else {}

    @staticmethod
    def database_uri():
        explicit_url = os.getenv("DATABASE_URL")
        if explicit_url:
            return explicit_url
        host = os.getenv("DB_HOST", "localhost")
        port = os.getenv("DB_PORT", "3306")
        name = os.getenv("DB_NAME", "smart_health")
        user = quote_plus(os.getenv("DB_USER", "root"))
        password = quote_plus(os.getenv("DB_PASSWORD", ""))
        return f"mysql+pymysql://{user}:{password}@{host}:{port}/{name}?charset=utf8mb4"


class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    JWT_SECRET_KEY = "test-jwt-secret-key-at-least-32-bytes"
    SECRET_KEY = "test-secret"
