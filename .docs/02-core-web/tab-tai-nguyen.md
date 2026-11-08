# Tab Tài nguyên

[← Web Core](README.md) · Route: `/apps/:code/types` · ✅ API: `/apps/{code}/types`

## Mục đích

Khai báo các **loại tài nguyên** (resource type) mà app quản lý và phân quyền được: space, camera, hoá đơn… Mọi tài nguyên thật do người dùng tạo trong app (xem [maox-demo](../03-demo/tai-nguyen.md)) đều thuộc một loại ở đây.

## Loại có sẵn

Mỗi app có sẵn 2 loại (nguồn **Hệ thống**, không xoá được):

- **space**: chứa được tài nguyên con, lồng nhau như thư mục. Quyền gán trên space kế thừa xuống mọi thứ bên trong. Có thuộc tính `address`.
- **user**: chỉ để mang quyền `user:invite`. Không nằm trong cây.

## Bảng

Bảng chỉ để **xem tóm tắt**. Muốn xem đầy đủ, bấm vào tên loại để mở panel chi tiết bên phải.

| Cột | Nội dung |
|---|---|
| Loại tài nguyên | Tên (đậm) và mã bên dưới, ví dụ `bill`. Mã là tiền tố của mã quyền (`bill:view`). Bấm vào để mở chi tiết |
| Đặc điểm | Nhãn **chứa con**, **Ngừng dùng**; "—" nếu không có |
| Nguồn | **Hệ thống**, **Manifest** hoặc **Tự tạo** (xem [3 nguồn](../01-khai-niem.md#nguồn-gốc-source)) |
| Thuộc tính | Số thuộc tính của loại |
| Quyền | Số quyền của loại |
| ⋮ | **Ngừng dùng** / **Dùng lại**; **Xoá** (chỉ hiện với loại **Tự tạo**) |

### Panel chi tiết

Chỉ để xem, gồm: mã, nguồn, đặc điểm, **Nằm trong** (các loại cha hợp lệ; trống nghĩa là "Đặt ở đâu cũng được"), **Thuộc tính** (nhãn kèm mã, ví dụ Hạn chót (deadline)), **Quyền** (tên kèm mã đầy đủ, ví dụ Xem (space:view)). Ngừng dùng và xoá làm ở menu ⋮.

### Quy tắc theo nguồn

- **Hệ thống**: không xoá được.
- **Manifest**: không sửa, không xoá tay (lỗi 409 `TYPE_MANAGED`). Chỉ **Ngừng dùng** / **Dùng lại** được. Xem [Service API › Manifest](../04-tich-hop/service-api.md#2-manifest).
- **Tự tạo**: sửa và xoá được (xoá khi chưa có tài nguyên thuộc loại này).

**Ngừng dùng**: loại không tạo mới được nữa, tài nguyên đang có giữ nguyên. **Dùng lại** để mở lại.

## Thêm loại

Nút **Thêm loại** mở panel phải.

| Trường | Bắt buộc | Mô tả |
|---|---|---|
| Mã | ✔ | `^[a-z][a-z0-9_]*$`. Không đổi được sau khi tạo |
| Tên | ✔ | |
| Nằm trong | – | Mã các loại cha, cách nhau bằng dấu phẩy. Trống = không giới hạn |
| Thuộc tính | – | `mã:Nhãn` cách nhau bằng dấu phẩy, ví dụ `deadline:Hạn chót, status:Trạng thái`. Đều là text |
| Là container | – | Tích nếu loại này chứa được tài nguyên con (như space) |

### Quyền được tạo sẵn ✅

Thêm loại xong, server tự tạo 4 quyền `<mã>:view`, `<mã>:create`, `<mã>:update`, `<mã>:delete` (nguồn tuỳ chỉnh) và gán:

| Vai trò | Quyền được gán |
|---|---|
| `admin` | Tất cả (tự nhận) |
| `operator` | `view`, `create` |
| `viewer` | `view` |

Nhờ vậy loại mới dùng được ngay: người có `<mã>:create` trên một space thì tạo được loại này trong space đó. Muốn tách quyền khác (ví dụ chỉ vài vai trò được xoá) thì chỉnh trong [tab Quyền](tab-phan-quyen.md).

🟡 Chưa có ô chọn bớt quyền khi tạo, và chưa có **quyền dự phòng** `space:<hành động>`. Loại tạo trước khi có tính năng này (không có quyền) cần tạo quyền tay, hoặc xoá tạo lại nếu chưa có tài nguyên.

## Chưa có

- ⚪ Sửa tên, loại cha của loại đã tạo (hiện phải xoá tạo lại).
- ⚪ Thuộc tính có kiểu số, danh sách chọn, bắt buộc (hiện chỉ là text).
