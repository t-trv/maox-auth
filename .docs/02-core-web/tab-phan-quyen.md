# Tab Vai trò và tab Quyền

[← Web Core](README.md) · Route: `/apps/:code/roles` (Vai trò) và `/apps/:code/permissions` (Quyền) · ✅ API: `/apps/{code}/roles`, `/apps/{code}/permissions`

## Mục đích

Quản lý **quyền** và **vai trò** của app, và chọn mỗi vai trò có những quyền nào. Vai trò sau đó được gán cho người dùng ([tab Người dùng](tab-nguoi-dung.md) cho toàn app, [maox-demo](../03-demo/moi-nguoi-dung.md) cho từng tài nguyên).

## Bố cục

- **Tab Vai trò**: bảng các vai trò gồm Vai trò (tên), Mã, **Nguồn**, Số quyền; nút **Thêm vai trò**; menu ⋮ xoá (chỉ vai trò **Tự tạo**).
- **Tab Quyền**: ô tìm kiếm (theo tên, mã hoặc mô tả, lưu trong URL `?q=`), nút **Thêm quyền**, và **bảng ma trận**. Mỗi hàng là một quyền, nhóm theo loại tài nguyên (tiêu đề nhóm ghi số quyền); cột đầu là tên hiển thị (đậm) và mã `loại:hành động` bên dưới; mỗi cột còn lại là một vai trò (tên vai trò), ô là checkbox.

### Chi tiết quyền

Bấm vào tên quyền để mở panel bên phải (chỉ để xem):

| Mục | Nội dung |
|---|---|
| Tên hiển thị | Tên người đọc được, ví dụ "Xem space" |
| Mã quyền | `loại:hành động`, ví dụ `space:view` |
| Loại tài nguyên | Tên loại mà quyền thuộc về |
| Nguồn | Hệ thống, Manifest hoặc Tự tạo |
| Mô tả | Không bắt buộc; trống thì ghi "Chưa có mô tả" |
| Vai trò | Các vai trò đang có quyền này (`admin` luôn có) |

Quyền **Tự tạo** có thêm nút **Xoá quyền** trong panel.

## Chọn quyền cho vai trò

Tích hoặc bỏ tích là **lưu ngay** (`PUT /apps/{code}/roles/{role}/permissions`), không có nút Lưu. Lỗi thì hiện ngay dưới ô.

Cột `admin` bị khoá: admin luôn có mọi quyền, kể cả quyền mới. Cột của vai trò **Manifest** cũng bị khoá: quyền của vai trò đó sửa ở manifest (lỗi 409 `ROLE_MANAGED` nếu gọi API).

## Thêm quyền

Nút **Thêm quyền** mở panel phải.

| Trường | Bắt buộc | Mô tả |
|---|---|---|
| Loại (mã) | ✔ | Phải là loại đã có ở [tab Tài nguyên](tab-tai-nguyen.md) |
| Hành động | ✔ | `^[a-z][a-z0-9_]*$`, ví dụ `export` |
| Tên hiển thị | ✔ | Ví dụ "Xuất hoá đơn" |
| Mô tả | – | Giải thích quyền dùng để làm gì |

Mã quyền = `<loại>:<hành động>`. Quyền mới tự vào vai trò `admin`; các vai trò khác thì tích tay trong bảng.

> Quyền tuỳ chỉnh chỉ có tác dụng khi code ứng dụng kiểm tra đúng mã đó. Với các thao tác cơ bản (tạo, xem, sửa, xoá tài nguyên) thì maox-demo tự kiểm `<loại>:view|create|update|delete`.

## Thêm vai trò

Nút **Thêm vai trò**: mã (`^[a-z][a-z0-9_]*$`) và tên. Vai trò mới bắt đầu trống, tích quyền trong bảng.

## Nguồn và xoá

Vai trò và quyền cũng có 3 nguồn (xem [Khái niệm](../01-khai-niem.md#nguồn-gốc-source)). Chỉ mục **Tự tạo** (`source = custom`) xoá được. Mục **Hệ thống** (`admin`, `operator`, `viewer`, `space:*`, `user:invite`) và mục **Manifest** không có nút xoá (lỗi 409 `*_MANAGED`).

## Vai trò có sẵn

| Mã | Tên | Quyền |
|---|---|---|
| `admin` | Quản trị viên | Tất cả |
| `operator` | Vận hành | Các quyền `view` và `create` |
| `viewer` | Người xem | Các quyền `view` |
