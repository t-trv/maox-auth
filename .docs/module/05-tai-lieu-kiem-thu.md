# Tài liệu và kiểm thử

Ký hiệu trạng thái 🟣 🟢 🟡 🔴: xem [Tổng quan](../tong-quan/00-gioi-thieu.md#ký-hiệu-trạng-thái).

Theo hướng đã chốt ở [Webhook và dữ liệu](03-webhook.md#hướng-đã-chốt): Core không còn webhook, thùng rác, nên các test cho phần đó không cần nữa.

## Kiểm thử

| | Hiện tại | Đề xuất | Ý kiến của anh |
|:-:|---|---|---|
| 🟢 | **Test webhook, thùng rác** (F5). Core đã bỏ webhook và thùng rác | Không cần nữa. Đã có test khẳng định Core không còn hai phần này | – |
| 🟣 | **Test `/service/users`** (F5). Đã có: tạo, trùng email, xoá cứng (xoá xong trả 404, email dùng lại được), nhật ký giữ 30 ngày | Xong | – |
| 🟣 | **Test chia sẻ và xoá app**. Đã có: thêm, gỡ người quản lý; người quản lý không xoá được app; xoá app phải gõ đúng mã; API công khai `/apps/{code}/public` | Xong | – |
| 🟣 | **Cảnh báo `ruff I001`** (F5). Đã sửa thứ tự import, thêm `api/ruff.toml` cho dòng dài 160 ký tự. Còn 2 cảnh báo biến không dùng cũ trong `tests/test_service.py` | Xong. Hai cảnh báo cũ sửa khi đụng tới file đó | – |
| 🟣 | **Test giao diện Web Core** (F5). Đã thêm Playwright (`web/e2e/auth.spec.ts`, 4 test): đăng ký → nhập mã → đăng nhập (cookie HttpOnly), sai mật khẩu báo lỗi, chưa đăng nhập bị đưa về `/login`, chưa xác minh thì chuyển sang nhập mã, quên mật khẩu (mã sai ở lại, mã đúng đặt được mật khẩu mới). Test tự chạy API và web ở cổng riêng (8061, 5191), CSDL `maox_e2e` tạo mới mỗi lần, đọc mã OTP từ log API. Chạy: bật Postgres test (5436) rồi `cd web && npm run test:e2e` | Xong | – |

## Tài liệu

| | Hiện tại | Đề xuất | Ý kiến của anh |
|:-:|---|---|---|
| 🟣 | **Danh sách hành động nhật ký** (F3). Đã đối chiếu với code, cập nhật ở [Bảng](../tong-quan/07-du-lieu.md#bảng): thêm hành động chia sẻ, xoá app; bỏ phần webhook, thùng rác | Xong | – |
| 🟣 | **Cổng trong README** (F7). `README.md`, `README-QUICK.md` đã ghi đúng: Web 8010, API 8011, CSDL 8012, docs 8013, pgweb 8014, CSDL test 5436 | Xong | – |
| 🟣 | **Mô tả Web Core** (F8). Đã sửa [Web Core](../tong-quan/05-web-core.md): thứ tự trường form đăng ký đúng code; tab Người dùng bỏ Thùng rác, Xoá; tab Hệ thống bỏ Webhook, thêm Người quản lý, xoá app cứng | Xong | – |
| 🟣 | **Trang Sự kiện và webhook** cũ mô tả webhook, thùng rác. Đã xoá; sửa luôn các trang Tổng quan (Giới thiệu, Chi tiết, Tính năng, Mô hình phân quyền, API, Kiến trúc, Lộ trình) còn nhắc webhook, thùng rác, sự kiện | Xong. Hướng mới chỉ còn ở [Webhook và dữ liệu](03-webhook.md) | – |
