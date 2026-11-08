# Mô hình phân quyền

Trang này giải thích các khái niệm và cách Maox Auth quyết định một người dùng có quyền hay không. Lược đồ bảng đầy đủ ở [Cơ sở dữ liệu](05-ky-thuat/co-so-du-lieu.md).

## 1. Cô lập giữa các ứng dụng

Mọi bảng dữ liệu đều có cột `app_id`. Các khoá ngoại phức hợp `(app_id, id)` bảo đảm không thể gán nhầm người dùng, vai trò hay tài nguyên giữa hai ứng dụng khác nhau. Người dùng cũng thuộc về một ứng dụng: cùng một email ở hai ứng dụng là hai tài khoản riêng.

## 2. Khái niệm

### Loại tài nguyên (`resource_types`)

Khuôn mẫu mô tả một kiểu tài nguyên trong ứng dụng.

| Trường | Ý nghĩa |
|---|---|
| `code` | Định danh, ví dụ `space`, `camera`, `product` |
| `is_container` | `true`: có thể chứa tài nguyên con. `false`: nút lá |
| `allowed_parent_types` | Các loại cha hợp lệ. `NULL`: nằm dưới mọi container |
| `attr_schema` | Khai báo thuộc tính mở rộng (giá, địa chỉ, URL…) |
| `archived_at` | Ngừng dùng: không tạo mới được nhưng dữ liệu cũ vẫn giữ |
| `source` | Nguồn gốc: `builtin` (có sẵn), `manifest` (do ứng dụng khai báo), `custom` (tạo tay trên Core) |

### Nguồn gốc (`source`)

Loại tài nguyên, quyền và vai trò đều có `source`, cho biết **ai tạo ra** mục đó. Có đúng 3 nguồn:

| `source` | Nhãn trên Web Core | Ai tạo | Sửa và xoá |
|---|---|---|---|
| `builtin` | Hệ thống | Hệ thống tự tạo khi tạo app (`space`, `user`, `admin`, `operator`, `viewer`…) | Không xoá được |
| `manifest` | Manifest | App khách gửi lên qua [manifest](04-tich-hop/service-api.md#2-manifest) | Sửa ở manifest, không sửa hay xoá tay trên Core (lỗi 409 `*_MANAGED`). Vẫn **ngừng dùng** được |
| `custom` | Tự tạo | Người quản trị tạo tay trên Web Core | Sửa và xoá tự do |

Manifest chỉ ghi đè các mục `manifest`; gặp mục `builtin` hoặc `custom` trùng mã thì báo xung đột 409, không ghi đè.

### Tài nguyên (`entities`)

Đối tượng cụ thể, tổ chức thành cây.

- `type_id`: loại của tài nguyên.
- `parent_id`: tài nguyên cha. `NULL` nghĩa là nút gốc.
- `inherit`: `true` (mặc định) cho phép kế thừa quyền từ cha; `false` chặn kế thừa tại nút này.
- `owner_user_id`: người tạo nút gốc, được tự động gán vai trò `admin`.

### Quyền (`permissions`)

Quyền nguyên tử, đặt tên theo dạng `<loại>:<hành động>`, ví dụ `camera:view`, `space:create`, `user:invite`.

Loại `user` là ngoại lệ: nó chỉ tồn tại để mang quyền `user:invite`. Dữ liệu người dùng nằm ở bảng `users`, không nằm trong cây tài nguyên.

### Vai trò (`roles`)

Tập hợp các quyền. Mỗi ứng dụng luôn có ba vai trò có sẵn:

| Vai trò | Quyền |
|---|---|
| `admin` | Toàn bộ quyền của ứng dụng (tự động nhận quyền mới) |
| `operator` | Các quyền `view` và `create` |
| `viewer` | Chỉ các quyền `view` |

Ứng dụng khách có thể khai báo thêm vai trò qua [manifest](04-tich-hop/service-api.md).

### Gán vai trò (`role_assignments`)

Bộ ba `(người dùng, vai trò, phạm vi)` kèm thời hạn tuỳ chọn `expires_at`.

- **Toàn ứng dụng**: `entity_id IS NULL`. Người dùng có quyền trên mọi tài nguyên.
- **Theo nhánh cây**: `entity_id = X`. Người dùng có quyền trên X và mọi tài nguyên con cháu, dừng ở nút có `inherit = false`.

### Chính sách (`policies`)

Chỉ dùng để **thu hẹp** quyền, không cấp thêm quyền ngoài vai trò. Một chính sách có thể nhắm tới một vai trò hoặc một người dùng, một tài nguyên (và cây con) và một danh sách quyền (để trống là mọi quyền). Điều kiện hỗ trợ khung giờ (`time`), thứ trong tuần (`weekday`) và dải IP (`ip`).

| `effect` | Ý nghĩa |
|---|---|
| `deny` | Điều kiện đúng thì chặn, kể cả superuser. Để trống điều kiện là chặn vô điều kiện |
| `allow` | Chỉ cho phép khi điều kiện đúng, ngược lại chặn |

## 3. Cách tính quyền

Câu hỏi: *người dùng U có quyền P trên tài nguyên E không?*

1. U phải ở trạng thái `active`, và quyền P phải tồn tại trong ứng dụng.
2. U là `is_superuser`, **hoặc** có một lần gán vai trò còn hạn, vai trò đó chứa P, và phạm vi gán là toàn ứng dụng hoặc một tổ tiên của E (đi ngược từ E lên gốc, dừng khi gặp nút `inherit = false`).
3. Sau đó áp **chính sách** đang bật nhắm tới U, vai trò của U hoặc phạm vi của E: một chính sách `deny` có điều kiện đúng thì chặn, một chính sách `allow` có điều kiện sai cũng chặn. Điều kiện (giờ, thứ, IP) lấy từ ngữ cảnh của request.

Bước 1 và 2 là hàm SQL `entity_scope`, `rbac_check`, `list_accessible`; bước 3 do `access/engine.py` đảm nhiệm (xem [Cơ sở dữ liệu](05-ky-thuat/co-so-du-lieu.md#hàm-sql)).

### Ví dụ

```
space "Cửa hàng Minh Anh"            ← An được gán vai trò store_manager tại đây
 ├── product "Áo thun"               ← An kế thừa: có product:update
 └── product "Quần jean" (inherit=false)  ← An không có quyền, trừ khi được gán trực tiếp
```

### Liệt kê nhanh tài nguyên được phép

`list_accessible` trả về toàn bộ `entity_id` mà người dùng có quyền P chỉ trong một truy vấn, tránh phải gọi kiểm tra cho từng tài nguyên. Dùng khi hiển thị danh sách (ví dụ "các cửa hàng của tôi").
