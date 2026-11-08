# API /my (cho người dùng của app)

[← Tổng quan](../00-gioi-thieu.md) · Code: `api/app/domains/my/router.py` · ✅ Có test (`api/tests/test_my.py`)

## Khi nào dùng

Ứng dụng chạy phía **trình duyệt** (như [maox-demo](../03-demo/README.md)) muốn cho người dùng thao tác trực tiếp lên cây tài nguyên mà không có backend riêng và không giữ API key. Người dùng đăng nhập, rồi gọi `/my/*` bằng chính access token của mình.

Ứng dụng có backend và nghiệp vụ riêng thì dùng [Service API](service-api.md) với API key. Hai cách dùng chung một engine kiểm quyền.

| | `/my/*` | `/service/*` |
|---|---|---|
| Xác thực | Token của người dùng (`Authorization: Bearer <access token>`) | API key `mx_live_…` |
| App lấy từ đâu | Từ token | Từ API key |
| Người thao tác | Chính người dùng; mọi thao tác kiểm quyền của họ | Backend khách tự chịu trách nhiệm kiểm quyền |
| Dùng cho | Giao diện chạy ở trình duyệt | Backend của ứng dụng |

## Quy tắc chung

- Tiền tố `/api/v1/my`. Lấy token qua `POST /auth/login` (xem [Service API › API người dùng](service-api.md#4-api-người-dùng)).
- Không có quyền **xem** tài nguyên → **404** (không lộ tài nguyên có tồn tại). Xem được nhưng thiếu quyền thao tác → **403**.
- Quyền thao tác là `<loại>:<hành động>` trên tài nguyên đó, **kế thừa xuống** từ cha ([Khái niệm](../01-khai-niem.md#3-cách-tính-quyền)).

## Danh mục

| Phương thức | Đường dẫn | Mô tả |
|---|---|---|
| `GET` | `/my/resource-types` | Các loại tài nguyên của app |
| `GET` | `/my/roles` | Các vai trò của app (dùng cho ô chọn khi mời) |

## Tài nguyên

| Phương thức | Đường dẫn | Quyền cần | Mô tả |
|---|---|---|---|
| `GET` | `/my/entities` | – | Cây mình xem được. Mỗi nút kèm `caps {update, delete, invite}`; cả cây kèm `creatable` (loại tạo được bên trong) và `root_types` |
| `POST` | `/my/entities` | `<loại>:create` trên cha | Tạo. Không có `parent_id` = tạo ở gốc: ai cũng được, người tạo thành chủ và nhận vai trò `admin` |
| `GET` | `/my/entities/{id}` | `<loại>:view` | Xem một tài nguyên |
| `PATCH` | `/my/entities/{id}` | `<loại>:update` | Đổi tên, thuộc tính |
| `DELETE` | `/my/entities/{id}` | `<loại>:delete` | Xoá cùng con cháu |

## Mời và quyền truy cập

| Phương thức | Đường dẫn | Quyền cần | Mô tả |
|---|---|---|---|
| `GET` | `/my/entities/{id}/access` | `<loại>:view` | Ai có quyền: trực tiếp, kế thừa (kèm nơi gán), lời mời chờ |
| `POST` | `/my/entities/{id}/members` | `user:invite` | Mời `{email, role_code}`. Email có tài khoản → gán ngay (`kind: member`); chưa có → lời mời 14 ngày (`kind: invitation`) |
| `PATCH` | `/my/entities/{id}/members/{member_id}` | `user:invite` | Đổi vai trò `{role_code}` |
| `DELETE` | `/my/entities/{id}/members/{member_id}` | `user:invite` | Gỡ thành viên hoặc huỷ lời mời |

**Chống nâng quyền**: người mời chỉ cấp được vai trò mà mọi quyền trong đó chính họ có trên tài nguyên đó. Vi phạm → `403 ROLE_ESCALATION`.

## Lỗi

Cùng dạng với toàn hệ thống: `{"detail": {"code": "...", "message": "..."}}`. Mã thường gặp: `ENTITY_NOT_FOUND` (404), `FORBIDDEN` (403), `ROLE_ESCALATION` (403).

## Chưa có

- 🟡 `GET /apps/{code}/public` (không cần đăng nhập): tên và trạng thái app, để trang đăng nhập tra mã khi gõ.
- 🟡 Mời nhiều email trong một lần gọi.
- ⚪ Truyền IP người dùng vào `context` của chính sách (hiện chính sách theo IP không đánh giá được trên `/my`).
