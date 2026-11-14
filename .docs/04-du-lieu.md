# Dữ liệu

PostgreSQL 16, truy cập bằng SQL thuần (psycopg3). **Nguồn sự thật của schema là `api/db/migrations/*.sql`**; trang này mô tả ý nghĩa và ràng buộc, không chép lại DDL.

## 1. Migration

| Quy tắc | |
|---|---|
| Vị trí | `api/db/migrations/NNNN_ten.sql`, chạy theo thứ tự tên |
| Ghi nhận | Bảng `schema_migrations(version, applied_at)`; mỗi file chạy đúng một lần |
| Khi nào chạy | Lúc API khởi động (`core/migrate.py`), dưới khoá `pg_advisory_xact_lock(7310001)` nên nhiều instance khởi động cùng lúc vẫn an toàn |
| Lỗi | File lỗi bị rollback và API **không khởi động** |
| DB cũ (có `apps`, chưa có `schema_migrations`) | Coi như đã chạy file đầu, chạy tiếp từ file sau |
| Hiện có | `0001_init` (toàn bộ schema), `0002_permission_description` (cột `permissions.description`), `0003_manifest_state` (trạng thái manifest ở `apps`), `0004_email_otp` (`users.email_unverified`, bảng `email_otps`) |

Đổi schema: thêm file mới `NNNN_…` (không sửa file đã chạy), kèm test nếu có logic. Kiểm thử `test_migrate.py` bảo đảm chạy một lần và nâng cấp DB cũ.

## 2. Bảng

Mọi bảng của một app mang `app_id` và `ON DELETE CASCADE` từ `apps`. Khoá ngoại phức hợp `(app_id, id)` ở bảng con bảo đảm tham chiếu không vượt app.

| Nhóm | Bảng | Vai trò và ràng buộc chính |
|---|---|---|
| Ứng dụng | `apps` | `code` duy nhất `^[a-z][a-z0-9_]*$`; `status` `active`\|`paused`; `core_entity_id` (nút `app` trong `maox_core`); `access_ttl_minutes`; `deleted_at` (xoá mềm); `manifest_version` (int, NULL = chưa nhận), `manifest_body`, `manifest_result` (jsonb), `manifest_at` — manifest mới nhất đã áp dụng |
| Tài khoản | `users` | `email` và `name` bắt buộc (`name` không rỗng); `UNIQUE(app_id, lower(email))`; `status` `active`\|`locked`; `is_superuser`; `must_change_password`; `email_unverified` (true chỉ với tài khoản tự đăng ký chưa nhập mã; chặn đăng nhập) |
| | `user_sessions` | Một phiên = chuỗi refresh token xoay vòng: `token_hash`, `prev_token_hash` (ân hạn), `expires_at`, `absolute_expires_at`, `revoked_at` |
| | `api_keys` | `key_prefix` (hiển thị), `key_hash` (băm, duy nhất), `revoked_at`, `last_used_at` |
| Cây | `resource_types` | `UNIQUE(app_id, code)`; `is_container`, `allowed_parent_types text[]`, `attr_schema jsonb`, `source`, `archived_at` |
| | `entities` | `parent_id` (cascade xoá cây con), `inherit`, `owner_user_id`, `attrs jsonb`; chỉ mục theo cha và theo loại |
| Phân quyền | `permissions` | `code` `^[a-z][a-z0-9_]*:[a-z][a-z0-9_]*$`, `name`, `description` (nullable), `source` |
| | `roles` | `code`, `name`, `description`, `source` |
| | `role_permissions` | `(role_id, permission_id)` |
| | `role_assignments` | `(user, role, entity?)`; `entity_id` NULL = toàn app; `expires_at`; `UNIQUE NULLS NOT DISTINCT (user_id, role_id, entity_id)` |
| | `policies` | `effect`, `role_id`/`user_id` (tối đa một), `entity_id`, `permissions text[]`, `condition jsonb`, `enabled` |
| Mời | `invitations` | `(entity, lower(email))` duy nhất; `role_id`; `expires_at` (14 ngày); xoá khi được nhận |
| Mã OTP email | `email_otps` | `user_id` (cascade), `purpose` `verify`\|`reset`, `code_hash` (bcrypt, không lưu mã gốc), `attempts` (số lần nhập sai), `expires_at`, `used_at` (đã dùng hoặc đã bị mã mới thay); chỉ mục `(user_id, purpose, created_at DESC)`. Bản ghi cũ chưa được dọn tự động |
| Sự kiện | `app_events`, `webhook_deliveries`, `user_tombstones` | `app_events`: `seq` (id công khai `evt_` + 12 chữ số), `type`, `object_id`, `actor`, `data`. `webhook_deliveries`: trạng thái gửi và lần thử lại. `user_tombstones`: chỉ `user_id`, `purged_at` (để trả 410). `apps.webhook_url|webhook_secret|webhook_events`; `users.deleted_at` + `status = deleted` (xoá mềm). Chi tiết: [Sự kiện và webhook](07-su-kien-webhook.md) |
| Nhật ký | `audit_logs` | `bigserial`; `actor_user_id`, `action`, `object_type`, `object_id`, `before`, `after`; chỉ mục `(app_id, id DESC)` |

