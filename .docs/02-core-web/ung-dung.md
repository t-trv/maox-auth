# Ứng dụng

[← Web Core](README.md) · Route: `/apps` · ✅ API: `GET /apps`, `POST /apps`

## Danh sách

Tiêu đề **Ứng dụng**, nút **Tạo ứng dụng**, ô tìm kiếm (lưu trong URL `?q=`, tìm theo tên và mã) và lưới thẻ.

Mỗi thẻ gồm: tên, mã (`app code`), nhãn **Tạm dừng** nếu app đang tắt, số người dùng và số tài nguyên. Bấm thẻ để vào tab Tài nguyên của app.

Danh sách trống: "Chưa có ứng dụng. Tạo ứng dụng đầu tiên để lấy mã và API key."

## Tạo ứng dụng

Nút **Tạo ứng dụng** mở panel phải (`?new=1`).

| Trường | Ràng buộc |
|---|---|
| Mã app | Bắt buộc, `^[a-z][a-z0-9_]*$`, **không đổi được sau khi tạo**. Người dùng đăng nhập bằng mã này |
| Tên | Bắt buộc |

Lỗi: mã đã tồn tại (409), mã sai định dạng (422).

### Server làm gì khi tạo app

1. Kiểm tra người tạo có quyền `app:create` trên tổ chức của mình (chủ tổ chức có sẵn).
2. Tạo tài nguyên loại `app` dưới tổ chức và bản ghi app trỏ tới nó.
3. Khởi tạo sẵn (`bootstrap`):
   - loại tài nguyên `space` (chứa được mục con) và `user`;
   - các quyền `space:view/create/update/delete` và `user:invite`;
   - ba vai trò `admin`, `operator`, `viewer`.

Sau khi tạo, app mới có thể dùng ngay với maox-demo: tạo space, mời người. Muốn thêm loại tài nguyên khác thì vào [tab Tài nguyên](tab-tai-nguyen.md).

## Tạm dừng

Công tắc **Cho phép đăng nhập** ở [tab Tích hợp](tab-tich-hop.md). Khi tạm dừng, người dùng của app không đăng nhập được và API key bị từ chối. Dữ liệu giữ nguyên.

## Đổi tên, xoá

| Việc | API | Trạng thái |
|---|---|---|
| Đổi tên, đổi thời hạn token | `PATCH /apps/{code}` | ✅ API · 🟡 giao diện |
| Xoá app | `DELETE /apps/{code}` | ✅ API và nút **Xoá ứng dụng** ở [tab Tích hợp](tab-tich-hop.md) |

Xoá là **xoá mềm** (đặt `deleted_at`): app ẩn khỏi danh sách và không đăng nhập được, dữ liệu vẫn còn trong DB. Nút trên giao diện đang ghi "xoá vĩnh viễn", cần sửa lại cho đúng. ⚪ Chưa có thùng rác để khôi phục (xem [câu hỏi mở](../99-cau-hoi-mo.md)).
