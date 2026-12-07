#!/bin/sh
# Chạy API cho test e2e: tạo lại CSDL maox_e2e trên Postgres test (mặc định cổng 5436, profile pg-test).
# Không cấu hình Resend nên mail chỉ ghi ra log; test đọc mã OTP từ file log đó.
set -e
cd "$(dirname "$0")/../../api"
ADMIN="${E2E_ADMIN_URL:-postgresql://maox:maox@localhost:5436/postgres}"
.venv/bin/python -c "import psycopg, sys
with psycopg.connect(sys.argv[1], autocommit=True) as c:
    c.execute('DROP DATABASE IF EXISTS maox_e2e WITH (FORCE)')
    c.execute('CREATE DATABASE maox_e2e')" "$ADMIN"
export API_DATABASE_URL="${ADMIN%/*}/maox_e2e" API_JWT_KEY_DIR="$(mktemp -d)" API_RESEND_API_KEY= API_MAIL_FROM= \
  API_OTP_RESEND_SECONDS=0 API_LOGIN_MAX_FAIL_PER_HOUR=0 API_IP_MAX_PER_HOUR=0
mkdir -p "$(dirname "$E2E_API_LOG")"
exec .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port "$E2E_API_PORT" > "$E2E_API_LOG" 2>&1
