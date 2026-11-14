-- Bỏ username; mọi tài khoản đều có email và họ tên (Core là nơi duy nhất kê khai họ tên).
-- Chốt chặn: tài khoản chỉ có username (không email) không thể tự suy ra email. Dừng với thông báo rõ, rollback toàn bộ file này.
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM users WHERE email IS NULL) THEN
        RAISE EXCEPTION 'Còn % tài khoản không có email (chỉ có username). Bổ sung email hoặc xoá chúng rồi chạy lại.',
            (SELECT count(*) FROM users WHERE email IS NULL);
    END IF;
END $$;

-- Tên trống: lấy phần đầu email để không mất tài khoản; người dùng tự sửa lại sau.
UPDATE users SET name = split_part(email, '@', 1) WHERE btrim(name) = '';

DROP INDEX users_username_uq;
ALTER TABLE users DROP CONSTRAINT users_check;
ALTER TABLE users DROP COLUMN username;
ALTER TABLE users ALTER COLUMN email SET NOT NULL;
ALTER TABLE users ALTER COLUMN name DROP DEFAULT;
ALTER TABLE users ADD CONSTRAINT users_name_not_blank CHECK (btrim(name) <> '');
