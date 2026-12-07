# Quản trị app và vận hành

Ký hiệu trạng thái 🟣 🟢 🟡 🔴: xem [Tổng quan](../tong-quan/00-gioi-thieu.md#ký-hiệu-trạng-thái).

Xem thêm [Web Core](../tong-quan/05-web-core.md) và [Kiến trúc và vận hành](../tong-quan/08-kien-truc-van-hanh.md).

Theo hướng đã chốt ở [Webhook và dữ liệu](03-webhook.md#hướng-đã-chốt): Core chỉ lo tài khoản, app và phân quyền; app dịch vụ đồng bộ một chiều lên Core; Core không giữ xoá mềm.

## Quản trị app

| | Hiện tại | Đề xuất | Ý kiến của anh |
|:-:|---|---|---|
| 🟣 | **Chia sẻ quyền quản lý app** (E1). Đã làm: tab Hệ thống có mục **Người quản lý**. Chủ app thêm tài khoản Web Core khác bằng email (vai trò `app_manager`) và gỡ được. Người quản lý cấu hình được app nhưng không xoá app, không thêm người quản lý khác. Người được thêm phải có tài khoản Web Core trước. API: `GET/POST /apps/{code}/managers`, `DELETE …/managers/{id}` | Xong | – |
| 🟣 | **Chế độ đăng ký theo app** (E2). Đã làm đủ: chủ app chọn **công khai**, **theo lời mời** hoặc **đóng**. Thêm API công khai `GET /apps/{code}/public` (không cần đăng nhập) trả tên, trạng thái và chế độ đăng ký để trang đăng nhập của app biết có hiện nút "Đăng ký" | Xong | – |
| 🟣 | **Xoá app** (E3). Đã đổi thành **xoá cứng**: mất hết dữ liệu của app, mã app dùng lại được. Phải gõ lại mã app để xác nhận (API cũng bắt `?confirm=<mã app>`). Quyền xoá tách riêng `app:delete`, chỉ chủ app có. Muốn ngừng tạm thời thì tắt "Cho phép đăng nhập" | Xong | – |

## Vận hành

| | Hiện tại | Đề xuất | Ý kiến của anh |
|:-:|---|---|---|
| 🟢 | **Thứ tự triển khai migration 0007** (E4). Migration này bắt buộc có họ tên khi đăng ký. Lên Core trước thì app khách cũ chưa gửi họ tên sẽ hỏng đăng ký | Đã chốt: sao lưu CSDL trước, cập nhật app khách trước, Core sau. Chi tiết: [Migration 0007](../tong-quan/07-du-lieu.md#migration-0007-bỏ-username-bắt-buộc-họ-tên) | – |
| 🟣 | **Triển khai migration 0011, 0012**. 0011 (bỏ webhook, bỏ thùng rác) **xoá cứng người đang nằm trong thùng rác** và xoá các bảng sự kiện, webhook. 0012 (xoá cứng app) **xoá cứng các app đã xoá mềm** và thêm quyền `app:delete`. Không lấy lại được | Sao lưu CSDL trước khi lên bản mới. CLB nên gỡ bộ nhận webhook `/api/v1/webhooks/maox` vì Core không gọi nữa | – |
| 🟢 | **Khoá ký token** (E5). Khoá là một file trong volume `keys`, không nằm trong CSDL. Mất file thì Core tự tạo khoá mới và **mọi người bị đăng xuất** | Đã chốt: giữ cách lưu file, luôn sao lưu volume `keys` cùng CSDL | – |
| 🟢 | **Mật khẩu CSDL** (E6). Mặc định là `maox`/`maox` | Đã chốt: production bắt buộc đổi trong `.env` trước lần chạy đầu | – |
| 🟣 | **Biến cấu hình OTP** (E7). Đã thêm `API_OTP_MAX_ATTEMPTS`, `API_OTP_RESEND_SECONDS`, `API_OTP_VERIFY_MAX_PER_HOUR` vào `docker-compose.yml` (mặc định 5, 60, 5). Giờ cả 5 biến `API_OTP_*` đổi được qua `.env` | Xong | – |
