# Web Core

[← Tổng quan](../00-gioi-thieu.md) · Cổng **5180** · Next.js, thư mục `web/`

Trang quản trị của maox-auth. Chủ ứng dụng tạo app, khai báo cấu hình phân quyền cho app đó và theo dõi người dùng.

## Màn hình

| Màn | Route | Tài liệu | Trạng thái |
|---|---|---|---|
| Đăng nhập, đăng ký | `/login`, `/signup` | [dang-nhap-dang-ky.md](dang-nhap-dang-ky.md) | ✅ |
| Danh sách ứng dụng, tạo ứng dụng | `/apps` | [ung-dung.md](ung-dung.md) | ✅ |
| Hồ sơ, đổi mật khẩu | `/profile` | [dang-nhap-dang-ky.md](dang-nhap-dang-ky.md#hồ-sơ) | ✅ |
| Chi tiết ứng dụng | `/apps/:code/:tab` | bên dưới | ✅ |

## Các tab trong một ứng dụng

| Tab | `:tab` | Làm gì | Tài liệu | Trạng thái |
|---|---|---|---|---|
| Tổng quan | `overview` | Số người dùng, tài nguyên, vai trò, quyền; mã, mô tả, ngày tạo | bên dưới | ✅ |
| Người dùng | `users` | Xem người dùng, khoá, gán vai trò toàn app | [tab-nguoi-dung.md](tab-nguoi-dung.md) | ✅ |
| Tài nguyên | `types` | Khai báo loại tài nguyên | [tab-tai-nguyen.md](tab-tai-nguyen.md) | ✅ |
| Vai trò | `roles` | Danh sách vai trò, nguồn, số quyền | [tab-phan-quyen.md](tab-phan-quyen.md) | ✅ |
| Quyền | `permissions` | Bảng chọn quyền cho từng vai trò | [tab-phan-quyen.md](tab-phan-quyen.md) | ✅ |
| Chính sách | `policies` | Thu hẹp quyền theo giờ, IP | [tab-chinh-sach.md](tab-chinh-sach.md) | ✅ |
| Nhật ký | `audit` | Ai đã đổi gì | [tab-nhat-ky.md](tab-nhat-ky.md) | ✅ |
| Tích hợp | `integration` | Bật/tắt đăng nhập, API key | [tab-tich-hop.md](tab-tich-hop.md) | ✅ |

**Tổng quan** có 4 ô số liệu (bấm vào thì chuyển sang tab tương ứng) và khung thông tin của app.

Mở `/apps/:code` không kèm tab thì vào tab Tổng quan.

## Bố cục chung

Thanh bên trái 232px (điện thoại: thanh dưới), nội dung rộng tối đa 1200px. Trong một app, các tab nằm ngang dưới tiêu đề; có đường dẫn "Ứng dụng / tên app" phía trên. Bảng chỉ hiện thông tin tóm tắt, chi tiết mở ở panel phải. Tạo mới là nút "Thêm …" mở panel trượt từ phải. Bảng có cột hành động ⋮ mở dropdown. Chi tiết: [Giao diện](../05-ky-thuat/giao-dien.md).

## Quyền của người dùng Web Core

Tài khoản Core thấy các app mà mình tạo. ⚪ Chưa có chia sẻ quyền quản lý app cho tài khoản Core khác (xem [câu hỏi mở](../99-cau-hoi-mo.md)).
