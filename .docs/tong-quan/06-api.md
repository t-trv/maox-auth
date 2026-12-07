# API

Gốc `http://<host>:<cổng api>/api/v1` (trong container `api` là cổng 8010; ra ngoài theo compose, xem [Chạy](08-kien-truc-van-hanh.md#chạy)). Schema máy đọc được ở `/openapi.json`, giao diện thử ở `/docs` của API.

Ký hiệu trạng thái 🟣 🟢 🟡 🔴: xem [Tổng quan](00-gioi-thieu.md#ký-hiệu-trạng-thái). Mã trong ngoặc là mã việc ở các trang [Module](../module/00-module.md).

| | Nhóm | Xác thực | Bên gọi | Việc chính |
|:-:|---|---|---|---|
| 🟡 | `/auth/*`, `/me` | JWT người dùng (một số endpoint không cần) | Người dùng một app | Đăng ký, đăng nhập, OTP, hồ sơ, đổi mật khẩu (signup trả 409 làm lộ email: A4) |
| 🔴 | `/my/*` | JWT người dùng | App chạy trình duyệt, không backend | Cây tài nguyên, thành viên, kiểm quyền của chính người gọi (chưa truyền IP vào chính sách: B1) |
| 🟣 | `/service/*` | API key `mx_live_…` | Backend app khách | Kiểm quyền, tài nguyên, thành viên, tài khoản, manifest (API key toàn quyền trong app của nó: B5, đã chấp nhận) |
| 🟣 | `/apps/{code}/*` | JWT tài khoản `maox_core` | Web Core | Quản trị app, key, người dùng, loại, quyền, vai trò, chính sách, nhật ký |

Chưa có: `GET /apps/{code}/public` cho trang đăng nhập của app khách tra mã (🔴, [Lộ trình](09-lo-trinh.md)).

## Quy ước chung

| Mục | Quy định |
|---|---|
| Định dạng | JSON, UTF-8, thời gian ISO-8601 |
| Lỗi | Luôn `{"detail": {"code": "MÃ_LỖI", "message": "…"}}`, kể cả lỗi validate (`VALIDATION_ERROR`, 422) và 404 |
| Mã HTTP | 400 sai yêu cầu · 401 chưa/không xác thực · 403 không đủ quyền · 404 không thấy · 409 xung đột · 410 đã xoá vĩnh viễn · 422 dữ liệu sai |
| Không lộ tồn tại | Không có quyền xem tài nguyên → 404; xem được mà thiếu quyền thao tác → 403 |
| Xoá | 204, không thân |
| Health | `GET /health` (ngoài `/api/v1`) |
| Khoá công khai | `GET /.well-known/jwks.json` (cũng ở `/api/v1/.well-known/jwks.json`) |

## Ba kiểu xác thực

![Ba lớp tiêu thụ](images/ba-lop-tieu-thu.svg)

| Kiểu | Header | Nhóm |
|---|---|---|
| JWT người dùng | `Authorization: Bearer <access_token>` | `/auth`, `/me`, `/my` |
| JWT tài khoản Core | như trên, claim `app = maox_core` | `/apps/{code}/…` (nếu không phải Core → 403 `CORE_ONLY`) |
| API key | `Authorization: Bearer mx_live_…` | `/service/*` |
| Đăng ký | `PATCH /apps/{code}` `{signup_mode: public\|invite\|closed, default_role: <mã vai trò>\|null}` · `GET /apps/{code}/invitations` · `POST …/invitations` `{email, role}` · `DELETE …/invitations/{id}` |

App `paused` → mọi đăng nhập và API key của app bị từ chối (403 `APP_PAUSED`). Chi tiết JWT và refresh ở [Tài khoản và phiên](03-tai-khoan-phien.md#tài-khoản-và-phiên).

## Người dùng: `/auth`, `/me`

| Phương thức | Đường dẫn | Thân | Kết quả |
|---|---|---|---|
| `POST` | `/auth/signup` | `{app_code, email, password≥8, password_confirm, name, org?}` | 201 `{user_id, tenant_entity_id?, verification_required: true}`. `password_confirm` phải trùng `password`, lệch thì 400 `PASSWORD_MISMATCH`. Thiếu `name` → 422. `org` chỉ dùng cho `maox_core` (tạo tổ chức). Tài khoản chờ xác minh email, Core gửi mã OTP; chưa đăng nhập được cho tới khi `verify-email`. Lời mời đang chờ theo email được nhận ở lần đăng nhập đầu |
| `POST` | `/auth/verify-email` | `{app_code, email, code}` | 204, mở khoá đăng nhập. Sai/hết hạn → 400 `OTP_INVALID` |
| `POST` | `/auth/resend-otp` | `{app_code, email}` | Luôn 204 (không lộ email có tồn tại, kể cả khi đang bị giới hạn gửi lại) |
| `POST` | `/auth/forgot-password` | `{app_code, email}` | Luôn 204, giống nhau dù email có tài khoản hay không. Có tài khoản `active` thì gửi mã đặt lại |
| `POST` | `/auth/check-reset-code` | `{app_code, email, code}` | 204 nếu mã quên mật khẩu đúng (chưa tiêu mã); sai/hết hạn → 400 `OTP_INVALID`, sai vẫn tính vào 5 lần |
| `POST` | `/auth/reset-password` | `{app_code, email, code, new_password≥8}` | 204; thu hồi **mọi** phiên. Sai/hết hạn → 400 `OTP_INVALID` |
| `POST` | `/auth/login` | `{app_code, login, password}` (`login` = email) | `{access_token, token_type, expires_in, refresh_token, must_change_password}`. Sai → 401 `LOGIN_FAILED`; khoá → 403 `ACCOUNT_LOCKED`; chưa xác minh email → 403 `EMAIL_NOT_VERIFIED` |
| `POST` | `/auth/refresh` | `{refresh_token}` | Cặp token mới |
| `POST` | `/auth/logout` | `{refresh_token?}` | 204, thu hồi phiên |
| `GET` | `/me` | | Hồ sơ (kèm tổ chức với `maox_core`) |
| `POST` | `/me/password` | `{old_password, new_password}` | 204, đăng xuất các phiên khác. Sai mật khẩu cũ → 400 `PASSWORD_WRONG` |

## Người dùng của app: `/my/*`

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
| `POST` | `/my/entities/{id}/members` | `user:invite` | `{email, role_code, expires_at?}` → `{kind: member\|invitation}` |
| `PATCH` | `/my/entities/{id}/members/{member_id}` | `user:invite` | `{role_code, expires_at?}` (`null` = bỏ hạn) |
| `DELETE` | `/my/entities/{id}/members/{member_id}` | `user:invite` | Gỡ thành viên / huỷ lời mời |

Mời và đổi vai trò áp [chống leo quyền](04-mo-hinh-phan-quyen.md#chống-leo-quyền).

## Service API

Cho backend của app khách, xác thực bằng API key. Key chỉ chạm được dữ liệu của app sở hữu nó. Service là "người có toàn quyền" trong app, nên backend khách **phải tự kiểm quyền người dùng** (`/service/check`) trước khi gọi các endpoint ghi.

**Kiểm quyền**

| Phương thức | Đường dẫn | Thân → kết quả |
|---|---|---|
| `GET` | `/service/whoami` | → `{app_code, key_id}` |
| `POST` | `/service/check` | `{user_id, action, entity_id?, context?}` → `{allowed}` |
| `POST` | `/service/check/batch` | `{user_id, checks:[{action, entity_id?}] (1–500), context?}` → `{results:[bool]}` đúng thứ tự |
| `POST` | `/service/accessible` | `{user_id, action, type?, context?}` → `{entity_ids}` |
| `POST` | `/service/sessions/check` | `{user_id, session_id}` (`sid` của token) → `{active}` |

`action` là mã quyền `<loại>:<hành động>`; `context` = `{ip?, time?}` để đánh giá [chính sách](04-mo-hinh-phan-quyen.md#chính-sách). Quy ước cho backend khách: thiếu quyền thao tác → trả 403; thiếu quyền xem → 404.

**Danh mục và manifest**

| Phương thức | Đường dẫn | Mô tả |
|---|---|---|
| `PUT` | `/service/manifest` | Nộp manifest ([mục Manifest](06-api.md#manifest)) |
| `GET` | `/service/types` | Loại tài nguyên |
| `GET` | `/service/roles` | Vai trò kèm quyền |

**Tài nguyên và thành viên**

| Phương thức | Đường dẫn | Mô tả |
|---|---|---|
| `POST` | `/service/entities` | `{type, name, parent_id?, attrs?, owner_user_id?}`; nút gốc có `owner_user_id` → người đó thành chủ + `admin` |
| `GET`, `PATCH`, `DELETE` | `/service/entities/{id}` | Xem, đổi `name`/`attrs`, xoá cùng cây con |
| `POST` | `/service/entities/visible` | `{user_id, context?}` → cây xem được kèm `caps`, `creatable`, `root_types` (một lệnh, cho màn quản lý) |
| `GET` | `/service/entities/{id}/access` | Ai có quyền trên nút |
| `GET`, `POST` | `/service/entities/{id}/members` | Xem; thêm `{email, role_code, by_user_id, expires_at?}` (`by_user_id` bắt buộc; `expires_at` = hạn vai trò, ở tương lai) |
| `PATCH`, `DELETE` | `/service/entities/{id}/members/{member_id}` | Đổi vai trò `{role_code, by_user_id, expires_at?}` (`null` = bỏ hạn); gỡ `?by_user_id=` (đều bắt buộc) |

`by_user_id`: người đang thao tác, **bắt buộc** (thiếu → 422). Core kiểm `user:invite` và cấp bậc: `level` của người đó phải cao hơn hẳn vai trò mới và vai trò hiện tại của người bị đổi / gỡ, không thì 403 `ROLE_ESCALATION` ([Chống leo quyền](04-mo-hinh-phan-quyen.md#chống-leo-quyền)).

Tạo tài nguyên có dữ liệu nghiệp vụ: (1) `POST /service/entities` lấy `entity_id`; (2) ghi dòng nghiệp vụ vào CSDL riêng kèm `entity_id`; (3) lỗi ở bước 2 thì `DELETE /service/entities/{id}`.

**Tài khoản**

Mọi tài khoản đều có email và họ tên (không có username). Core là nơi **duy nhất** kê khai họ tên.

| Phương thức | Đường dẫn | Mô tả |
|---|---|---|
| `POST` | `/service/users` | `{email, name, password≥8, must_change_password?}` (thiếu email hoặc họ tên → 422; trùng email → 409 `EMAIL_TAKEN`) |
| `GET` | `/service/users/{id}` | Xem. `status` là `active` hoặc `locked`; đã xoá thì 404 |
| `PATCH` | `/service/users/{id}` | `name`, `status` (`active`\|`locked`), `password` (đặt lại), `must_change_password`. **Không** nhận `is_superuser` (403 `SUPERUSER_WEB_ONLY`, chỉ đặt ở Web Core). Khoá hoặc đặt lại mật khẩu đăng xuất mọi phiên |
| `DELETE` | `/service/users/{id}` | Xoá cứng: mất tài khoản, phiên, vai trò; email đăng ký lại được. Core không có xoá mềm: app tự xoá mềm trong CSDL của mình ([chi tiết](../tich-hop/00-tich-hop-app-dich-vu.md#chương-12-quản-lý-tài-khoản-người-dùng-có-key)) |
| `GET` `POST` | `/service/invitations` | Lời mời đăng ký cho app ở chế độ theo lời mời. `POST {email, role}` (mã vai trò toàn app; hạn 7 ngày; mời lại thì làm mới; email đã có tài khoản → 409 `EMAIL_TAKEN`; vai trò lạ → 422). `GET` chỉ liệt kê lời mời còn hạn |
| `DELETE` | `/service/invitations/{id}` | Thu hồi lời mời |

## Manifest

Backend khách gửi mỗi lần khởi động. `version` là **số nguyên 1–99999**, tăng dần: lớn hơn bản đã áp dụng thì áp dụng (cập nhật theo manifest), **bằng hoặc nhỏ hơn thì bỏ qua cả manifest** (`applied: false`, `reason: VERSION_NOT_HIGHER`, không đổi gì). Muốn đổi manifest thì tăng `version`. Nếu bị bỏ qua mà nội dung đã khác bản đang áp dụng thì `content_changed: true`, Core ghi log cảnh báo và nhật ký `manifest.skip`. Thêm `?dry_run=true` để chạy thử: trả danh sách sẽ tạo, cập nhật, xoá nhưng không ghi gì (`dry_run: true`).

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
    {"code": "cashier", "name": "Thu ngân", "level": 2, "permissions": ["space:view", "product:view"]}
  ]
}
```

| Trường | Quy tắc |
|---|---|
| `resource_types[]` | `code`, `name`, `parents` (loại cha hợp lệ; mã phải tồn tại → 422 `MANIFEST_PARENT_UNKNOWN`), `attr_schema` |
| `permissions[]` | `type` phải tồn tại; mã sinh ra `type:action`; `description` tuỳ chọn, đổi/bỏ được qua lần nộp sau → 422 `MANIFEST_PERMISSION_UNKNOWN` nếu tham chiếu sai |
| `roles[]` | `permissions` là danh sách mã đã tồn tại; `level` số nguyên 0–1000, **bắt buộc** (cấp bậc; quy ước bắt đầu từ 1, mỗi bậc hơn kém 1); đổi `level` ở lần nộp sau thì cập nhật |

Phản hồi: `applied`, `version` (đang áp dụng), `created`, `updated`, `archived`, `removed`, `kept`, `skipped` (trùng mục có sẵn/tạo tay nên bỏ qua), các danh sách dạng `loại:mã`. Core lưu manifest, kết quả và thời điểm của bản mới nhất; Web Core đọc qua `GET /apps/{code}/manifest`.

| Việc | Hành vi |
|---|---|
| Mục tạo ra | `source = manifest`: nhãn Manifest, không sửa/xoá tay (409 `TYPE_MANAGED`, `ROLE_MANAGED`, `PERMISSION_MANAGED`); loại vẫn ngừng dùng được |
| Trùng mã với `builtin`/`custom` | Bỏ qua (`skipped`), không ghi đè, không lỗi. Được thêm quyền mới vào loại có sẵn (ví dụ `space:export`) |
| Bỏ loại khỏi manifest | `archived` (ngừng dùng) |
| Bỏ quyền khỏi manifest | Xoá |
| Bỏ vai trò khỏi manifest | Xoá, trừ khi đang được gán thì giữ (`kept`) |
| `admin` | Tự nhận mọi quyền mới |
| Nhật ký | Ghi audit `manifest.apply`; `manifest.skip` khi bị bỏ qua mà nội dung đã đổi |
| Lịch sử | Mỗi bản áp dụng thành công lưu vào `manifest_history` |

## Quản trị: `/apps/{code}/…`

Dùng bởi Web Core, JWT tài khoản Core. Đọc cần `app:view`, ghi cần `app:configure` (xem [quyền quản trị](05-web-core.md#quyền-quản-trị-trên-core)).

| Nhóm | Phương thức & đường dẫn |
|---|---|
| App | `GET /apps` · `POST /apps` `{code, name, description?, tenant_id?}` · `GET\|PATCH /apps/{code}` (`PATCH`: `name`, `description`, `status`, `access_ttl_minutes`; `GET` trả thêm `can_share`, `can_delete`) · `DELETE /apps/{code}?confirm=<mã app>` (xoá cứng, quyền `app:delete`) · `GET /apps/{code}/public` (không cần đăng nhập: `code`, `name`, `status`, `signup_mode`) |
| Tổng quan | `GET /overview?days=30` (7–90): số liệu gộp các app mình xem được (`apps`, `users`, `locked`, `new_users`, `active_users` 7 ngày, `entities`), `by_app` từng app, `daily` người đăng ký và lượt đăng nhập mỗi ngày (giờ Việt Nam) |
| Người quản lý | `GET\|POST /apps/{code}/managers` `{email}` · `DELETE …/managers/{id}` (quyền `app:share`) |
| API key | `GET /apps/{code}/keys` · `POST …/keys` `{name}` (trả `key` đầy đủ một lần) · `DELETE …/keys/{key_id}` |
| Người dùng | `GET /apps/{code}/users` · `PATCH …/users/{id}` `{status?, is_superuser?}` · `GET …/users/{id}/roles` (vai trò theo nút) · `PUT …/users/{id}/role` `{role_code\|null}` (Web Core không xoá người dùng, chỉ khoá) |
| Loại | `GET\|POST /apps/{code}/types` · `PATCH\|DELETE …/types/{type_code}` (`PATCH`: `name`, `description`, `allowed_parent_types`, `attr_schema`, `archived`) |
| Quyền | `GET\|POST …/permissions` `{type_code, action, name, description?}` · `DELETE …/permissions/{code}` |
| Vai trò | `GET\|POST …/roles` `{code, name, description?, permissions?}` · `PUT …/roles/{code}/permissions` `{permissions}` · `DELETE …/roles/{code}` |
| Chính sách | `GET\|POST …/policies` · `PATCH …/policies/{id}` `{enabled}` · `DELETE …/policies/{id}` |
| Nhật ký | `GET …/audit?limit=100` |
| Manifest | `GET …/manifest` → `{version, applied_at, body, result}` (null khi chưa nhận) · `GET …/manifest/history` (các bản đã áp dụng) · `GET …/manifest/history/{version}` |

Quy tắc theo nguồn: chỉ mục `custom` xoá được (409 `*_MANAGED` nếu không phải); quyền của vai trò `manifest` không sửa được (409 `ROLE_MANAGED`); quyền của `admin` không sửa được (409 `ROLE_ADMIN_FIXED`).

## Mã lỗi

| HTTP | Mã |
|---|---|
| 400 | `PASSWORD_WRONG`, `PASSWORD_MISMATCH`, `NO_TENANT`, `OTP_INVALID`, `CONFIRM_MISMATCH` |
| 401 | `TOKEN_MISSING`, `TOKEN_INVALID`, `SESSION_ENDED`, `LOGIN_FAILED`, `API_KEY_MISSING`, `API_KEY_INVALID` |
| 403 | `FORBIDDEN`, `ROLE_ESCALATION`, `CORE_ONLY`, `APP_PAUSED`, `ACCOUNT_LOCKED`, `EMAIL_NOT_VERIFIED` |
| 404 | `NOT_FOUND`, `APP_NOT_FOUND`, `ENTITY_NOT_FOUND`, `USER_NOT_FOUND`, `MEMBER_NOT_FOUND`, `POLICY_NOT_FOUND`, `API_KEY_NOT_FOUND` |
| 409 | `APP_CODE_TAKEN`, `EMAIL_TAKEN`, `TYPE_EXISTS`, `TYPE_IN_USE`, `TYPE_MANAGED`, `ROLE_EXISTS`, `ROLE_MANAGED`, `ROLE_ADMIN_FIXED`, `PERMISSION_EXISTS`, `MANAGER_EXISTS` |
| 422 | `VALIDATION_ERROR`, `TYPE_UNKNOWN`, `TYPE_ARCHIVED`, `PARENT_UNKNOWN`, `PARENT_REQUIRED`, `PARENT_NOT_ALLOWED`, `ROLE_UNKNOWN`, `PERMISSION_UNKNOWN`, `POLICY_SUBJECT`, `POLICY_TARGET`, `MANIFEST_PARENT_UNKNOWN`, `MANIFEST_PERMISSION_UNKNOWN` |

Thêm mã mới: khai báo ở service bằng `Conflict("MÃ", "…")` v.v. (xem [Kiến trúc](08-kien-truc-van-hanh.md#mã-nguồn-api)) và bổ sung bảng này.

## Tích hợp một ứng dụng

| Bước | Việc |
|---|---|
| 1 | Web Core: tạo app, lấy `app code`; (nếu có backend) tạo API key |
| 2 | Backend đặt `MAOX_URL`, `MAOX_APP_CODE`, `MAOX_API_KEY`; khởi động thì `PUT /service/manifest` (thử lại nếu Core chưa sẵn sàng) |
| 3 | Người dùng đăng ký và đăng nhập thẳng với Core. App khách **không** tự làm OTP hay gửi mail |
| 4 | Lấy họ tên từ Core, không làm ô nhập họ tên riêng (đổi tên bằng `PATCH /service/users/{id}` `{name}`) |
| 5 | Mỗi request: backend verify JWT bằng JWKS (cache theo `kid`, tải lại khi gặp `kid` lạ; kiểm `exp` và `app == MAOX_APP_CODE`, sai → 403), lấy `sub` làm `user_id` |
| 6 | Thao tác cần quyền: `/service/check` hoặc `/check/batch`; danh sách: `/service/accessible` hay `/entities/visible`. Thao tác nhạy cảm: thêm `/service/sessions/check` |
| 7 | Đồng bộ một chiều: app tự giữ dữ liệu (kể cả xoá mềm), gọi lên Core khi tạo, sửa, xoá cứng người dùng hay tài nguyên. Core không gọi ngược về |

Bước 3: `/auth/signup` (form phải có ô **Họ và tên** gửi kèm `name` và ô **Nhập lại mật khẩu** gửi kèm `password_confirm`) → nhập mã `/auth/verify-email` → `/auth/login` kèm `app_code`; quên mật khẩu qua `/auth/forgot-password` + `/auth/check-reset-code` + `/auth/reset-password`. Web giữ token ở cookie HttpOnly. Giao diện chỉ cần gọi các endpoint này, xử lý `EMAIL_NOT_VERIFIED` bằng cách cho nhập mã.

App chỉ có giao diện trình duyệt: bỏ bước 1 (key) và 2, dùng `/my/*` ([maox-demo](../../../maox-auth-demo/docs/README.md)).
