# Đăng nhập, đăng ký, hồ sơ

[← Web Core](README.md) · Route: `/login`, `/signup`, `/profile` · ✅

## Mục đích

Tài khoản Core là tài khoản của app hệ thống `maox_core`. Đăng nhập bằng email và mật khẩu, không có ô nhập app code (mã `maox_core` được ngầm định).

## Đăng nhập (`/login`)

Một cột ở giữa, có tên thương hiệu và form.

| Trường | Ràng buộc |
|---|---|
| Email | Bắt buộc |
| Mật khẩu | Bắt buộc |

| Tình huống | Kết quả |
|---|---|
| Hợp lệ | Server Action gọi `POST /auth/login`, lưu hai cookie HttpOnly, chuyển tới `/apps` |
| Sai email hoặc mật khẩu | Báo lỗi chung, không nói email có tồn tại hay không |

Phiên: cookie `maox_core_at` (access token) và `maox_core_rt` (refresh token). Access token hết hạn thì middleware tự refresh. Chi tiết ở [Kiến trúc](../05-ky-thuat/kien-truc.md).

## Đăng ký (`/signup`)

Tạo tài khoản trong `maox_core`.

| Trường | Ràng buộc |
|---|---|
| Email | Bắt buộc, duy nhất trong `maox_core` |
| Họ tên | Tuỳ chọn |
| Tên tổ chức | Bắt buộc |
| Mật khẩu | Bắt buộc, tối thiểu 8 ký tự |

Server (`POST /auth/signup`) tạo user, tạo một tài nguyên loại `tenant` mang tên tổ chức, rồi gán cho user vai trò `tenant_owner` trên đó. Các app người này tạo sau đó nằm dưới tổ chức, và quyền quản lý app kế thừa từ vai trò chủ tổ chức.

Đăng ký xong tự đăng nhập. 🟡 Chưa xác thực email. 🟡 Chưa chặn dò mật khẩu (hiện đặt rate limit ở reverse proxy).

## Hồ sơ

`/profile`: hiện email, tổ chức, và form **Đổi mật khẩu**. Đổi xong các phiên khác bị đăng xuất, phiên đang dùng giữ nguyên (`POST /me/password`).
