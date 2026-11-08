# Tích hợp ứng dụng khách

Trang này dành cho nhà phát triển ứng dụng khách: cách xác thực người dùng, khai báo phân quyền bằng manifest và gọi service API.

## 1. Tổng quan

```
Trình duyệt ──đăng nhập──► Maox Auth ──JWT──► Web ứng dụng (cookie HttpOnly)
Web ứng dụng ──Bearer JWT──► Backend ứng dụng khách ──API key──► Maox Auth /service/*
                                    │
                                    └──► CSDL riêng của ứng dụng
```

Trang này nói về nhóm **Service** dành cho ứng dụng có backend riêng. Ứng dụng chỉ có giao diện trình duyệt thì dùng nhóm `/my`, xem [API /my](api-my.md).

Maox Auth có bốn nhóm API, mỗi nhóm một kiểu xác thực:

| Nhóm | Đường dẫn | Xác thực | Dành cho |
|---|---|---|---|
| Người dùng | `/auth/*`, `/me` | JWT của người dùng | Đăng ký, đăng nhập, hồ sơ, đổi mật khẩu |
| Người dùng của app | `/my/*` | JWT của người dùng | Cây tài nguyên, mời người (xem [API /my](api-my.md)) |
| Quản trị | `/apps/{code}/…` | JWT của tài khoản Core | Trang quản trị Core |
| **Service** | `/service/*` | **API key** `mx_live_…` | **Backend ứng dụng khách** |

Backend ứng dụng khách dùng hai loại thông tin:

| Thông tin | Dùng để | Nơi lấy |
|---|---|---|
| **JWT của người dùng** (RS256) | Biết người gọi là ai | Người dùng đăng nhập tại Maox Auth; backend xác minh bằng JWKS tại `/.well-known/jwks.json` |
| **API key** | Backend tự gọi `/service/*` | Tab **Tích hợp** của ứng dụng trên Core |

Cấu hình tối thiểu của backend:

```
MAOX_URL=http://api:8010        # địa chỉ Maox Auth
MAOX_APP_CODE=my_app            # mã ứng dụng
MAOX_API_KEY=mx_live_...        # API key
```

Backend nên kiểm tra claim `app` của JWT bằng `MAOX_APP_CODE` và từ chối token của ứng dụng khác (403).

### Luồng xử lý một request

1. Web gửi request lên backend khách kèm `Authorization: Bearer <JWT>`.
2. Backend đọc `kid` trong header của JWT, lấy khoá công khai đúng `kid` từ JWKS (đã cache), rồi kiểm tra chữ ký, hạn `exp` và claim `app`.
3. Hợp lệ thì lấy `sub` làm `user_id`, **không cần gọi Maox Auth**.
4. Mỗi thao tác cần phân quyền, backend gọi `POST /service/check` (hoặc `/service/check/batch`, `/service/accessible`).

| Cần biết | Cách | Tần suất |
|---|---|---|
| Token đúng và còn hạn | JWKS, kiểm tra tại chỗ | Mỗi request |
| Người này được làm việc X trên tài nguyên Y | `POST /service/check` | Mỗi thao tác cần quyền |
| Phiên chưa bị thu hồi, tài khoản chưa bị khoá | `POST /service/sessions/check` | Thao tác nhạy cảm |

Backend cache JWKS và chỉ tải lại khi gặp `kid` lạ (ví dụ sau khi Maox Auth xoay khoá).

## 2. Manifest

Manifest mô tả phần phân quyền của ứng dụng. Backend gửi nó mỗi lần khởi động:

```
PUT /api/v1/service/manifest
Authorization: Bearer mx_live_...
```

```json
{
  "version": "1",
  "resource_types": [
    {"code": "product", "name": "Sản phẩm", "parents": ["space"],
     "attr_schema": [{"key": "price", "label": "Giá"}]}
  ],
  "permissions": [
    {"type": "product", "action": "view", "name": "Xem sản phẩm"}
  ],
  "roles": [
    {"code": "cashier", "name": "Thu ngân", "permissions": ["space:view", "product:view"]}
  ]
}
```

