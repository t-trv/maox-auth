# Module

Các module đã chốt hướng, xem từng tính năng xong đến đâu. Mỗi module một trang, dạng bảng.

Ký hiệu trạng thái 🟣 🟢 🟡 🔴: xem [Tổng quan](../tong-quan/00-gioi-thieu.md#ký-hiệu-trạng-thái).

| | Module | Nội dung |
|:-:|---|---|
| 🟣 | [Auth](01-auth.md) | Đăng ký, đăng nhập, refresh, quên mật khẩu, đăng xuất, chế độ đăng ký, chặn dò mật khẩu đã làm xong, test ở local. Còn để sau: khoá gửi mail production, MFA |
| 🟣 | [Phân quyền và manifest](02-phan-quyen.md) | Quyền và manifest đã làm xong, test ở local. Chính sách (IP, `allow`, gắn vai trò) để sau |
| 🟣 | [Webhook và dữ liệu](03-webhook.md) | Đã chốt đồng bộ một chiều: bỏ webhook, Core không xoá mềm, nhật ký giữ 30 ngày. Test ở local. Nút mồ côi để sau |
| 🟣 | [Quản trị app và vận hành](04-quan-tri-app.md) | Chia sẻ quyền quản lý app, xoá cứng app, biến cấu hình OTP đã làm xong, test ở local |
| 🟣 | [Tài liệu và kiểm thử](05-tai-lieu-kiem-thu.md) | Test API, test trình duyệt (Playwright), README, tài liệu đã xong |

## Nguyên tắc chung (đã thống nhất)

- Frontend app dịch vụ chỉ gọi backend của chính app đó.
- Core chỉ làm việc với backend app dịch vụ, trình duyệt end user không gọi thẳng Core.
- Backend app dịch vụ đặt access token và refresh token vào cookie httpOnly.
- Access token chỉ giữ định danh (người dùng, app, phiên, hạn), không chứa danh sách quyền. Cần quyền thì backend app gọi Core; frontend cần gì thì gọi backend app.
