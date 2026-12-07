# Bảng tính năng

Ký hiệu trạng thái 🟣 🟢 🟡 🔴: xem [Tổng quan](00-gioi-thieu.md#ký-hiệu-trạng-thái).

## Tài khoản, phiên

| Tính năng | | Ghi chú | Dùng qua |
|---|:-:|---|---|
| Đăng ký tự phục vụ | 🟣 | Email, họ tên, mật khẩu ≥ 8 ký tự, nhập lại mật khẩu; ở `maox_core` kèm tên tổ chức | `POST /auth/signup`, Web `/signup` |
| Xác minh email bằng OTP | 🟣 | Mã 6 số, hạn 10 phút, tối đa 5 lần nhập sai | `/auth/verify-email`, `/auth/resend-otp` |
| Quên và đặt lại mật khẩu | 🟣 | Cũng bằng OTP, hai bước: kiểm mã (chưa tiêu mã) rồi mới đặt mật khẩu mới; đặt xong thu hồi mọi phiên | `/auth/forgot-password`, `/auth/check-reset-code`, `/auth/reset-password` |
| Đăng nhập theo app | 🟣 | JWT RS256, mặc định 15 phút, mỗi app đặt thấp hơn được | `POST /auth/login` |
| Refresh token xoay vòng | 🟣 | Ân hạn 30 giây, hạn trượt 30 ngày, tuyệt đối 90 ngày | `POST /auth/refresh` |
| Đổi mật khẩu, đăng xuất | 🟣 | Đổi mật khẩu đăng xuất các phiên khác | `/me/password`, `/auth/logout` |
| Khoá công khai JWKS | 🟣 | Có `kid`, backend khách tự verify | `GET /.well-known/jwks.json` |
| Kiểm phiên cho backend khách | 🟣 | Dùng cho thao tác nhạy cảm | `POST /service/sessions/check` |
| Chặn dò mật khẩu trong Core | 🟣 | 5 lần sai mỗi giờ theo cặp email + IP thật, trả 429 `TOO_MANY_ATTEMPTS`; có giới hạn đăng ký và quên mật khẩu theo IP | [Auth](../module/01-auth.md#bảo-vệ) |
| Chế độ đăng ký theo app | 🟣 | Công khai, theo lời mời, đóng; vai trò mặc định cho chế độ công khai | Web Core tab Đăng ký, `PATCH /apps/{code}` |
| Lời mời đăng ký cấp app | 🟣 | Hạn 7 ngày; vai trò gán khi người được mời xác minh email | Web Core tab Đăng ký, `/service/invitations` |
| Xác minh lại tài khoản cũ, dọn mã OTP hết hạn | 🟡 | | |

## Mô hình quyền

| Tính năng | | Ghi chú | Dùng qua |
|---|:-:|---|---|
| Cô lập theo app | 🟣 | Mọi bảng có `app_id`; một người thuộc đúng một app | Toàn hệ thống |
| Cây tài nguyên và kế thừa | 🟣 | Quyền đi xuống, dừng ở nút `inherit = false` | `/my/entities`, `/service/entities` |
| Loại tài nguyên | 🟣 | Container, loại cha cho phép, thuộc tính, ngừng dùng | Tab Tài nguyên |
| Quyền `<loại>:<hành động>` | 🟣 | Có tên hiển thị và mô tả | Tab Quyền |
| Vai trò (tập quyền) | 🟣 | `admin`, `operator`, `viewer` tạo sẵn; tự tạo thêm | Tab Vai trò |
| Gán vai trò toàn app hoặc theo nút | 🟣 | Theo nút qua mời; `expires_at` có ở CSDL | Tab Người dùng, `/members` |
| Super User | 🟣 | Mọi quyền trong app, chỉ `deny` chặn được | Tab Người dùng |
| Chính sách thu hẹp quyền | 🟣 | `deny`/`allow` theo giờ, thứ, IP | Tab Chính sách |
| Nguồn gốc `builtin`/`manifest`/`custom` | 🟣 | Quyết định ai sửa, xoá được | Mọi danh sách |
| Kiểm quyền một / nhiều / liệt kê | 🟣 | Tối đa 500 kiểm một lần | `/service/check`, `/check/batch`, `/accessible` |
| Chống leo quyền khi mời, đổi, gỡ (cấp bậc `level`, `by_user_id` bắt buộc) | 🟣 | 403 `ROLE_ESCALATION` | `/members` |
| Mời thành viên theo email | 🟣 | Lời mời hiệu lực 14 ngày, tự nhận khi đăng ký hoặc đăng nhập | `/members` |
| Quyền dự phòng cho loại chưa có quyền riêng | 🔴 | | #1 |
| Mời nhiều email một lần | 🔴 | | #4 |
| Gửi email mời kèm link | 🟡 | Core chưa gửi email mời | |
| Thuộc tính loại có kiểu; kế thừa vai trò | 🟡 | Thuộc tính hiện chỉ là text | |

## Tích hợp ứng dụng khách

| Tính năng | | Ghi chú | Dùng qua |
|---|:-:|---|---|
| Manifest khai báo loại, quyền, vai trò | 🟣 | `version` nguyên tăng dần, áp dụng lặp lại được | `PUT /service/manifest` |
| API key | 🟣 | `mx_live_…`, chỉ lưu băm, hiện một lần | Tab Tích hợp |
| Service API | 🟣 | Kiểm quyền, tài nguyên, thành viên, tài khoản | `/service/*` |
| API cho app chạy trình duyệt | 🟣 | Không backend, không API key | `/my/*` |
| `GET /apps/{code}/public` | 🟣 | Cho trang đăng nhập của app khách biết có hiện nút Đăng ký | Không cần đăng nhập |
| Lịch sử manifest, thông tin kết nối để copy | 🟡 | Hiện chỉ giữ bản mới nhất | |

## Dữ liệu cá nhân và vòng đời

| Tính năng | | Ghi chú | Dùng qua |
|---|:-:|---|---|
| Đồng bộ một chiều | 🟣 | App tự giữ dữ liệu và xoá mềm; gọi lên Core khi tạo, sửa, xoá. Core không gọi ngược (không webhook) | `/service/*` |
| Xoá người dùng | 🟣 | Chỉ xoá cứng, do app gọi. Core không có thùng rác | `DELETE /service/users/{id}` |
| Nhật ký giữ 30 ngày | 🟣 | Job nền xoá bản ghi cũ | `API_AUDIT_RETENTION_DAYS` |
| Họ tên có một nguồn duy nhất là Core | 🟣 | App khách không hỏi lại; đổi tên qua `PATCH /service/users/{id}` | `GET /service/users/{id}` |

## Trang quản trị (Web Core)

| Tính năng | | Ghi chú |
|---|:-:|---|
| Đăng nhập, đăng ký, quên mật khẩu, hồ sơ | 🟣 | Tài khoản Core, xác minh email bằng OTP |
| Danh sách và tạo ứng dụng | 🟣 | Mã app không đổi sau khi tạo |
| 10 tab của một app | 🟣 | Tổng quan · Người dùng · Tài nguyên · Loại tài nguyên · Phân quyền · Vai trò · Chính sách · Hệ thống · Manifest · Nhật ký; cài đặt nằm ngay trong tab (block trên), không mở drawer |
| Người quản lý, xoá app ở tab Hệ thống | 🟣 | Chủ app thêm, gỡ người quản lý bằng email; xoá app phải gõ lại mã app |
| Bộ lọc nhật ký và tải thêm | 🔴 | Hiện chỉ 100 dòng gần nhất |
| Form chính sách đủ thứ, nút, quyền | 🔴 | API đã hỗ trợ, form chưa |
| Mẫu "tóm tắt + drawer chi tiết" cho Vai trò, Người dùng, Chính sách | 🔴 | Tab Tài nguyên và Quyền đã làm |
| Chia sẻ quyền quản lý app; đổi tên app và thời hạn token | 🟡 | Quyền `app:share` và vai trò `app_manager` đã có, API đổi tên đã có |

## Vận hành

| Tính năng | | Ghi chú |
|---|:-:|---|
| Migration có phiên bản, chạy lúc khởi động | 🟣 | Khoá `pg_advisory_xact_lock`, nhiều instance an toàn |
| Nhật ký thay đổi (`audit_logs`) | 🟣 | Chỉ tăng; giữ 30 ngày, job nền xoá bản ghi cũ |
| Xoay khoá ký JWT | 🟣 | `python -m app.core.keys rotate`, giữ `previous.pem` |
| Một bộ compose cho local và prod | 🟣 | Chọn bằng `COMPOSE_FILE` trong `.env` |
| Kiểm thử API trên Postgres thật | 🟣 | Web có Vitest và test trình duyệt Playwright (đăng ký, đăng nhập, quên mật khẩu) |
| Chính sách giữ nhật ký, ghi cả lần bị từ chối | 🟡 | |