| Trường | Mô tả |
|---|---|
| `resource_types[].parents` | Các loại cha hợp lệ |
| `permissions[]` | Quyền `<type>:<action>`; `type` phải tồn tại. Có `name` (tên hiển thị) và `description` (mô tả, không bắt buộc) |
| `roles[].permissions` | Danh sách mã quyền; mỗi quyền phải tồn tại |

Phản hồi liệt kê số lượng mục `created`, `updated`, `archived`, `removed`, `kept`.

### Quy tắc áp dụng

- **Idempotent**: gửi lại cùng nội dung cho cùng kết quả, nên có thể gửi mỗi lần khởi động. Nên thử lại nếu Maox Auth chưa sẵn sàng.
- **Nguồn gốc**: mục tạo ra có `source = manifest`. Core hiển thị nhãn **Manifest** nhưng không cho sửa hoặc xoá tay (lỗi `409 *_MANAGED`); chỉ ngừng dùng loại được. Mục tạo tay trên Core không bị manifest đụng tới.
- **Xung đột**: trùng mã với mục có sẵn (`space`, `admin`…) hoặc mục tạo tay trả `409 MANIFEST_CONFLICT`.
- **Tham chiếu sai**: loại cha, loại của quyền hoặc quyền của vai trò không tồn tại trả `422`.
- **Bỏ mục khỏi manifest**:
  - loại tài nguyên → lưu trữ (`archived`);
  - quyền → xoá;
  - vai trò → xoá, trừ khi đang được gán cho người dùng thì giữ lại (`kept`).
- **Vai trò `admin`** tự động nhận mọi quyền mới.
- **Mở rộng loại có sẵn**: được phép thêm quyền vào loại có sẵn, ví dụ `space:export`.
- Mỗi lần áp dụng ghi một bản ghi audit `manifest.apply`.

## 3. Service API

Mọi endpoint dưới `/api/v1/service`, xác thực bằng `Authorization: Bearer mx_live_…`. Service là "người có toàn quyền" trong app của nó nhưng chỉ đụng được dữ liệu của đúng app sở hữu key. Vì vậy **backend khách phải tự kiểm tra quyền của người dùng** (bằng `/service/check`) trước khi gọi các endpoint ghi.

### Kiểm tra quyền

| Phương thức | Đường dẫn | Mô tả |
|---|---|---|
| `POST` | `/service/check` | Người dùng có quyền P trên tài nguyên E không |
| `POST` | `/service/check/batch` | Nhiều kiểm tra trong một lần gọi, kết quả theo đúng thứ tự |
| `POST` | `/service/accessible` | Toàn bộ tài nguyên người dùng có quyền P (lọc theo loại) |
| `POST` | `/service/sessions/check` | Phiên còn hiệu lực hay đã bị thu hồi |
| `GET` | `/service/whoami` | Ứng dụng ứng với API key |

