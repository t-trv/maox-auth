-- Chế độ đăng ký theo app, vai trò mặc định, lời mời đăng ký (app_invitations) và bộ đếm giới hạn thử.
-- Chỉ THÊM: app hiện có giữ hành vi cũ (signup_mode = 'public', không vai trò mặc định).
ALTER TABLE apps ADD COLUMN signup_mode text NOT NULL DEFAULT 'public' CHECK (signup_mode IN ('public', 'invite', 'closed'));
ALTER TABLE apps ADD COLUMN default_role_id uuid REFERENCES roles(id) ON DELETE SET NULL;  -- vai trò toàn app cho người tự đăng ký (chế độ public)

-- Lời mời đăng ký: email này được phép tạo tài khoản và nhận vai trò toàn app khi xác minh email.
-- Khác bảng `invitations` (lời mời vào một tài nguyên trong cây, cần entity_id).
CREATE TABLE app_invitations (
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    app_id      uuid NOT NULL REFERENCES apps(id) ON DELETE CASCADE,
    email       text NOT NULL,
    role_id     uuid NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
    expires_at  timestamptz NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX app_invitations_uq ON app_invitations (app_id, lower(email));

-- Bộ đếm giới hạn thử theo giờ: kind = login_fail | signup | forgot; key = "email|ip" hoặc "ip" (kèm mã app).
CREATE TABLE rate_events (
    id          bigserial PRIMARY KEY,
    kind        text NOT NULL,
    key         text NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX rate_events_idx ON rate_events (kind, key, created_at DESC);
