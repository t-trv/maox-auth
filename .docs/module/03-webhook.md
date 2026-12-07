# Webhook và dữ liệu

Ký hiệu trạng thái 🟣 🟢 🟡 🔴: xem [Tổng quan](../tong-quan/00-gioi-thieu.md#ký-hiệu-trạng-thái).

## Hướng đã chốt

**Core chỉ lo:** tài khoản người dùng (đăng ký, đăng nhập), app, và phân quyền người dùng trong app hoặc theo nút. Trên Web Core, tài nguyên **chỉ xem**; chỉ làm việc phân quyền trên đó.

**App dịch vụ tự lo:** tài nguyên và dữ liệu người dùng theo nghiệp vụ của mình.

**Đồng bộ một chiều: app dịch vụ → Core.** App dịch vụ đẩy lên Core phần cần cho phân quyền (người dùng, nút tài nguyên). Core không tự thay đổi dữ liệu của app nên không có gì phải báo ngược về: **bỏ webhook**.

| Tình huống | Cách chạy |
|---|---|
| Đăng ký | App dịch vụ gọi Core → Core tạo người dùng, trả `user_id` → app dịch vụ lưu lại theo nghiệp vụ |
| Xoá mềm | Chỉ xoá ở app dịch vụ. Core **không đổi gì**, vẫn cho đăng nhập thành công. App dịch vụ tự kiểm `deleted_at` của mình rồi xử lý theo nghiệp vụ |
| Khôi phục | Chỉ ở app dịch vụ. Core không đổi gì |
| Xoá cứng | App dịch vụ xoá ở mình rồi gọi Core xoá cứng. Core **không có xoá mềm**, xoá là mất luôn |

**App dịch vụ cần nhớ:** người bị xoá mềm ở app vẫn còn nguyên tài khoản và vai trò trên Core. Kiểm quyền qua Core vẫn trả "được phép", nên app phải kiểm `deleted_at` của mình trước. Người đó đăng ký lại bằng cùng email thì Core báo `EMAIL_TAKEN`; app tự khôi phục tài khoản cũ.

## Việc cần sửa ở Core

| | Hiện tại | Đề xuất | Ý kiến của anh |
|:-:|---|---|---|
| 🟣 | **Webhook**. Đã bỏ: `/service/webhook`, `/service/events`, `/apps/{code}/webhook`, việc gửi chạy nền, tab Webhook trên Web Core. Migration 0011 xoá các bảng sự kiện | Xong | – |
| 🟣 | **Thùng rác người dùng** (D8). Đã bỏ. `DELETE /service/users/{id}` giờ xoá cứng ngay (mất phiên, vai trò), email dùng lại được. Không còn khôi phục, xoá vĩnh viễn, lỗi 410. Người đang nằm trong thùng rác bị xoá cứng khi chạy migration 0011 | Xong | – |
| 🟣 | **Xoá người dùng trên Web Core**. Đã bỏ nút Xoá và nút Thùng rác ở tab Người dùng, bỏ luôn API xoá của Web Core. Chủ app chỉ còn Khoá / Mở khoá | Xong | – |
| 🟣 | **Tài nguyên trên Web Core**. Đã đúng sẵn: Web Core chỉ xem cây và phân quyền (gán vai trò, mời thành viên), không có sửa hay xoá nút | Giữ nguyên | – |

## Dữ liệu

| | Hiện tại | Đề xuất | Ý kiến của anh |
|:-:|---|---|---|
| 🟣 | **Giữ nhật ký 30 ngày** (D5). Việc chạy nền mỗi giờ xoá nhật ký cũ hơn 30 ngày. Đổi số ngày bằng `API_AUDIT_RETENTION_DAYS` | Xong | – |
| 🟡 | **Nút mồ côi** (D6). App tạo nút trên Core rồi sập trước khi lưu ở mình thì Core còn nút thừa | Để sau, anh sẽ có cách | – |
| 🟢 | **Các vấn đề của webhook** (D1, D2, D3, D4, D9): gọi vào mạng nội bộ, báo xoá vĩnh viễn, chữ ký thiếu thời gian, sự kiện quá to, sự kiện chờ nhau | Không còn cần vì bỏ webhook | – |