Thân request có thể kèm `context` (`ip`, `time`) để đánh giá [chính sách](../01-khai-niem.md#chính-sách-policies).

Quy ước phản hồi của backend khách:

- Không có quyền thực hiện → `403`.
- Không có quyền xem tài nguyên → `404`, để không lộ sự tồn tại của tài nguyên.

### Danh mục

| Phương thức | Đường dẫn | Mô tả |
|---|---|---|
| `PUT` | `/service/manifest` | Nộp manifest |
| `GET` | `/service/types` | Các loại tài nguyên của app |
| `GET` | `/service/roles` | Các vai trò của app, kèm danh sách quyền |

### Tài nguyên và thành viên

Backend khách tạo và quản lý tài nguyên (cửa hàng, thư mục…) qua service API. Ứng dụng không có backend riêng thì để người dùng tự thao tác qua [API /my](api-my.md).

| Phương thức | Đường dẫn | Mô tả |
|---|---|---|
| `POST` | `/service/entities` | Tạo tài nguyên. Với nút gốc, truyền `owner_user_id` để người đó thành chủ (vai trò `admin`) |
| `GET`, `PATCH`, `DELETE` | `/service/entities/{id}` | Xem, đổi tên và thuộc tính, xoá cùng cây con |
| `GET`, `POST` | `/service/entities/{id}/members` | Xem, thêm thành viên với một vai trò |
| `DELETE` | `/service/entities/{id}/members/{member_id}` | Gỡ thành viên hoặc lời mời |
| `POST` | `/service/entities/visible` | Cây tài nguyên người dùng xem được, mỗi nút kèm cờ `update`, `delete`, `invite` và các loại tạo được bên trong (`creatable`), cộng `root_types`. Một lệnh, dùng cho màn trình quản lý |
| `GET` | `/service/entities/{id}/access` | Ai có quyền trên tài nguyên: gán trực tiếp, kế thừa từ tổ tiên (kèm nơi gán), lời mời đang chờ |
| `PATCH` | `/service/entities/{id}/members/{member_id}` | Đổi vai trò của thành viên hoặc lời mời |

`POST` và `PATCH` của `/members` nhận thêm `by_user_id` (tuỳ chọn): người đang thao tác. Có thì Core kiểm `user:invite` trên tài nguyên và **chống leo quyền**, không cho cấp vai trò chứa quyền mà người đó không có (`403 ROLE_ESCALATION`). Không có thì Core coi service tự chịu trách nhiệm.

Thêm thành viên bằng email: nếu email đã có tài khoản thì gán vai trò ngay (`kind: member`); chưa có thì tạo lời mời hiệu lực 14 ngày (`kind: invitation`), tự nhận khi họ đăng ký hoặc đăng nhập.

Quy trình tạo tài nguyên có dữ liệu nghiệp vụ:

1. Gọi `POST /service/entities` để lấy `entity_id`.
2. Ghi dòng nghiệp vụ vào CSDL riêng, kèm `entity_id`.
3. Nếu bước 2 lỗi, gọi `DELETE /service/entities/{id}` để huỷ bước 1.

### Tài khoản

Dùng để tạo tài khoản nội bộ không có email (ví dụ nhân viên cửa hàng đăng nhập bằng tên đăng nhập). Quy ước đặt tên (ví dụ `cuahang.thungan1`) do backend khách quyết định.

| Phương thức | Đường dẫn | Mô tả |
|---|---|---|
| `POST` | `/service/users` | Tạo tài khoản có `email` hoặc `username` cùng `password`; `must_change_password` đánh dấu cần đổi mật khẩu |
| `GET` | `/service/users/{id}` | Xem tài khoản |
| `PATCH` | `/service/users/{id}` | Đổi `name`, `status` (`active`, `locked`), `is_superuser`, đặt lại `password` |
| `DELETE` | `/service/users/{id}` | Xoá tài khoản |

Khoá tài khoản hoặc đặt lại mật khẩu sẽ đăng xuất mọi phiên của tài khoản đó.

## 4. API người dùng

Người dùng đăng nhập trực tiếp với Maox Auth, thường qua một web server-first giữ token trong cookie HttpOnly.

| Phương thức | Đường dẫn | Mô tả |
|---|---|---|
| `POST` | `/auth/signup` | Đăng ký vào một app (`app_code`, `email`, `password`) |
| `POST` | `/auth/login` | Trả `access_token`, `refresh_token`, `expires_in` |
| `POST` | `/auth/refresh` | Đổi refresh token lấy cặp token mới (xoay vòng) |
| `POST` | `/auth/logout` | Thu hồi phiên |
| `GET` | `/me` | Hồ sơ |
| `POST` | `/me/password` | Đổi mật khẩu; các phiên khác bị đăng xuất |

Refresh token xoay vòng: mỗi lần refresh nhận token mới, token cũ vẫn dùng được thêm 30 giây (để hai tab refresh cùng lúc không lỗi). Dùng lại token cũ sau khoảng đó bị coi là bị lộ và thu hồi cả phiên.

## 5. Lỗi

Mọi lỗi có dạng:

```json
{"detail": {"code": "MANIFEST_CONFLICT", "message": "..."}}
```
