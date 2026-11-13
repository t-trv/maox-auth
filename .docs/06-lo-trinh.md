# Lộ trình

Hiện trạng và việc chưa làm. Mỗi mục: ✅ có · 🟡 đã chốt hướng, chưa làm · ⚪ cần quyết định.

## Đã có

Đăng ký có xác minh email bằng OTP, quên mật khẩu bằng OTP (Resend), đăng nhập theo app, JWT RS256 + JWKS, refresh xoay vòng · cây tài nguyên với kế thừa · loại, quyền (có mô tả), vai trò, 3 nguồn `builtin|manifest|custom` · gán vai trò toàn app và theo nút · Super User · chính sách giờ/IP/thứ · mời qua email, chống leo quyền · manifest idempotent · `/service`, `/my` · nhật ký · API key · migration có phiên bản · Web Core 8 tab.

## Việc đã chốt, chưa làm 🟡

| # | Việc | Ghi chú |
|---|---|---|
| 1 | Quyền dự phòng `space:<hành động>` cho loại chưa có quyền riêng; ô chọn bớt quyền khi tạo loại | Hiện tạo loại là sinh đủ 4 quyền |
| 2 | `GET /apps/{code}/public` (tên, trạng thái app, không cần đăng nhập) | Cho trang đăng nhập của app khách tra mã |
| 3 | Chặn dò mật khẩu: 5 lần sai / 15 phút thì khoá tạm | Hiện dựa vào rate limit ở proxy |
| 4 | Mời nhiều email một lần | |
| 5 | Bộ lọc nhật ký (người, hành động, ngày) và tải thêm | Hiện chỉ 100 dòng gần nhất |
| 6 | Form chính sách: thứ trong tuần, phạm vi nút, chọn quyền cụ thể | API đã hỗ trợ |
| 7 | Áp mẫu "bảng tóm tắt + drawer chi tiết" cho tab Vai trò, Người dùng, Chính sách | Tab Tài nguyên và Quyền đã làm |

## Cần quyết định ⚪

**Tài khoản và app**
- Xác thực email đã bắt buộc với tài khoản **tự đăng ký** (mọi app). Còn mở: bắt tài khoản cũ xác minh lại? Dọn bản ghi `email_otps` hết hạn? Chặn "chiếm email" (ai đó đăng ký trước bằng email người khác rồi giữ mật khẩu)?
- Cho app **tắt tự đăng ký** (app nội bộ chỉ vào bằng lời mời)? Hiện mọi người biết app code đều đăng ký được, và người mới chưa có vai trò nào.
- Chia sẻ quyền quản lý app cho tài khoản Core khác (quyền `app:share` và vai trò `app_manager` đã có, chưa có giao diện).
- Thùng rác cho app xoá mềm (khôi phục, xoá thật khi nào).
- Giao diện đổi tên app và thời hạn token (API đã có).

**Tài nguyên và quyền**
- Thuộc tính loại có kiểu (số, danh sách chọn, bắt buộc); hiện chỉ text.
- Sửa loại do Tự tạo đã tạo (tên, loại cha) ngay trên giao diện.
- Kế thừa vai trò (role hierarchy)?
- `/my` truyền IP người dùng vào `context` để chính sách IP có tác dụng.

**Mời và tích hợp**
- Gửi email mời kèm link nhận; thông báo cho người đã có tài khoản.
- Lời mời hết hạn 14 ngày chỉ được lọc theo hạn, chưa có job dọn.
- Webhook: thêm sự kiện `role.assigned|revoked`. Xem [Sự kiện và webhook](07-su-kien-webhook.md).
- Ghi nhật ký cả các lần kiểm quyền bị từ chối (nhiều dữ liệu)? Chính sách giữ nhật ký bao lâu?
- Lịch sử manifest đã nộp.
- Thông tin kết nối để copy ở tab Tích hợp (địa chỉ API, JWKS).

## Nợ kỹ thuật

- Cảnh báo `ruff I001` (thứ tự import) ở `access/engine.py`, `events/schemas.py`, `rbac/router.py`.
- Chưa có kiểm thử giao diện tự động; Web chỉ có `tsc`.