`source` ở `resource_types`, `permissions`, `roles`: `builtin` \| `manifest` \| `custom` (mặc định `custom`), xem [Mô hình](01-mo-hinh.md#nguồn-gốc-source).

Hành động ghi trong `audit_logs`: `app.create`, `api_key.create|revoke`, `resource_type.create|delete`, `permission.create|delete`, `role.create|delete|permissions`, `policy.create|delete`, `user.update|role|delete|restore|purge`, `entity.create|update|delete`, `member.add|role|remove`, `manifest.apply`.

## 3. Hàm SQL

Phần "vai trò + cây" của kiểm quyền nằm trong CSDL để một truy vấn trả lời được; chính sách do `access/engine.py` đánh giá sau đó.

| Hàm | Trả về | Dùng |
|---|---|---|
| `entity_scope(entity)` | `(entity_id, depth)`: nút và tổ tiên mà quyền kế thừa xuống nút đó (dừng khi gặp `inherit=false`) | Nền cho `rbac_check` |
| `rbac_check(user, perm, entity?)` | boolean: user `active`, quyền tồn tại, và (Super User hoặc có lần gán còn hạn toàn app / ở nút trong `entity_scope`) | Mỗi lần kiểm quyền |
| `list_accessible(user, perm, type?)` | các `entity_id` user có quyền: đi xuôi từ nơi được gán xuống cây con (đệ quy, một truy vấn), lọc theo loại | Dựng cây xem được, `/accessible` |

## 4. Dữ liệu khởi tạo

- Khi API khởi động: `ensure_core` tạo app `maox_core` nếu chưa có (loại `tenant`, `app`; quyền `tenant:manage`, `app:create|view|configure|share`; vai trò `tenant_owner`, `app_manager`), cộng bộ mặc định của mọi app.
- Khi tạo app: `bootstrap_app` (loại `space`, `user`; quyền `space:*`, `user:invite`; vai trò `admin`, `operator`, `viewer`).
- Khoá ký JWT: tệp PEM (`current.pem`, `previous.pem`) trong `API_JWT_KEY_DIR`, không lưu trong CSDL.

## 5. Sao lưu và dung lượng

- Sao lưu: `pg_dump` CSDL `maox` **và** thư mục khoá ký (mất khoá = mọi token hiện hành vô hiệu, không mất dữ liệu).
- `audit_logs` chỉ tăng; chưa có chính sách giữ/xoá (⚪ [Lộ trình](06-lo-trinh.md)).

## Migration 0007: bỏ `username`, bắt buộc họ tên

Làm trong một transaction (lỗi thì rollback cả file, API không khởi động):

1. Dừng với thông báo rõ nếu còn tài khoản không có email (chỉ có `username`). Core không tự bịa email; phải bổ sung email hoặc xoá các tài khoản đó trước.
2. Tên trống được điền bằng phần đầu của email (tài khoản không bị mất, người dùng sửa lại sau).
3. Xoá cột `username` và các ràng buộc liên quan; `email` và `name` thành `NOT NULL`, thêm `CHECK (btrim(name) <> '')`.

Triển khai lên môi trường có dữ liệu:

- `pg_dump` trước khi chạy (cột `username` bị xoá, không hoàn lại được từ migration).
- **Cập nhật app khách trước, Core sau.** Core cũ nhận `name` tuỳ chọn nên app mới gửi `name` vẫn chạy được; Core mới trả 422 nếu `/auth/signup` thiếu `name`.
- Token đã cấp có thể còn claim `username`; app khách không nên dựa vào claim này (đã bỏ).
