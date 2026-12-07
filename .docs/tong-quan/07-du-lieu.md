# Dữ liệu

PostgreSQL 16, truy cập bằng SQL thuần (psycopg3). **Nguồn sự thật của schema là `api/db/migrations/*.sql`**; mục này mô tả ý nghĩa và ràng buộc, không chép lại DDL.

Ký hiệu trạng thái 🟣 🟢 🟡 🔴: xem [Tổng quan](00-gioi-thieu.md#ký-hiệu-trạng-thái). Mã trong ngoặc là mã việc ở các trang [Module](../module/00-module.md).

| | Mục | Tình trạng |
|:-:|---|---|
| 🟣 | Migration | `0001`–`0012`, mỗi file một lần, có kiểm thử nâng cấp DB cũ |
| 🟣 | Bảng và ràng buộc | Khoá ngoại phức hợp `(app_id, id)` chặn tham chiếu chéo app |
| 🟡 | Hàm SQL | `entity_scope` đệ quy mỗi lần kiểm, chưa có số đo trên cây lớn (B8) |
| 🟣 | Giữ dữ liệu | `audit_logs` giữ 30 ngày (`API_AUDIT_RETENTION_DAYS`), job nền xoá mỗi giờ |
| 🟡 | Dọn dữ liệu cũ | Tài khoản chưa xác minh, `email_otps` hết hạn, lời mời hết hạn chưa có job dọn (A7) |

## Migration

| Quy tắc | |
|---|---|
| Vị trí | `api/db/migrations/NNNN_ten.sql`, chạy theo thứ tự tên |
| Ghi nhận | Bảng `schema_migrations(version, applied_at)`; mỗi file chạy đúng một lần |
| Khi nào chạy | Lúc API khởi động (`core/migrate.py`), dưới khoá `pg_advisory_xact_lock(7310001)` nên nhiều instance khởi động cùng lúc vẫn an toàn |
| Lỗi | File lỗi bị rollback và API **không khởi động** |
| DB cũ (có `apps`, chưa có `schema_migrations`) | Coi như đã chạy file đầu, chạy tiếp từ file sau |

| File | Nội dung |
|---|---|
| `0001_init` | Toàn bộ schema đầu |
| `0002_permission_description` | Cột `permissions.description` |
| `0003_manifest_state` | Trạng thái manifest ở `apps` |
| `0004_email_otp` | `users.email_unverified`, bảng `email_otps` |
| `0005_user_soft_delete` | `users.status` thêm `deleted`, cột `deleted_at`, chỉ mục thùng rác |
| `0006_webhooks` | `apps.webhook_*`, bảng `app_events`, `webhook_deliveries` (và `user_tombstones` cho 410) |
| `0007_user_name_required` | Bỏ `username`, `email` và `name` bắt buộc (xem bên dưới) |
| `0008_signup_mode_invites_ratelimit` | `apps.signup_mode`, `default_role_id`; bảng `app_invitations`, `rate_events` |
| `0009_role_level` | `roles.level` (cấp bậc chống leo quyền) |
| `0010_manifest_history` | Bảng lịch sử manifest, mã băm nội dung |
| `0011_drop_webhooks_trash` | Bỏ webhook và sự kiện (`app_events`, `webhook_deliveries`, `user_tombstones`, `apps.webhook_*`); bỏ xoá mềm người dùng (`users.deleted_at`, xoá cứng người đang ở thùng rác); chỉ mục `audit_logs(created_at)` |
| `0012_app_hard_delete` | Quyền `app:delete` cho chủ tổ chức; xoá cứng app đã xoá mềm; bỏ `apps.deleted_at` |

Đổi schema: thêm file mới `NNNN_…` (không sửa file đã chạy), kèm test nếu có logic. Kiểm thử `test_migrate.py` bảo đảm chạy một lần và nâng cấp DB cũ.

## Bảng

Mọi bảng của một app mang `app_id` và `ON DELETE CASCADE` từ `apps`. Khoá ngoại phức hợp `(app_id, id)` ở bảng con bảo đảm tham chiếu không vượt app.

| Nhóm | Bảng | Vai trò và ràng buộc chính |
|---|---|---|
| Ứng dụng | `apps` | `code` duy nhất `^[a-z][a-z0-9_]*$`; `status` `active`\|`paused`; `core_entity_id` (nút `app` trong `maox_core`); `access_ttl_minutes`; `signup_mode` (`public`\|`invite`\|`closed`); `default_role_id`; `manifest_version` (int, NULL = chưa nhận), `manifest_body`, `manifest_result` (jsonb), `manifest_at` (manifest mới nhất đã áp dụng). Xoá app là xoá cứng |
| Tài khoản | `users` | `email` và `name` bắt buộc (`name` không rỗng); `UNIQUE(app_id, lower(email))`; `status` `active`\|`locked`; xoá là xoá cứng; `is_superuser`; `must_change_password`; `email_unverified` (true chỉ với tài khoản tự đăng ký chưa nhập mã; chặn đăng nhập) |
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
| | `app_invitations` | Lời mời đăng ký cấp app: `(app, lower(email))` duy nhất; `role_id`; `expires_at` (7 ngày); xoá khi nhận ở bước xác minh email |
| Giới hạn thử | `rate_events` | `kind` (`login_fail`\|`signup`\|`forgot`), `key` ("mã app\|email\|ip" hoặc "mã app\|ip"), `created_at`; đếm theo giờ |
| Mã OTP email | `email_otps` | `user_id` (cascade), `purpose` `verify`\|`reset`, `code_hash` (bcrypt, không lưu mã gốc), `attempts` (số lần nhập sai), `expires_at`, `used_at` (đã dùng hoặc đã bị mã mới thay); chỉ mục `(user_id, purpose, created_at DESC)`. Bản ghi cũ chưa được dọn tự động |
| Nhật ký | `audit_logs` | `bigserial`; `actor_user_id`, `action`, `object_type`, `object_id`, `before`, `after`; chỉ mục `(app_id, id DESC)`, `(created_at)`; giữ 30 ngày |

`source` ở `resource_types`, `permissions`, `roles`: `builtin` \| `manifest` \| `custom` (mặc định `custom`), xem [Nguồn gốc](04-mo-hinh-phan-quyen.md#nguồn-gốc-source).

Hành động ghi trong `audit_logs` (đã đối chiếu với các lệnh `audit(...)` trong code): `app.create|update|delete`, `app.manager.add|remove`, `app_invite.create|delete`, `api_key.create|revoke`, `resource_type.create|delete`, `permission.create|delete`, `role.create|delete|permissions`, `policy.create|delete`, `user.update|role|superuser|delete`, `entity.create|update|delete`, `member.add|role|remove`, `manifest.apply|skip`, `session.refresh_reuse`. `app.delete` ghi vào nhật ký của `maox_core` vì nhật ký của app bị xoá cùng app.

## Hàm SQL

Phần "vai trò + cây" của kiểm quyền nằm trong CSDL để một truy vấn trả lời được; chính sách do `access/engine.py` đánh giá sau đó.

| Hàm | Trả về | Dùng |
|---|---|---|
| `entity_scope(entity)` | `(entity_id, depth)`: nút và tổ tiên mà quyền kế thừa xuống nút đó (dừng khi gặp `inherit=false`) | Nền cho `rbac_check` |
| `rbac_check(user, perm, entity?)` | boolean: user `active`, quyền tồn tại, và (Super User hoặc có lần gán còn hạn toàn app / ở nút trong `entity_scope`) | Mỗi lần kiểm quyền |
| `list_accessible(user, perm, type?)` | các `entity_id` user có quyền: đi xuôi từ nơi được gán xuống cây con (đệ quy, một truy vấn), lọc theo loại | Dựng cây xem được, `/accessible` |

## Dữ liệu khởi tạo

| Khi nào | Tạo gì |
|---|---|
| API khởi động (`ensure_core`) | App `maox_core` nếu chưa có: loại `tenant`, `app`; quyền `tenant:manage`, `app:create\|view\|configure\|share\|delete`; vai trò `tenant_owner`, `app_manager`; cộng bộ mặc định của mọi app |
| Tạo app (`bootstrap_app`) | Loại `space`, `user`; quyền `space:*`, `user:invite`; vai trò `admin`, `operator`, `viewer` |
| Khoá ký JWT | Tệp PEM (`current.pem`, `previous.pem`) trong `API_JWT_KEY_DIR`, không lưu trong CSDL |

## Sao lưu và dung lượng

- Sao lưu: `pg_dump` CSDL `maox` **và** thư mục khoá ký (mất khoá = mọi token hiện hành vô hiệu, không mất dữ liệu).
- `audit_logs` giữ 30 ngày, job nền tự xoá phần cũ hơn.

## Migration 0007: bỏ `username`, bắt buộc họ tên

Làm trong một transaction (lỗi thì rollback cả file, API không khởi động):

1. Dừng với thông báo rõ nếu còn tài khoản không có email (chỉ có `username`). Core không tự bịa email; phải bổ sung email hoặc xoá các tài khoản đó trước.
2. Tên trống được điền bằng phần đầu của email (tài khoản không bị mất, người dùng sửa lại sau).
3. Xoá cột `username` và các ràng buộc liên quan; `email` và `name` thành `NOT NULL`, thêm `CHECK (btrim(name) <> '')`.

Triển khai lên môi trường có dữ liệu:

- `pg_dump` trước khi chạy (cột `username` bị xoá, không hoàn lại được từ migration).
- **Cập nhật app khách trước, Core sau.** Core cũ nhận `name` tuỳ chọn nên app mới gửi `name` vẫn chạy được; Core mới trả 422 nếu `/auth/signup` thiếu `name`.
- Token đã cấp có thể còn claim `username`; app khách không nên dựa vào claim này (đã bỏ).
