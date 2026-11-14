# API

Đặc tả HTTP của Core. Gốc `http://<host>:8010/api/v1`. Schema máy đọc được ở `/openapi.json`, giao diện thử ở `/docs` của API.

## 1. Quy ước chung

| Mục | Quy định |
|---|---|
| Định dạng | JSON, UTF-8, thời gian ISO-8601 |
| Lỗi | Luôn `{"detail": {"code": "MÃ_LỖI", "message": "…"}}`, kể cả lỗi validate (`VALIDATION_ERROR`, 422) và 404 |
| Mã HTTP | 400 sai yêu cầu · 401 chưa/không xác thực · 403 không đủ quyền · 404 không thấy · 409 xung đột · 422 dữ liệu sai |
| Không lộ tồn tại | Không có quyền xem tài nguyên → 404; xem được mà thiếu quyền thao tác → 403 |
| Xoá | 204, không thân |
| Health | `GET /health` (ngoài `/api/v1`) |
| Khoá công khai | `GET /.well-known/jwks.json` (cũng ở `/api/v1/.well-known/jwks.json`) |

### Ba kiểu xác thực

| Kiểu | Header | Nhóm |
|---|---|---|
| JWT người dùng | `Authorization: Bearer <access_token>` | `/auth`, `/me`, `/my` |
| JWT tài khoản Core | như trên, claim `app = maox_core` | `/apps/{code}/…` (nếu không phải Core → 403 `CORE_ONLY`) |
| API key | `Authorization: Bearer mx_live_…` | `/service/*` |

App `paused` → mọi đăng nhập và API key của app bị từ chối (403 `APP_PAUSED`).

### JWT

