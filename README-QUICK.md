# maox-auth: bản tóm tắt làm việc nhanh

Tóm tắt từ `.docs/`. Chi tiết đầy đủ: [.docs/tong-quan/01-chi-tiet.md](.docs/tong-quan/01-chi-tiet.md). Khi tóm tắt này lệch với docs thì docs đúng.

## 1. Auth là gì

Dịch vụ xác thực + phân quyền dùng chung. App khách **không tự làm** tài khoản/vai trò/quyền; nó nhờ Core đăng nhập, lưu cây tài nguyên và hỏi "người này có được làm việc này trên tài nguyên kia không".

- API: FastAPI + psycopg3 (SQL thuần) + PostgreSQL 16 → `api/`
- Web Core (quản trị): Next.js 15 + React 19 + TanStack Query + zod → `web/`
- Docs: docsify → `.docs/`

## 2. Chạy và kiểm thử

```bash
docker compose up -d --build        # local, không cần .env
```

| Dịch vụ | Địa chỉ |
|---|---|
| Web Core | http://localhost:8010 |
| API | http://localhost:8011 (`/health`, `/docs`) |
| Postgres | `localhost:8012` (`maox`/`maox`, mật khẩu theo `POSTGRES_PASSWORD`) |
| Docs | http://127.0.0.1:8013 |
| pgweb | http://127.0.0.1:8014 |
| Postgres cho test | `localhost:5436` (`docker compose --profile test up -d pg-test`) |

```bash
cd api && .venv/bin/python -m pytest -q     # Postgres thật ở 5436 (pg-test), không mock DB
cd web && npm run typecheck && npm test
cd web && npm run test:e2e                  # Playwright: đăng ký, đăng nhập, quên mật khẩu (cần pg-test)
cd web && npm run gen:api                   # sinh lại types/api.d.ts khi backend đổi schema
```

Cấu hình: **một** file `.env` ở gốc (mẫu `.env.example`). Tiền tố `POSTGRES_*`, `API_*`, `WEB_*`. Local không cần `.env` (mail OTP chỉ ghi ra log; muốn gửi thật điền `API_RESEND_API_KEY` và `API_MAIL_FROM`). Prod: xem README chính.

## 3. Ba lớp gọi API (gốc `/api/v1`)

| Bên gọi | Xác thực | Nhóm |
|---|---|---|
| Người dùng app | JWT RS256 | `/auth/*`, `/me`, `/my/*` |
| Backend app khách | API key `mx_live_…` | `/service/*` |
| Chủ app (Web Core) | JWT của app `maox_core` | `/apps/{code}/…` |

- Lỗi luôn dạng `{"detail": {"code", "message"}}`. 404 thay 403 khi không có quyền xem.
- JWKS: `GET /.well-known/jwks.json`. Claim: `sub` = user id, `app` = app code, `sid` = phiên.
- Refresh token xoay vòng, ân hạn 30s; dùng lại token cũ sau ân hạn = thu hồi cả phiên.
- App `paused` → 403 `APP_PAUSED`.

## 4. Mô hình quyền trong 6 dòng

1. Mọi dữ liệu có `app_id`; user thuộc đúng một app (cùng email ở hai app = hai tài khoản).
2. Quyền = **vai trò gán tại một nút của cây**, đi xuống con cháu, dừng ở nút `inherit = false`.
3. `entity_id` NULL khi gán = toàn app.
4. **Chính sách chỉ thu hẹp** (giờ, thứ, IP): `deny` đúng điều kiện thì chặn; `allow` sai điều kiện thì chặn.
5. Super User (`is_superuser`) có mọi quyền trong app, chỉ `deny` chặn được.
6. Chống leo quyền: mời/đổi vai trò cần `user:invite` **và** có đủ quyền của vai trò được cấp (403 `ROLE_ESCALATION`).

Mã quyền: `<loại>:<hành động>`, ví dụ `space:view`. Mỗi app tạo sẵn loại `space`, `user`; vai trò `admin`, `operator`, `viewer`.

`source` của loại/quyền/vai trò: `builtin` (không xoá) · `manifest` (không sửa/xoá tay, 409 `*_MANAGED`) · `custom` (sửa xoá tự do).

## 5. Tích hợp một app khách

1. Web Core: tạo app → lấy `app code`; có backend thì tạo API key (hiện **một lần**).
2. Backend đặt `MAOX_URL`, `MAOX_APP_CODE`, `MAOX_API_KEY`; khi khởi động `PUT /service/manifest`.
3. Người dùng đăng ký/đăng nhập thẳng Core: `POST /auth/signup {app_code, email, name, password, password_confirm}` (họ và tên bắt buộc) → `POST /auth/verify-email {app_code, email, code}` (mã 6 số gửi qua email) → `POST /auth/login {app_code, login, password}`. Quên mật khẩu: `/auth/forgot-password`, `/auth/reset-password`. Chưa xác minh thì login trả 403 `EMAIL_NOT_VERIFIED`. App khách không tự gửi mail/OTP và không cần thu thập họ tên riêng: Core đã cấp `user id`, `email`, họ và tên.
4. Mỗi request: verify JWT bằng JWKS (cache theo `kid`), kiểm `exp` và `app == MAOX_APP_CODE`.
5. Cần quyền: `/service/check` hoặc `/service/check/batch`; danh sách: `/service/accessible` hay `/service/entities/visible`; thao tác nhạy cảm: thêm `/service/sessions/check`.

