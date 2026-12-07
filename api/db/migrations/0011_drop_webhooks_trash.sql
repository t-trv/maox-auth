-- Core chỉ lo tài khoản, app và phân quyền; app dịch vụ đồng bộ một chiều lên Core.
-- Bỏ webhook và luồng sự kiện; bỏ xoá mềm người dùng (xoá là xoá cứng); nhật ký giữ có hạn (job nền dọn).

-- Người đang nằm trong thùng rác: xoá cứng luôn (Core không còn xoá mềm)
DELETE FROM users WHERE status = 'deleted';
DROP INDEX IF EXISTS users_deleted_idx;
ALTER TABLE users DROP COLUMN deleted_at;
ALTER TABLE users DROP CONSTRAINT IF EXISTS users_status_check;
ALTER TABLE users ADD CONSTRAINT users_status_check CHECK (status IN ('active', 'locked'));

DROP TABLE webhook_deliveries;
DROP TABLE app_events;
DROP TABLE user_tombstones;
ALTER TABLE apps DROP COLUMN webhook_url, DROP COLUMN webhook_secret, DROP COLUMN webhook_events;

CREATE INDEX audit_logs_created_idx ON audit_logs (created_at);