RS256, ký bằng khoá trong `API_JWT_KEY_DIR`; công khai qua JWKS (có `kid`). Claim: `iss`, `aud` = `app`, `sub` = user id, `app` = app code, `sid` = id phiên, `iat`, `exp`, `email`. TTL mặc định 60 phút, mỗi app đặt thấp hơn được (`access_ttl_minutes`). Mỗi request, Core còn kiểm phiên chưa thu hồi và user còn `active`; backend khách tự verify bằng JWKS thì dùng [`/service/sessions/check`](#4-service-api-service) cho thao tác nhạy cảm.

Refresh token xoay vòng: mỗi lần refresh nhận token mới; token cũ còn dùng được `API_REFRESH_GRACE_SECONDS` (30) để hai tab không lỗi; dùng lại sau đó = bị lộ → thu hồi cả phiên. Hạn trượt 30 ngày, tuyệt đối 90 ngày.

## 2. Người dùng: `/auth`, `/me`

| Phương thức | Đường dẫn | Thân | Kết quả |
|---|---|---|---|
| `POST` | `/auth/signup` | `{app_code, email, password≥8, password_confirm, name, org?}` | 201 `{user_id, tenant_entity_id?, verification_required: true}`. `password_confirm` phải trùng `password`, lệch thì 400 `PASSWORD_MISMATCH`. `org` chỉ dùng cho `maox_core` (tạo tổ chức). Tài khoản ở trạng thái **chờ xác minh email**, Core gửi mã OTP; chưa đăng nhập được cho tới khi `verify-email`. Lời mời đang chờ theo email được nhận ở lần đăng nhập đầu |
| `POST` | `/auth/verify-email` | `{app_code, email, code}` | 204, mở khoá đăng nhập. Sai/hết hạn → 400 `OTP_INVALID` |
| `POST` | `/auth/resend-otp` | `{app_code, email}` | Luôn 204 (không lộ email có tồn tại, kể cả khi đang bị giới hạn gửi lại). Chỉ gửi nếu tài khoản đang chờ xác minh |
| `POST` | `/auth/forgot-password` | `{app_code, email}` | Luôn 204, giống nhau dù email có tài khoản hay không. Có tài khoản `active` thì gửi mã đặt lại |
| `POST` | `/auth/reset-password` | `{app_code, email, code, new_password≥8}` | 204; thu hồi **mọi** phiên. Sai/hết hạn → 400 `OTP_INVALID` |
| `POST` | `/auth/login` | `{app_code, login, password}` (`login` = email) | `{access_token, token_type, expires_in, refresh_token, must_change_password}`. Sai → 401 `LOGIN_FAILED`; khoá → 403 `ACCOUNT_LOCKED`; chưa xác minh email → 403 `EMAIL_NOT_VERIFIED` |
| `POST` | `/auth/refresh` | `{refresh_token}` | cặp token mới |
| `POST` | `/auth/logout` | `{refresh_token?}` | 204, thu hồi phiên |
| `GET` | `/me` | | Hồ sơ (kèm tổ chức với `maox_core`) |
| `POST` | `/me/password` | `{old_password, new_password}` | 204, đăng xuất các phiên khác. Sai mật khẩu cũ → 400 `PASSWORD_WRONG` |

## 3. Người dùng của app: `/my/*`

Dành cho app chạy ở trình duyệt, không backend, không API key. App lấy từ token; mọi thao tác kiểm quyền của chính người gọi.

| Phương thức | Đường dẫn | Quyền cần | Mô tả |
|---|---|---|---|
| `GET` | `/my/resource-types` | – | Loại tài nguyên của app |
| `GET` | `/my/roles` | – | Vai trò của app (cho ô chọn khi mời) |
| `GET` | `/my/entities` | – | Cây mình xem được: nút kèm `caps {update, delete, invite}`; cả cây kèm `creatable` (loại tạo được bên trong) và `root_types` |
| `POST` | `/my/entities` | `<loại>:create` trên cha | `{type, name, parent_id?, attrs?}`. Không `parent_id` = nút gốc (loại container, không giới hạn cha): cần `<loại>:create` cấp toàn app; người tạo thành chủ và nhận `admin` |
| `GET` | `/my/entities/{id}` | `<loại>:view` | Một tài nguyên kèm `path` từ gốc |
| `PATCH` | `/my/entities/{id}` | `<loại>:update` | `{name?, attrs?}` |
| `DELETE` | `/my/entities/{id}` | `<loại>:delete` | Xoá cùng con cháu |
| `GET` | `/my/entities/{id}/access` | `<loại>:view` | Ai có quyền: trực tiếp, kế thừa (kèm nơi gán), lời mời chờ |
| `POST` | `/my/entities/{id}/members` | `user:invite` | `{email, role_code}` → `{kind: member\|invitation}` |
| `PATCH` | `/my/entities/{id}/members/{member_id}` | `user:invite` | `{role_code}` |
| `DELETE` | `/my/entities/{id}/members/{member_id}` | `user:invite` | Gỡ thành viên / huỷ lời mời |

Mời và đổi vai trò áp [chống leo quyền](01-mo-hinh.md#6-chống-leo-quyền).

## 4. Service API: `/service/*`

Cho backend của app khách, xác thực bằng API key. Key chỉ chạm được dữ liệu của app sở hữu nó. Service là "người có toàn quyền" trong app, nên backend khách **phải tự kiểm quyền người dùng** (`/service/check`) trước khi gọi các endpoint ghi.

### Kiểm quyền

| Phương thức | Đường dẫn | Thân → kết quả |
|---|---|---|
| `GET` | `/service/whoami` | → `{app_code, key_id}` |
| `POST` | `/service/check` | `{user_id, action, entity_id?, context?}` → `{allowed}` |
| `POST` | `/service/check/batch` | `{user_id, checks:[{action, entity_id?}] (1–500), context?}` → `{results:[bool]}` đúng thứ tự |
| `POST` | `/service/accessible` | `{user_id, action, type?, context?}` → `{entity_ids}` |
| `POST` | `/service/sessions/check` | `{user_id, session_id}` (`sid` của token) → `{active}` |

`action` là mã quyền `<loại>:<hành động>`; `context` = `{ip?, time?}` để đánh giá [chính sách](01-mo-hinh.md#5-chính-sách). Quy ước cho backend khách: thiếu quyền thao tác → trả 403; thiếu quyền xem → 404.

### Danh mục và manifest

| Phương thức | Đường dẫn | Mô tả |
|---|---|---|
| `PUT` | `/service/manifest` | Nộp manifest ([mục 5](#5-manifest)) |
| `GET` | `/service/types` | Loại tài nguyên |
| `GET` | `/service/roles` | Vai trò kèm quyền |

### Tài nguyên và thành viên

| Phương thức | Đường dẫn | Mô tả |
|---|---|---|
| `POST` | `/service/entities` | `{type, name, parent_id?, attrs?, owner_user_id?}`; nút gốc có `owner_user_id` → người đó thành chủ + `admin` |
| `GET`, `PATCH`, `DELETE` | `/service/entities/{id}` | Xem, đổi `name`/`attrs`, xoá cùng cây con |
| `POST` | `/service/entities/visible` | `{user_id, context?}` → cây xem được kèm `caps`, `creatable`, `root_types` (một lệnh, cho màn quản lý) |
| `GET` | `/service/entities/{id}/access` | Ai có quyền trên nút |
| `GET`, `POST` | `/service/entities/{id}/members` | Xem; thêm `{email, role_code, by_user_id?}` |
| `PATCH`, `DELETE` | `/service/entities/{id}/members/{member_id}` | Đổi vai trò `{role_code, by_user_id?}`; gỡ |

`by_user_id`: người đang thao tác. Có → Core kiểm `user:invite` và chống leo quyền (403 `ROLE_ESCALATION`); không → service tự chịu trách nhiệm.

Tạo tài nguyên có dữ liệu nghiệp vụ: (1) `POST /service/entities` lấy `entity_id`; (2) ghi dòng nghiệp vụ vào CSDL riêng kèm `entity_id`; (3) lỗi ở bước 2 thì `DELETE /service/entities/{id}`.

### Tài khoản

Mọi tài khoản đều có email và họ tên (không có username). Core là nơi **duy nhất** kê khai họ tên.

| Phương thức | Đường dẫn | Mô tả |
|---|---|---|
| `POST` | `/service/users` | `{email, name, password≥8, must_change_password?}` (thiếu email hoặc họ tên → 422; trùng email → 409 `EMAIL_TAKEN`) |
| `GET` | `/service/users/{id}` | Xem. Người đã xoá mềm vẫn trả 200 với `status: "deleted"` và `deleted_at` (không phải 404), để app biết tài khoản đã bị xoá |
| `PATCH` | `/service/users/{id}` | `name`, `status` (`active`\|`locked`), `is_superuser`, `password` (đặt lại), `must_change_password`. Khoá hoặc đặt lại mật khẩu đăng xuất mọi phiên |
| `GET` | `/service/events` | Luồng sự kiện của app (`after`, `limit`, `type`), xem [Sự kiện và webhook](07-su-kien-webhook.md) |
| `GET` `PUT` `DELETE` | `/service/webhook` | Đăng ký địa chỉ nhận sự kiện (`{url, events?}`); `POST /service/webhook/secret` đổi secret |
| `DELETE` | `/service/users/{id}` | Xoá mềm (vào thùng rác): ẩn, không đăng nhập được, đăng xuất mọi phiên, giữ vai trò để khôi phục |

## 5. Manifest

Backend khách gửi mỗi lần khởi động. `version` là **số nguyên 1–99999**, tăng dần: lớn hơn bản đã áp dụng thì áp dụng (cập nhật theo manifest), **bằng hoặc nhỏ hơn thì bỏ qua cả manifest** (`applied: false`, không đổi gì). Muốn đổi manifest thì tăng `version`.

```
PUT /api/v1/service/manifest      Authorization: Bearer mx_live_…
```
```json
{
  "version": 1,
  "resource_types": [
    {"code": "product", "name": "Sản phẩm", "parents": ["space"],
     "attr_schema": [{"key": "price", "label": "Giá"}]}
  ],
  "permissions": [
    {"type": "product", "action": "view", "name": "Xem sản phẩm", "description": "Xem danh sách và chi tiết"}
  ],
  "roles": [
    {"code": "cashier", "name": "Thu ngân", "permissions": ["space:view", "product:view"]}
  ]
}
```

| Trường | Quy tắc |
|---|---|
| `resource_types[]` | `code`, `name`, `parents` (loại cha hợp lệ; mã phải tồn tại → 422 `MANIFEST_PARENT_UNKNOWN`), `attr_schema` |
| `permissions[]` | `type` phải tồn tại; mã sinh ra `type:action`; `description` tuỳ chọn, đổi/bỏ được qua lần nộp sau → 422 `MANIFEST_PERMISSION_UNKNOWN` nếu tham chiếu sai |
| `roles[]` | `permissions` là danh sách mã đã tồn tại |

Phản hồi: `applied`, `version` (đang áp dụng), `created`, `updated`, `archived`, `removed`, `kept`, `skipped` (trùng mục có sẵn/tạo tay nên bỏ qua) — các danh sách dạng `loại:mã`. Core lưu manifest, kết quả và thời điểm của bản mới nhất; Web Core đọc qua `GET /apps/{code}/manifest`.

Quy tắc:
- Mục tạo ra có `source = manifest`: Core hiển thị nhãn Manifest, không cho sửa/xoá tay (409 `TYPE_MANAGED`, `ROLE_MANAGED`, `PERMISSION_MANAGED`); loại vẫn ngừng dùng được.
- Trùng mã với mục `builtin`/`custom` → bỏ qua (`skipped`), không ghi đè, không lỗi. Được thêm quyền mới vào loại có sẵn (ví dụ `space:export`).
- Bỏ mục khỏi manifest: loại → `archived`; quyền → xoá; vai trò → xoá, trừ khi đang được gán thì giữ (`kept`).
- `admin` tự nhận mọi quyền mới.
- Ghi audit `manifest.apply`.

## 6. Quản trị: `/apps/{code}/…`

Dùng bởi Web Core, JWT tài khoản Core. Đọc cần `app:view`, ghi cần `app:configure` (xem [Web Core](02-web-core.md#6-quyền-quản-trị-trên-core)).

| Nhóm | Phương thức & đường dẫn |
|---|---|
| App | `GET /apps` · `POST /apps` `{code, name, description?, tenant_id?}` · `GET\|PATCH\|DELETE /apps/{code}` (`PATCH`: `name`, `description`, `status`, `access_ttl_minutes`) |
| API key | `GET /apps/{code}/keys` · `POST …/keys` `{name}` (trả `key` đầy đủ một lần) · `DELETE …/keys/{key_id}` |
| Người dùng | `GET /apps/{code}/users` · `PATCH …/users/{id}` `{status?, is_superuser?}` · `PUT …/users/{id}/role` `{role_code\|null}` · `GET …/users?trash=true` (thùng rác) · `DELETE …/users/{id}` (xoá mềm) · `POST …/users/{id}/restore` · `DELETE …/users/{id}/purge` (xoá vĩnh viễn, chỉ khi đang ở thùng rác) |
| Loại | `GET\|POST /apps/{code}/types` · `PATCH\|DELETE …/types/{type_code}` (`PATCH`: `name`, `description`, `allowed_parent_types`, `attr_schema`, `archived`) |
| Quyền | `GET\|POST …/permissions` `{type_code, action, name, description?}` · `DELETE …/permissions/{code}` |
| Vai trò | `GET\|POST …/roles` `{code, name, description?, permissions?}` · `PUT …/roles/{code}/permissions` `{permissions}` · `DELETE …/roles/{code}` |
| Chính sách | `GET\|POST …/policies` · `PATCH …/policies/{id}` `{enabled}` · `DELETE …/policies/{id}` |
| Nhật ký | `GET …/audit?limit=100` |
| Manifest | `GET …/manifest` → `{version, applied_at, body, result}` (null khi chưa nhận) |

### Xác minh email và quên mật khẩu (OTP)

| Quy tắc | Giá trị (đổi bằng biến `API_OTP_*`, xem [Kiến trúc](05-kien-truc.md#2-cấu-hình)) |
|---|---|
| Mã | 6 chữ số sinh bằng `secrets`; DB chỉ lưu bản băm bcrypt (`crypt`), không lưu mã gốc |
| Hạn | 10 phút (`API_OTP_TTL_MINUTES`) |
| Dùng một lần | Mã đúng bị đánh dấu đã dùng; xin mã mới thì mã cũ mất hiệu lực |
| Nhập sai | Tối đa 5 lần mỗi mã (`API_OTP_MAX_ATTEMPTS`), quá thì mã bị huỷ, phải xin mã mới |
| Gửi lại | Cách nhau tối thiểu 60 giây (`API_OTP_RESEND_SECONDS`), tối đa 5 mã mỗi giờ cho mỗi mục đích (`API_OTP_MAX_PER_HOUR`). Vượt giới hạn: im lặng không gửi, vẫn trả 204 |
| Mục đích | `verify` và `reset` tách nhau: mã xác minh không đặt lại được mật khẩu |
| Không lộ tài khoản | `resend-otp` và `forgot-password` luôn 204; `verify-email` và `reset-password` dùng chung một lỗi `OTP_INVALID` cho mã sai, hết hạn lẫn email lạ. Mail gửi nền sau khi trả lời nên thời gian phản hồi không để lộ |
| Nội dung mail | Chỉ có mã và thời hạn, không tên hay thông tin khác |

Ai bị yêu cầu xác minh: chỉ tài khoản **tự đăng ký** qua `/auth/signup`. Tài khoản có từ trước khi có tính năng này, và tài khoản do admin hay `/service/users` tạo, coi như đã xác minh (cột `email_unverified = false`). Đặt lại mật khẩu thành công cũng chứng minh quyền sở hữu email nên gỡ cờ chờ xác minh. Tài khoản bị khoá không nhận mã đặt lại.

Gửi mail qua [Resend](https://resend.com) (`core/mail.py`, gọi REST bằng `httpx`). Lỗi gửi chỉ ghi log, không làm hỏng request; người dùng bấm gửi lại. Chưa đặt `API_RESEND_API_KEY` thì mail **chỉ ghi ra log** (tiện cho local, đừng dùng ở prod).

Đăng ký trùng email đang chờ xác minh vẫn trả 409 `EMAIL_TAKEN`; người thật dùng `resend-otp` hoặc quên mật khẩu để lấy mã.

Quy tắc theo nguồn: chỉ mục `custom` xoá được (409 `*_MANAGED` nếu không phải); quyền của vai trò `manifest` không sửa được (409 `ROLE_MANAGED`); quyền của `admin` không sửa được (409 `ROLE_ADMIN_FIXED`).

## 7. Mã lỗi

| HTTP | Mã |
|---|---|
| 400 | `PASSWORD_WRONG`, `NO_TENANT`, `OTP_INVALID` |
| 401 | `TOKEN_MISSING`, `TOKEN_INVALID`, `SESSION_ENDED`, `LOGIN_FAILED`, `API_KEY_MISSING`, `API_KEY_INVALID` |
| 403 | `FORBIDDEN`, `ROLE_ESCALATION`, `CORE_ONLY`, `APP_PAUSED`, `ACCOUNT_LOCKED`, `EMAIL_NOT_VERIFIED` |
| 410 | `USER_PURGED` |
| 404 | `NOT_FOUND`, `APP_NOT_FOUND`, `ENTITY_NOT_FOUND`, `USER_NOT_FOUND`, `MEMBER_NOT_FOUND`, `POLICY_NOT_FOUND`, `API_KEY_NOT_FOUND` |
| 409 | `APP_CODE_TAKEN`, `EMAIL_TAKEN`, `TYPE_EXISTS`, `TYPE_IN_USE`, `TYPE_MANAGED`, `ROLE_EXISTS`, `ROLE_MANAGED`, `ROLE_ADMIN_FIXED`, `PERMISSION_EXISTS`, `USER_DELETED`, `USER_NOT_DELETED` |
| 422 | `VALIDATION_ERROR`, `TYPE_UNKNOWN`, `TYPE_ARCHIVED`, `PARENT_UNKNOWN`, `PARENT_REQUIRED`, `PARENT_NOT_ALLOWED`, `ROLE_UNKNOWN`, `PERMISSION_UNKNOWN`, `POLICY_SUBJECT`, `POLICY_TARGET`, `MANIFEST_PARENT_UNKNOWN`, `MANIFEST_PERMISSION_UNKNOWN` |

Thêm mã mới: khai báo ở service bằng `Conflict("MÃ", "…")` v.v. (xem [Kiến trúc](05-kien-truc.md)) và bổ sung bảng này.

## 8. Tích hợp một ứng dụng: các bước

1. Web Core: tạo app, lấy `app code`; (nếu có backend) tạo API key.
2. Backend đặt `MAOX_URL`, `MAOX_APP_CODE`, `MAOX_API_KEY`; khởi động thì `PUT /service/manifest` (thử lại nếu Core chưa sẵn sàng).
3. Người dùng đăng ký và đăng nhập thẳng với Core (app khách **không** tự làm OTP hay gửi mail): `/auth/signup` (form phải có ô **Họ và tên** gửi kèm `name`, thiếu thì 422; và ô **Nhập lại mật khẩu** gửi kèm `password_confirm`, thiếu thì 422, lệch thì 400 `PASSWORD_MISMATCH`) → nhập mã `/auth/verify-email` → `/auth/login` kèm `app_code`; quên mật khẩu qua `/auth/forgot-password` + `/auth/reset-password`. Web giữ token ở cookie HttpOnly. Giao diện của app khách chỉ cần gọi các endpoint này (xử lý `EMAIL_NOT_VERIFIED` bằng cách cho nhập mã).
4. **Thông tin người dùng:** Core cung cấp `user id`, `email` và **họ và tên** của người dùng (`GET /service/users/{id}`, `GET /me`). App khách **không cần thu thập thêm họ và tên**: lấy từ Core (hoặc lưu bản sao để hiển thị) và không làm ô nhập họ tên riêng. Đổi họ tên (`PATCH /service/users/{id}`) cũng làm ở Core. Nếu app lưu bản sao họ tên thì nhận sự kiện `user.renamed` (xem `07-su-kien-webhook.md`, mục "Họ tên: Core là nguồn duy nhất") để cập nhật. Ví dụ: form đăng ký của CLB gửi email, họ tên, mật khẩu sang Core; hồ sơ thành viên lấy họ tên từ Core; sau đó CLB chỉ hỏi mã sinh viên, lớp, ban.
5. Mỗi request: backend verify JWT bằng JWKS (cache theo `kid`, tải lại khi gặp `kid` lạ; kiểm `exp` và `app == MAOX_APP_CODE`, sai → 403), lấy `sub` làm `user_id`.
6. Thao tác cần quyền: `/service/check` hoặc `/check/batch`; danh sách: `/service/accessible` hay `/entities/visible`. Thao tác nhạy cảm: thêm `/service/sessions/check`.

App chỉ có giao diện trình duyệt: bỏ bước 1 (key) và 2, dùng `/my/*` ([maox-demo](../../maox-auth-demo/docs/README.md)).
