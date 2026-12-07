-- Lịch sử manifest: mỗi lần áp dụng thành công lưu một bản (version, nội dung, kết quả). Thêm mã băm nội dung
-- để biết manifest gửi lên có khác bản đang áp dụng không (kể cả khi quên tăng version).
ALTER TABLE apps ADD COLUMN manifest_hash text;
CREATE TABLE manifest_history (
    app_id      uuid NOT NULL REFERENCES apps(id) ON DELETE CASCADE,
    version     integer NOT NULL,
    body        jsonb NOT NULL,
    result      jsonb NOT NULL,
    hash        text NOT NULL,
    applied_at  timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (app_id, version)
);
-- Bản đang áp dụng trước khi có bảng này: chép vào lịch sử để không mất.
INSERT INTO manifest_history (app_id, version, body, result, hash, applied_at)
SELECT id, manifest_version, manifest_body, coalesce(manifest_result, '{}'), '', coalesce(manifest_at, now())
FROM apps WHERE manifest_version IS NOT NULL AND manifest_body IS NOT NULL;
