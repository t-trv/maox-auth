-- Xác minh email và đặt lại mật khẩu bằng OTP 6 số.
-- email_unverified chỉ bật khi tự đăng ký (chờ xác minh, chưa đăng nhập được); tài khoản cũ và tài khoản do admin/service tạo mặc định false.
ALTER TABLE users ADD COLUMN email_unverified boolean NOT NULL DEFAULT false;

CREATE TABLE email_otps (
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    purpose     text NOT NULL CHECK (purpose IN ('verify', 'reset')),
    code_hash   text NOT NULL,                  -- crypt(mã, salt), không lưu mã gốc
    attempts    integer NOT NULL DEFAULT 0,     -- số lần nhập sai
    expires_at  timestamptz NOT NULL,
    used_at     timestamptz,                    -- đã dùng hoặc đã bị thay bằng mã mới
    created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX email_otps_user_idx ON email_otps (user_id, purpose, created_at DESC);
