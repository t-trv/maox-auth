# Cơ sở dữ liệu

Lược đồ PostgreSQL của Maox Auth gồm **13 bảng** và **3 hàm SQL**. Lược đồ nằm trong các file migration ở [api/db/migrations/](../../api/db/migrations/); trang này nhúng nguyên văn bản đầu tiên (`0001_init.sql`). Khái niệm được giải thích ở [Mô hình phân quyền](../01-khai-niem.md).

## Các nhóm bảng

| Nhóm | Bảng | Ghi chú |
|---|---|---|
| Ứng dụng và tài khoản | `apps`, `users`, `api_keys` | Người dùng thuộc đúng một app |
| Phiên | `user_sessions` | Refresh token xoay vòng. Khoá ký JWT là tệp PEM, không nằm trong DB |
| Danh mục phân quyền | `resource_types`, `permissions`, `roles`, `role_permissions` | Cột `source`: `builtin`, `manifest`, `custom` |
| Cây tài nguyên và gán quyền | `entities`, `role_assignments`, `invitations` | `entity_id` rỗng nghĩa là gán toàn app |
| Chính sách | `policies` | Chỉ thu hẹp quyền; danh sách quyền là cột mảng `permissions` |
| Nhật ký | `audit_logs` | Ghi cùng transaction với nghiệp vụ |

## Quy ước

- Mọi bảng của một app có cột `app_id`. Các khoá ngoại phức hợp `(app_id, id)` ở `entities`, `role_assignments`, `policies`, `invitations` chặn gán nhầm người dùng, vai trò hay tài nguyên giữa hai app.
- Trạng thái và nguồn dùng `text` kèm `CHECK`, không dùng kiểu enum, để thêm giá trị mới không cần `ALTER TYPE`.
- Hàm SQL chỉ tính phần **vai trò và cây tài nguyên**. Chính sách được đánh giá ở `api/app/domains/access/engine.py` vì cần ngữ cảnh request (giờ, thứ, IP).
- **Migration**: file `api/db/migrations/NNNN_ten.sql`, chạy tăng dần theo số khi API khởi động, mỗi file đúng một lần (ghi ở bảng `schema_migrations`). Đổi schema thì **thêm file mới** (`0002_…sql`), không sửa file đã chạy. Một file lỗi thì rollback và API không khởi động. CSDL dựng từ thời còn `schema.sql` được ghi nhận là đã chạy `0001_init`.

## Hàm SQL

| Hàm | Việc làm |
|---|---|
| `entity_scope(p_entity)` | Nút và các tổ tiên mà quyền được kế thừa xuống nó, dừng khi gặp nút `inherit = false` |
| `rbac_check(p_user, p_perm, p_entity)` | Người dùng đang hoạt động có quyền hay không, qua superuser hoặc vai trò gán toàn app hoặc ở một tổ tiên |
| `list_accessible(p_user, p_perm, p_type)` | Mọi tài nguyên người dùng có quyền, đi xuôi từ nơi được gán xuống cây con trong một truy vấn |

### Các migration

| File | Nội dung |
|---|---|
| `0001_init.sql` | Lược đồ ban đầu (bên dưới) |
| `0002_permission_description.sql` | Thêm cột `permissions.description` (text, cho phép trống): mô tả quyền, hiển thị ở chi tiết quyền. Bảng `permissions` giờ có: `code` (mã), `name` (tên hiển thị), `description` (mô tả) |

## 0001_init.sql

