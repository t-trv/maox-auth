# Đăng nhập, đăng ký

[← maox-demo](README.md) · File: `src/Login.tsx` · ✅ API: `POST /auth/login`, `POST /auth/signup`

## Mục đích

Mỗi app có người dùng riêng, khoá theo `(email, app)`, nên khi đăng nhập phải cho biết **app nào**. Khác với Web Core (app code ngầm định `maox_core`), ở đây người dùng nhập **mã ứng dụng** lấy từ Web Core.

Cùng một email có thể đăng ký ở nhiều app; mỗi app là một tài khoản riêng, mật khẩu riêng.

## Form

Card căn giữa, một form chuyển qua lại giữa đăng nhập và đăng ký.

| Trường | Chế độ | Ràng buộc |
|---|---|---|
| Mã ứng dụng (app code) | cả hai | Bắt buộc. Nhớ lại lần nhập trước (`localStorage['maox_demo_app']`) |
| Email | cả hai | Bắt buộc |
| Họ tên | đăng ký | Tuỳ chọn |
| Mật khẩu | cả hai | Bắt buộc; đăng ký tối thiểu 8 ký tự |

## Hành vi

| Tình huống | Kết quả |
|---|---|
| Đăng nhập hợp lệ | Lưu token, vào cây tài nguyên |
| Sai app code, email hoặc mật khẩu | "Sai mã ứng dụng, tài khoản hoặc mật khẩu" (không nói cái nào sai) |
| App đang tạm dừng | "Ứng dụng đang tạm dừng" |
| Tài khoản bị khoá | "Tài khoản đã bị khoá" |
| Đăng ký, app code không tồn tại | "Không tìm thấy ứng dụng '…'" |
| Đăng ký hợp lệ | Tự đăng nhập |

Đăng ký hay đăng nhập xong, nếu email này có **lời mời đang chờ** trong app thì server tự gán các vai trò đã mời (xem [Mời người](moi-nguoi-dung.md#nhận-lời-mời)).

## Chưa có

- 🟡 Tra app khi gõ mã: hiện tên app và báo "không tìm thấy" ngay (cần `GET /apps/{code}/public`).
- 🟡 Link `?app=<mã>` điền sẵn và khoá ô mã ứng dụng, mỗi app có link riêng.
- 🟡 Chặn dò mật khẩu: sai 5 lần trong 15 phút thì khoá tạm.
- ⚪ Tắt tự đăng ký theo app (app nội bộ chỉ vào bằng lời mời).
- ⚪ Quên mật khẩu, xác thực email.
