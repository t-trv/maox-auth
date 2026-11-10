-- Manifest mới nhất đã áp dụng cho app: version (số nguyên tăng dần), nội dung gửi lên và kết quả, hiển thị ở Web Core.
ALTER TABLE apps ADD COLUMN manifest_version integer, ADD COLUMN manifest_body jsonb,
                 ADD COLUMN manifest_result jsonb, ADD COLUMN manifest_at timestamptz;
