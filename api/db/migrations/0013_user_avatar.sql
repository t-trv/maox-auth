-- Ảnh đại diện: khoá object trong bucket MinIO (web-core phục vụ ở /media/<khoá>). NULL = chưa có ảnh.
ALTER TABLE users ADD COLUMN avatar_key text;
