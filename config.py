import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("FLASK_SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError("FLASK_SECRET_KEY is missing")

IS_PRODUCTION = os.getenv("FLASK_ENV") == "production"

if IS_PRODUCTION:
    required_vars = [
        "DB_HOST",
        "DB_USER",
        "DB_PASSWORD",
        "DB_NAME"
    ]

    missing = [
        key for key in required_vars
        if not os.getenv(key)
    ]

    if missing:
        raise RuntimeError(
            f"Missing production environment variables: {', '.join(missing)}"
        )

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "petrovision"),
}

if os.getenv("DB_SSL_CA"):
    DB_CONFIG.update({
        "ssl_ca": os.getenv("DB_SSL_CA"),
        "ssl_verify_cert": True,
        "ssl_verify_identity": True
    })

EIA_API_KEY = os.getenv("EIA_API_KEY")