```sql
-- Schema của Maox Auth. Đây là bản đầu; thay đổi sau này thêm bằng file migration mới.
-- Mọi bảng của một app mang app_id; khoá ngoại phức hợp (app_id, id) chặn gán nhầm user/vai trò/tài nguyên giữa các app.

CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- ---------------------------------------------------------------------------------------------
-- Ứng dụng, tài khoản, phiên
-- ---------------------------------------------------------------------------------------------
CREATE TABLE apps (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    code                text NOT NULL UNIQUE CHECK (code ~ '^[a-z][a-z0-9_]*$'),
    name                text NOT NULL,
    description         text NOT NULL DEFAULT '',
    status              text NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'paused')),
    core_entity_id      uuid,                       -- entity loại 'app' của app này trong maox_core (dogfooding)
    access_ttl_minutes  integer CHECK (access_ttl_minutes > 0),
    deleted_at          timestamptz,                -- xoá mềm
    created_at          timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE users (
    id                    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    app_id                uuid NOT NULL REFERENCES apps(id) ON DELETE CASCADE,
    email                 text,
    username              text CHECK (username ~ '^[a-z0-9][a-z0-9._-]{0,63}$'),
    password_hash         text NOT NULL,
    name                  text NOT NULL DEFAULT '',
    status                text NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'locked')),
    is_superuser          boolean NOT NULL DEFAULT false,
    must_change_password  boolean NOT NULL DEFAULT false,
    last_login_at         timestamptz,
    created_at            timestamptz NOT NULL DEFAULT now(),
    UNIQUE (app_id, id),
    CHECK (email IS NOT NULL OR username IS NOT NULL)
);
CREATE UNIQUE INDEX users_email_uq ON users (app_id, lower(email));
CREATE UNIQUE INDEX users_username_uq ON users (app_id, username);

-- Phiên đăng nhập = một chuỗi refresh token xoay vòng
CREATE TABLE user_sessions (
    id                   uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id              uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash           text NOT NULL UNIQUE,
    prev_token_hash      text,                      -- token vừa bị thay, còn dùng được trong cửa sổ ân hạn
    rotation_salt        text,
    rotated_at           timestamptz,
    created_at           timestamptz NOT NULL DEFAULT now(),
    expires_at           timestamptz NOT NULL,
    absolute_expires_at  timestamptz NOT NULL,
    revoked_at           timestamptz
);
CREATE INDEX user_sessions_user_idx ON user_sessions (user_id);
CREATE INDEX user_sessions_prev_idx ON user_sessions (prev_token_hash) WHERE prev_token_hash IS NOT NULL;

CREATE TABLE api_keys (
    id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    app_id        uuid NOT NULL REFERENCES apps(id) ON DELETE CASCADE,
    name          text NOT NULL,
    key_prefix    text NOT NULL,
    key_hash      text NOT NULL UNIQUE,
    created_at    timestamptz NOT NULL DEFAULT now(),
    last_used_at  timestamptz,
    revoked_at    timestamptz
);

-- ---------------------------------------------------------------------------------------------
-- Phân quyền: loại tài nguyên, cây tài nguyên, quyền, vai trò, gán vai trò, chính sách
-- source: builtin = có sẵn, manifest = app khách khai báo, custom = tạo tay trên Core
-- ---------------------------------------------------------------------------------------------
CREATE TABLE resource_types (
    id                    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    app_id                uuid NOT NULL REFERENCES apps(id) ON DELETE CASCADE,
    code                  text NOT NULL CHECK (code ~ '^[a-z][a-z0-9_]*$'),
    name                  text NOT NULL,
    description           text NOT NULL DEFAULT '',
    is_container          boolean NOT NULL DEFAULT false,
    allowed_parent_types  text[],                   -- NULL = đặt dưới loại container nào cũng được
    attr_schema           jsonb NOT NULL DEFAULT '[]',
    source                text NOT NULL DEFAULT 'custom' CHECK (source IN ('builtin', 'manifest', 'custom')),
    archived_at           timestamptz,
    created_at            timestamptz NOT NULL DEFAULT now(),
    UNIQUE (app_id, code),
    UNIQUE (app_id, id)
);

CREATE TABLE entities (
    id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    app_id         uuid NOT NULL REFERENCES apps(id) ON DELETE CASCADE,
    type_id        uuid NOT NULL,
    parent_id      uuid,                            -- NULL = nút gốc
    name           text NOT NULL,
    attrs          jsonb NOT NULL DEFAULT '{}',
    inherit        boolean NOT NULL DEFAULT true,   -- false: chặn kế thừa quyền từ nút cha
    owner_user_id  uuid,
    created_at     timestamptz NOT NULL DEFAULT now(),
    UNIQUE (app_id, id),
    CHECK (parent_id IS NULL OR parent_id <> id),
    FOREIGN KEY (app_id, type_id) REFERENCES resource_types (app_id, id),
    FOREIGN KEY (app_id, parent_id) REFERENCES entities (app_id, id) ON DELETE CASCADE,
    FOREIGN KEY (app_id, owner_user_id) REFERENCES users (app_id, id) ON DELETE SET NULL (owner_user_id)
);
CREATE INDEX entities_parent_idx ON entities (app_id, parent_id);
CREATE INDEX entities_type_idx ON entities (app_id, type_id);

ALTER TABLE apps ADD CONSTRAINT apps_core_entity_fk
    FOREIGN KEY (core_entity_id) REFERENCES entities(id) ON DELETE SET NULL DEFERRABLE INITIALLY DEFERRED;

CREATE TABLE permissions (                          -- code = '<loại>:<hành động>', vd camera:view
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    app_id      uuid NOT NULL REFERENCES apps(id) ON DELETE CASCADE,
    code        text NOT NULL CHECK (code ~ '^[a-z][a-z0-9_]*:[a-z][a-z0-9_]*$'),
    name        text NOT NULL,
    source      text NOT NULL DEFAULT 'custom' CHECK (source IN ('builtin', 'manifest', 'custom')),
    created_at  timestamptz NOT NULL DEFAULT now(),
    UNIQUE (app_id, code),
    UNIQUE (app_id, id)
);

CREATE TABLE roles (
    id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    app_id       uuid NOT NULL REFERENCES apps(id) ON DELETE CASCADE,
    code         text NOT NULL CHECK (code ~ '^[a-z][a-z0-9_]*$'),
    name         text NOT NULL,
    description  text NOT NULL DEFAULT '',
    source       text NOT NULL DEFAULT 'custom' CHECK (source IN ('builtin', 'manifest', 'custom')),
    created_at   timestamptz NOT NULL DEFAULT now(),
    UNIQUE (app_id, code),
    UNIQUE (app_id, id)
);

CREATE TABLE role_permissions (
    role_id        uuid NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
    permission_id  uuid NOT NULL REFERENCES permissions(id) ON DELETE CASCADE,
    PRIMARY KEY (role_id, permission_id)
);

CREATE TABLE role_assignments (                     -- entity_id NULL = áp dụng toàn app
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    app_id      uuid NOT NULL,
    user_id     uuid NOT NULL,
    role_id     uuid NOT NULL,
    entity_id   uuid,
    expires_at  timestamptz,
    created_at  timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (app_id, user_id) REFERENCES users (app_id, id) ON DELETE CASCADE,
    FOREIGN KEY (app_id, role_id) REFERENCES roles (app_id, id) ON DELETE CASCADE,
    FOREIGN KEY (app_id, entity_id) REFERENCES entities (app_id, id) ON DELETE CASCADE,
    UNIQUE NULLS NOT DISTINCT (user_id, role_id, entity_id)
);
CREATE INDEX role_assignments_user_idx ON role_assignments (app_id, user_id);
CREATE INDEX role_assignments_entity_idx ON role_assignments (app_id, entity_id);

-- Chính sách chỉ THU HẸP quyền. permissions rỗng = mọi quyền; condition rỗng = luôn đúng
CREATE TABLE policies (
    id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    app_id       uuid NOT NULL REFERENCES apps(id) ON DELETE CASCADE,
    name         text NOT NULL,
    description  text NOT NULL DEFAULT '',
    effect       text NOT NULL CHECK (effect IN ('allow', 'deny')),
    role_id      uuid,
    user_id      uuid,
    entity_id    uuid,
    permissions  text[] NOT NULL DEFAULT '{}',
    condition    jsonb NOT NULL DEFAULT '{}',
    enabled      boolean NOT NULL DEFAULT true,
    created_at   timestamptz NOT NULL DEFAULT now(),
    CHECK (role_id IS NULL OR user_id IS NULL),
    FOREIGN KEY (app_id, role_id) REFERENCES roles (app_id, id) ON DELETE CASCADE,
    FOREIGN KEY (app_id, user_id) REFERENCES users (app_id, id) ON DELETE CASCADE,
    FOREIGN KEY (app_id, entity_id) REFERENCES entities (app_id, id) ON DELETE CASCADE
);

-- Lời mời thành viên cho email chưa có tài khoản; nhận khi họ đăng ký/đăng nhập rồi xoá dòng
CREATE TABLE invitations (
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    app_id      uuid NOT NULL,
    entity_id   uuid NOT NULL,
    email       text NOT NULL,
    role_id     uuid NOT NULL,
    expires_at  timestamptz NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (app_id, entity_id) REFERENCES entities (app_id, id) ON DELETE CASCADE,
    FOREIGN KEY (app_id, role_id) REFERENCES roles (app_id, id) ON DELETE CASCADE
);
CREATE UNIQUE INDEX invitations_uq ON invitations (entity_id, lower(email));

-- ---------------------------------------------------------------------------------------------
-- Nhật ký và webhook
-- ---------------------------------------------------------------------------------------------
CREATE TABLE audit_logs (
    id             bigserial PRIMARY KEY,
    app_id         uuid NOT NULL REFERENCES apps(id) ON DELETE CASCADE,
    actor_user_id  uuid,
    action         text NOT NULL,
    object_type    text NOT NULL,
    object_id      uuid,
    before         jsonb,
    after          jsonb,
    created_at     timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX audit_logs_app_idx ON audit_logs (app_id, id DESC);

-- ---------------------------------------------------------------------------------------------
-- Hàm kiểm quyền (chỉ phần vai trò + cây tài nguyên; chính sách do access/engine.py đánh giá)
-- ---------------------------------------------------------------------------------------------

-- Nút p_entity và các tổ tiên mà quyền được kế thừa xuống nó (dừng khi gặp nút inherit = false)
CREATE FUNCTION entity_scope(p_entity uuid) RETURNS TABLE (entity_id uuid, depth int)
LANGUAGE sql STABLE AS $$
    WITH RECURSIVE up AS (
        SELECT id, parent_id, inherit, 0 AS depth FROM entities WHERE id = p_entity
        UNION ALL
        SELECT p.id, p.parent_id, p.inherit, up.depth + 1 FROM up JOIN entities p ON p.id = up.parent_id WHERE up.inherit
    )
    SELECT id, depth FROM up;
$$;

-- User active có quyền p_perm trên p_entity (NULL = cấp app) qua superuser hoặc vai trò gán toàn app / ở tổ tiên
CREATE FUNCTION rbac_check(p_user uuid, p_perm text, p_entity uuid DEFAULT NULL) RETURNS boolean
LANGUAGE sql STABLE AS $$
    SELECT EXISTS (
        SELECT 1 FROM users u
        WHERE u.id = p_user AND u.status = 'active'
          AND EXISTS (SELECT 1 FROM permissions p WHERE p.app_id = u.app_id AND p.code = p_perm)
          AND (u.is_superuser OR EXISTS (
                SELECT 1 FROM role_assignments ra
                JOIN role_permissions rp ON rp.role_id = ra.role_id
                JOIN permissions p ON p.id = rp.permission_id AND p.code = p_perm
                WHERE ra.user_id = u.id AND (ra.expires_at IS NULL OR ra.expires_at > now())
                  AND (ra.entity_id IS NULL OR ra.entity_id IN (SELECT entity_id FROM entity_scope(p_entity))))))
$$;

-- Mọi entity (lọc theo loại) mà user có quyền p_perm: đi xuôi từ nơi được gán xuống cây con, một truy vấn
CREATE FUNCTION list_accessible(p_user uuid, p_perm text, p_type text DEFAULT NULL) RETURNS TABLE (entity_id uuid)
LANGUAGE sql STABLE AS $$
    WITH RECURSIVE u AS (
        SELECT id, app_id, is_superuser FROM users WHERE id = p_user AND status = 'active'
    ),
    granted AS (
        SELECT ra.entity_id FROM role_assignments ra
        JOIN role_permissions rp ON rp.role_id = ra.role_id
        JOIN permissions p ON p.id = rp.permission_id AND p.code = p_perm
        WHERE ra.user_id = p_user AND (ra.expires_at IS NULL OR ra.expires_at > now())
    ),
    whole_app AS (
        SELECT EXISTS (SELECT 1 FROM granted WHERE entity_id IS NULL)
            OR (EXISTS (SELECT 1 FROM u WHERE is_superuser)
                AND EXISTS (SELECT 1 FROM permissions p JOIN u ON p.app_id = u.app_id WHERE p.code = p_perm)) AS yes
    ),
    down AS (
        SELECT e.id, e.app_id FROM entities e JOIN u ON e.app_id = u.app_id
        WHERE e.id IN (SELECT entity_id FROM granted) OR (SELECT yes FROM whole_app)
        UNION
        SELECT c.id, c.app_id FROM down JOIN entities c ON c.app_id = down.app_id AND c.parent_id = down.id WHERE c.inherit
    )
    SELECT d.id FROM down d JOIN entities e ON e.id = d.id JOIN resource_types t ON t.id = e.type_id
    WHERE p_type IS NULL OR t.code = p_type;
$$;
```
