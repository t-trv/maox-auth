-- Cấp bậc vai trò (số nguyên, càng lớn càng cao). Dùng để chống leo quyền: chỉ gán / đổi / gỡ được vai trò thấp hơn hẳn cấp của mình.
-- Vai trò có sẵn (builtin) có cấp cố định; vai trò manifest nộp level trong manifest; vai trò tạo tay đặt trên web Core.
ALTER TABLE roles ADD COLUMN level integer NOT NULL DEFAULT 0 CHECK (level BETWEEN 0 AND 1000);
UPDATE roles SET level = CASE code WHEN 'admin' THEN 100 WHEN 'operator' THEN 50 WHEN 'viewer' THEN 0
                                   WHEN 'tenant_owner' THEN 100 WHEN 'app_manager' THEN 50 ELSE 0 END
WHERE source = 'builtin';
