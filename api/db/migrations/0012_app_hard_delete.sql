-- Xoá app là xoá cứng (Core không giữ xoá mềm). Quyền xoá tách riêng `app:delete`, chỉ chủ tổ chức có
-- (app_manager được chia sẻ quản lý nhưng không xoá được app).

-- Quyền app:delete cho maox_core đã có (DB mới thì ensure_core tạo sau khi migrate)
INSERT INTO permissions (app_id, source, code, name)
SELECT id, 'builtin', 'app:delete', 'Xoá app' FROM apps WHERE code = 'maox_core'
ON CONFLICT (app_id, code) DO NOTHING;
INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id FROM roles r JOIN permissions p ON p.app_id = r.app_id JOIN apps a ON a.id = r.app_id
WHERE a.code = 'maox_core' AND r.code IN ('admin', 'tenant_owner') AND p.code = 'app:delete'
ON CONFLICT DO NOTHING;

-- App đã xoá mềm: xoá cứng luôn (cả nút `app` của nó trong maox_core), mã app được dùng lại
DELETE FROM entities WHERE id IN (SELECT core_entity_id FROM apps WHERE deleted_at IS NOT NULL);
DELETE FROM apps WHERE deleted_at IS NOT NULL;
ALTER TABLE apps DROP COLUMN deleted_at;
