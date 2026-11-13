-- Xoá mềm tài khoản: status = 'deleted' + deleted_at. Mọi chỗ kiểm status = 'active' tự chặn người đã xoá.
ALTER TABLE users DROP CONSTRAINT IF EXISTS users_status_check;
ALTER TABLE users ADD CONSTRAINT users_status_check CHECK (status IN ('active', 'locked', 'deleted'));
ALTER TABLE users ADD COLUMN deleted_at timestamptz;
CREATE INDEX users_deleted_idx ON users (app_id, deleted_at) WHERE deleted_at IS NOT NULL;
