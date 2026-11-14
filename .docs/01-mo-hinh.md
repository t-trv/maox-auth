# Mô hình phân quyền

Trang đặc tả khái niệm và thuật toán kiểm quyền. Bảng và cột cụ thể ở [Dữ liệu](04-du-lieu.md).

## 1. Nguyên tắc

1. **Cô lập theo app.** Mọi bảng dữ liệu có `app_id`. Khoá ngoại phức hợp `(app_id, id)` chặn gán nhầm user, vai trò, tài nguyên giữa hai app. Người dùng thuộc đúng một app: cùng email ở hai app là hai tài khoản riêng.
2. **Quyền = vai trò + vị trí trên cây.** Người dùng được gán vai trò tại một nút của cây; quyền đi xuống các nút con.
3. **Chính sách chỉ thu hẹp.** Điều kiện (giờ, thứ, IP) không bao giờ cấp thêm quyền.
4. **Không lộ sự tồn tại.** Không có quyền xem tài nguyên thì trả 404, không phải 403.

## 2. Thực thể

![Sơ đồ thực thể](images/mo-hinh-thuc-the.svg)

| Thực thể | Mô tả | Khoá đáng chú ý |
|---|---|---|
| **App** | Một ứng dụng khách. Định danh bằng `code`, không đổi sau khi tạo | `code` `^[a-z][a-z0-9_]*$`, `status` `active`\|`paused`, xoá mềm |
| **Loại tài nguyên** | Khuôn của tài nguyên (space, camera, hoá đơn…) | `is_container`, `allowed_parent_types` (NULL = dưới container nào cũng được), `attr_schema`, `archived_at` |
| **Tài nguyên** | Một nút trong cây | `parent_id` (NULL = gốc), `inherit`, `owner_user_id`, `attrs` |
| **Quyền** | Hành động nguyên tử, mã `<loại>:<hành động>` | `name` (tên hiển thị), `description` (nullable) |
| **Vai trò** | Tập quyền | `code`, `description` |
| **Gán vai trò** | `(người dùng, vai trò, nút)` | `entity_id` NULL = toàn app; `expires_at` tuỳ chọn |
| **Chính sách** | Điều kiện thu hẹp quyền | `effect`, `condition`, đối tượng áp |
| **Người dùng** | Tài khoản trong một app | `email`, `name` (họ và tên), `status`, `is_superuser` |

### Nguồn gốc (`source`)

Loại tài nguyên, quyền, vai trò đều có `source` cho biết ai tạo:

| `source` | Nhãn | Ai tạo | Sửa / xoá |
|---|---|---|---|
| `builtin` | Hệ thống | Core tự tạo khi tạo app | Không xoá |
| `manifest` | Manifest | App khách nộp manifest | Không sửa, không xoá tay (409 `*_MANAGED`). Loại tài nguyên vẫn **ngừng dùng** được |
| `custom` | Tự tạo | Quản trị viên trên Web Core | Sửa, xoá tự do (xoá loại khi chưa có tài nguyên) |

Manifest chỉ ghi lên mục `manifest`. Trùng mã với mục `builtin`/`custom` → **bỏ qua** (không lỗi, không ghi đè), mục đó hiện nhãn "Trùng, bỏ qua" ở tab Manifest.

### Mục tạo sẵn cho mỗi app

| Loại | Mục |
|---|---|
| Loại tài nguyên | `space` (container, thuộc tính `address`), `user` (chỉ để mang quyền `user:invite`, không nằm trong cây) |
| Quyền | `space:view`, `space:create`, `space:update`, `space:delete`, `user:invite` |
| Vai trò | `admin` (mọi quyền, kể cả quyền tạo sau), `operator` (`*:view`, `*:create`), `viewer` (`*:view`) |

Tạo loại `X` **trên Web Core** còn sinh sẵn `X:view|create|update|delete` (nguồn Tự tạo); `operator` nhận `view`,`create`, `viewer` nhận `view`, `admin` nhận tất cả. Loại do manifest khai báo thì quyền do manifest khai báo, không tự sinh.

### Super User

`users.is_superuser = true`: người đó có **mọi quyền trong app của mình**, không cần gán vai trò. Chính sách `deny` vẫn chặn được. Chủ app đặt cờ này ở tab Người dùng. Khác `admin`: `admin` là vai trò gán theo nút nên có thể giới hạn trong một nhánh; Super User luôn toàn app.