App chỉ có trình duyệt, không backend: dùng `/my/*`, không cần API key.

### Endpoint hay dùng

| Việc | Gọi |
|---|---|
| Kiểm quyền | `POST /service/check {user_id, action, entity_id?, context?}` → `{allowed}` |
| Kiểm hàng loạt | `POST /service/check/batch` (1–500) → `{results:[bool]}` |
| Tài nguyên user xem được | `POST /service/entities/visible {user_id}` |
| Tạo tài nguyên | `POST /service/entities {type, name, parent_id?, owner_user_id?}` |
| Thêm thành viên | `POST /service/entities/{id}/members {email, role_code, by_user_id?}` |
| Tạo tài khoản | `POST /service/users {email, name, password}` |

Tạo tài nguyên có dữ liệu nghiệp vụ: (1) tạo entity lấy `entity_id` → (2) ghi dòng nghiệp vụ kèm `entity_id` → (3) lỗi ở bước 2 thì xoá entity.

Backend khách phải tự kiểm quyền người dùng trước khi gọi endpoint ghi (service là "toàn quyền"). Thiếu quyền thao tác → 403; thiếu quyền xem → 404.

### Manifest (`PUT /service/manifest`)

```json
{"version": 1,
 "resource_types": [{"code": "product", "name": "Sản phẩm", "parents": ["space"]}],
 "permissions": [{"type": "product", "action": "view", "name": "Xem sản phẩm"}],
 "roles": [{"code": "cashier", "name": "Thu ngân", "permissions": ["space:view", "product:view"]}]}
```

- `version` nguyên 1–99999. **Phải tăng** mỗi lần đổi; bằng hoặc nhỏ hơn thì bỏ qua cả manifest.
- Trùng mã với mục `builtin`/`custom` → bỏ qua (`skipped`), không lỗi.
- Bỏ mục khỏi manifest: loại → ngừng dùng; quyền → xoá; vai trò → xoá (giữ nếu đang được gán).

## 6. Mã lỗi hay gặp

`LOGIN_FAILED` 401 · `TOKEN_INVALID` 401 · `SESSION_ENDED` 401 · `API_KEY_INVALID` 401 · `FORBIDDEN` 403 · `ROLE_ESCALATION` 403 · `CORE_ONLY` 403 · `ACCOUNT_LOCKED` 403 · `EMAIL_NOT_VERIFIED` 403 · `OTP_INVALID` 400 · `APP_PAUSED` 403 · `*_MANAGED` 409 · `TYPE_IN_USE` 409 · `PARENT_NOT_ALLOWED` 422 · `MANIFEST_*_UNKNOWN` 422. Bảng đầy đủ: [.docs/tong-quan/06-api.md](.docs/tong-quan/06-api.md#mã-lỗi) mục Mã lỗi.

## 7. Sửa code API (`api/app/`)

Luồng **Router → Service → DB**. Mỗi domain: `schemas.py`, `service.py`, `router.py`.

- **Chỉ router commit**; service không commit.
- Endpoint (trừ 204) phải có `response_model`. Route là `def` thường, DB qua dependency `Db`.
- Lỗi chỉ qua `core/exceptions.py` (`BadRequest`, `Forbidden`, `NotFound`, `Conflict`, `Invalid`…).
- Domain gọi nhau qua service, một chiều, không vòng. `/service` và `/my` không import chéo nhau.
- Ghi loại/quyền/vai trò chỉ qua `rbac/catalog.py`. Quy tắc theo `source` đặt ở `rbac/service.py`.
- Mọi thay đổi dữ liệu gọi `audit(...)`. SQL có tham số `%s`.
- Đổi schema = file mới `api/db/migrations/NNNN_ten.sql` (không sửa file đã chạy).
- Mọi thay đổi hành vi kèm test.

Thêm endpoint: schema → service (+ audit) → router mỏng (commit) → test → cập nhật `.docs/tong-quan/06-api.md`.

## 8. Sửa code Web (`web/src/`)

- `app/` chỉ routing + layout; logic ở `features/<tên>/` với khuôn `api.ts`, `schemas.ts`, `types.ts`, `hooks/`, `components/`, `index.ts`.
- Token nằm ở cookie HttpOnly; trình duyệt chỉ gọi `/api/*` của Next (proxy gắn Bearer, tự refresh 1 lần).
- Đọc: `useQuery` + `queryGate`. Ghi: `useApiMutation(fn, [khoá])`. Form kiểm bằng zod.
- Import qua cửa ra (`@/features/rbac`), cấm import sâu vào feature khác.
- Không Tailwind, không thư viện UI, không `any`; màu/cỡ/khoảng cách chỉ lấy từ `styles/tokens.css`; icon `lucide-react`.
- Mobile-first (390px), mở rộng bằng `min-width` 768/1024px. Thêm tab: `APP_TABS` + `TAB_VIEW` trong `features/apps/components/app-detail.tsx`.

## 9. Chưa làm (đừng giả định đã có)

Chặn dò mật khẩu (đang dựa rate limit ở proxy) · gửi email mời · tắt tự đăng ký · chia sẻ app cho tài khoản Core khác · lọc/phân trang nhật ký · form chính sách chưa có thứ/phạm vi nút/chọn quyền · `/my` chưa truyền IP vào `context` · webhook. Danh sách đầy đủ: [.docs/tong-quan/09-lo-trinh.md](.docs/tong-quan/09-lo-trinh.md#lộ-trình).
