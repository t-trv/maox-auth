import os


class Settings:
    database_url = os.getenv("API_DATABASE_URL", "postgresql://maox:maox@localhost:5436/maox")
    jwt_issuer = os.getenv("API_JWT_ISSUER", "maox-auth")
    jwt_key_dir = os.getenv("API_JWT_KEY_DIR", "./.keys")
    # TTL access token mặc định; giữ previous.pem thêm đúng chừng này phút sau khi xoay khoá
    jwt_ttl_minutes = int(os.getenv("API_JWT_TTL_MINUTES", "15"))
    refresh_ttl_days = int(os.getenv("API_REFRESH_TTL_DAYS", "30"))
    refresh_max_days = int(os.getenv("API_REFRESH_MAX_DAYS", "90"))
    refresh_grace_seconds = int(os.getenv("API_REFRESH_GRACE_SECONDS", "30"))
    cors_origins = [o for o in os.getenv("API_CORS_ORIGINS", "http://localhost:5180").split(",") if o]
    core_app_code = "maox_core"
    # OTP email (Resend). Thiếu API key thì chỉ ghi mail ra log (dev).
    resend_api_key = os.getenv("API_RESEND_API_KEY", "")
    mail_from = os.getenv("API_MAIL_FROM", "")
    # Thư mục URL công khai chứa brandname.png (ảnh trong mail phải truy cập được từ Internet)
    mail_assets_url = os.getenv("API_MAIL_ASSETS_URL", "https://auth.maox.io.vn/mail")
    otp_ttl_minutes = int(os.getenv("API_OTP_TTL_MINUTES", "10"))
    otp_max_attempts = int(os.getenv("API_OTP_MAX_ATTEMPTS", "5"))
    otp_resend_seconds = int(os.getenv("API_OTP_RESEND_SECONDS", "60"))
    otp_max_per_hour = int(os.getenv("API_OTP_MAX_PER_HOUR", "3"))  # quên mật khẩu, mỗi email
    otp_verify_max_per_hour = int(os.getenv("API_OTP_VERIFY_MAX_PER_HOUR", "5"))  # gửi lại mã xác minh email, mỗi email
    # Giới hạn theo giờ (đặt 0 = tắt): đăng nhập sai (mỗi cặp email+IP), đăng ký và quên mật khẩu (mỗi IP thật, chỉ khi backend app gửi IP)
    login_max_fail_per_hour = int(os.getenv("API_LOGIN_MAX_FAIL_PER_HOUR", "5"))
    ip_max_per_hour = int(os.getenv("API_IP_MAX_PER_HOUR", "10"))
    invite_ttl_days = 7
    # Nhật ký thao tác cũ hơn số ngày này thì job nền xoá
    audit_retention_days = int(os.getenv("API_AUDIT_RETENTION_DAYS", "30"))
    policy_tz = os.getenv("API_POLICY_TZ", "Asia/Ho_Chi_Minh")
    # Kho ảnh MinIO (ảnh đại diện). Web-core phục vụ ảnh ra ngoài ở /media/<key>.
    minio_endpoint = os.getenv("API_MINIO_ENDPOINT", "localhost:9000")
    minio_access_key = os.getenv("API_MINIO_ACCESS_KEY", "maoxminio")
    minio_secret_key = os.getenv("API_MINIO_SECRET_KEY", "maoxminio-secret")
    minio_bucket = os.getenv("API_MINIO_BUCKET", "maox-auth")
    avatar_max_bytes = 1024 * 1024


settings = Settings()