## 3. Cây và kế thừa

- Quyền gán tại nút N có hiệu lực tại N và mọi con cháu, **dừng** ở nút có `inherit = false` (nút đó và nhánh dưới chỉ nhận quyền gán trực tiếp từ chính nó trở xuống).
- Quyền chỉ đi xuống, không đi lên cha hay sang nút cùng cấp.
- Gán `entity_id = NULL` = hiệu lực toàn app, mọi nút.
- Nút gốc do người dùng tạo: người đó thành `owner_user_id` và được gán vai trò `admin` trên nút.

![Ví dụ kế thừa quyền trên cây](images/cay-ke-thua.svg)

## 4. Thuật toán kiểm quyền

Câu hỏi: *người dùng U có quyền P trên nút E không?* (E rỗng = kiểm cấp app)

1. **Điều kiện cần**: U `active`; P tồn tại trong app của U.
2. **Vai trò** (hàm SQL `rbac_check`): U là Super User, **hoặc** có lần gán còn hạn, vai trò chứa P, phạm vi là toàn app hoặc một nút trong `entity_scope(E)` (E và tổ tiên, đi ngược dừng khi gặp `inherit = false`).
3. **Chính sách** (`access/engine.py`): lấy chính sách đang bật nhắm tới U (theo người, hoặc theo vai trò U đang được gán còn hạn, hoặc mọi người) và khớp P (rỗng = mọi quyền). Một chính sách **chặn** nếu:
   - `deny` có điều kiện **đúng** (điều kiện rỗng = luôn đúng);
   - `allow` có điều kiện **sai**.

   Chính sách chặn có hiệu lực với E khi nó không gắn nút (toàn app) hoặc nút của nó nằm trong `entity_scope(E)` (E hoặc tổ tiên của E, tức chính sách gắn nút X áp lên X và cây con).

Kết quả = (2) và không bị (3) chặn.

Kiểm cấp app (E rỗng): chỉ chính sách không gắn nút mới chặn được.

### Liệt kê (`list_accessible`)

Trả mọi nút U có quyền P (lọc theo loại) bằng một truy vấn đệ quy đi xuôi từ nơi được gán xuống cây con; sau đó áp chính sách từng nút. Dùng để dựng cây "những gì tôi xem được" mà không phải check từng nút.

## 5. Chính sách

| Trường | Ý nghĩa |
|---|---|
| `effect` | `deny` chặn khi điều kiện đúng; `allow` chỉ cho khi điều kiện đúng |
| Đối tượng | `role_id` hoặc `user_id` (không cả hai); cả hai trống = mọi người |
| `entity_id` | Giới hạn trong nút này và cây con; trống = toàn app |
| `permissions` | Danh sách mã quyền; trống = mọi quyền |
| `condition` | `{"all"\|"any": [rule…]}`; rỗng = luôn đúng |
| `enabled` | Tắt/bật không cần xoá |

Rule: `{"attr": "time"|"weekday"|"ip", "op": …, "value": […]}`

| `attr` | `op` | `value` |
|---|---|---|
| `time` | `between`, `not_between` | `["HH:MM","HH:MM"]`, nửa mở `[a,b)`, hỗ trợ qua nửa đêm; múi giờ `API_POLICY_TZ` |
| `weekday` | `in`, `not_in` | số 1 (Thứ 2) … 7 (CN) |
| `ip` | `in`, `not_in` | danh sách CIDR |

Dữ liệu ngữ cảnh lấy từ `context` của request (`ip`, `time`); thiếu dữ liệu (không có IP) → rule **sai**. `/my/*` hiện chưa truyền IP (⚪).

## 6. Chống leo quyền

Mời hoặc đổi vai trò thành viên trên nút N chỉ hợp lệ khi người thao tác có `user:invite` trên N **và** có mọi quyền trong vai trò được cấp (trên N). Vi phạm → 403 `ROLE_ESCALATION`. Qua `/service` thì tham số `by_user_id` bật kiểm này; không truyền tức service tự chịu trách nhiệm.

## 7. Thành viên và lời mời

Thêm người vào nút N với một vai trò, theo email:
- Email đã có tài khoản trong app → gán ngay (`kind: member`).
- Chưa có → tạo lời mời hiệu lực 14 ngày (`kind: invitation`); tự nhận (gán vai trò, xoá lời mời) khi họ đăng ký hoặc đăng nhập. Core chưa gửi email.
