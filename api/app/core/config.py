import os


class Settings:
    database_url = os.getenv("API_DATABASE_URL", "postgresql://maox:maox@localhost:5436/maox")
    jwt_issuer = os.getenv("API_JWT_ISSUER", "maox-auth")
    jwt_key_dir = os.getenv("API_JWT_KEY_DIR", "./.keys")
    # TTL access token mặc định; giữ previous.pem thêm đúng chừng này phút sau khi xoay khoá
    jwt_ttl_minutes = int(os.getenv("API_JWT_TTL_MINUTES", "60"))
    refresh_ttl_days = int(os.getenv("API_REFRESH_TTL_DAYS", "30"))
    refresh_max_days = int(os.getenv("API_REFRESH_MAX_DAYS", "90"))
    refresh_grace_seconds = int(os.getenv("API_REFRESH_GRACE_SECONDS", "30"))
    cors_origins = [o for o in os.getenv("API_CORS_ORIGINS", "http://localhost:5180").split(",") if o]
    core_app_code = "maox_core"
    policy_tz = os.getenv("API_POLICY_TZ", "Asia/Ho_Chi_Minh")


settings = Settings()
