# Auth

Ký hiệu trạng thái 🟣 🟢 🟡 🔴: xem [Tổng quan](../tong-quan/00-gioi-thieu.md#ký-hiệu-trạng-thái).

Luồng chung: user → frontend app dịch vụ → backend app dịch vụ → Core (kèm app code) → trả token → backend app dịch vụ đặt cookie httpOnly.

## Tính năng

| | Tính năng | Endpoint Core | Cách chạy |
|:-:|---|---|---|
| 🟣 | Đăng nhập | `POST /auth/login` | Backend app gửi email, mật khẩu, app code; Core trả access và refresh token; chưa xác minh email thì 403 `EMAIL_NOT_VERIFIED` |
| 🟣 | Đăng ký công khai | `POST /auth/signup` | Chỉ cần app code, không cần service key; Core tạo user và gửi OTP |
| 🟣 | Xác minh email | `POST /auth/verify-email`, `resend-otp` | OTP 6 số, 10 phút, một lần, 5 lần sai |
| 🟣 | Refresh token | `POST /auth/refresh` | Backend app gửi refresh token từ cookie, Core trả cặp mới (xoay vòng, ân hạn 30 giây) |
| 🟣 | Quên mật khẩu | `POST /auth/forgot-password`, `check-reset-code`, `reset-password` | Nhận OTP; `check-reset-code` kiểm mã mà chưa tiêu mã (sai vẫn tính vào 5 lần), để web chỉ hiện ô mật khẩu mới sau khi mã đúng; `reset-password` đặt mật khẩu mới (vẫn gửi kèm mã), thu hồi mọi phiên cũ; luôn trả 204 dù email có tồn tại, bị giới hạn hay không; OTP sai 5 lần thì huỷ; gửi lại cách nhau 60 giây, tối đa 3 lần/giờ theo email (`API_OTP_MAX_PER_HOUR`) và 10 lần/giờ theo IP thật (khi backend app gửi IP). Chênh lệch thời gian phản hồi rất nhỏ giữa email có và không có tài khoản: chấp nhận |
| 🟣 | Đăng xuất | `POST /auth/logout` | Thu hồi phiên, backend app xoá cookie |
| 🟣 | Đổi mật khẩu | `POST /me/password` | Cần access token của user |
| 🟣 | Thông tin người dùng | `GET /me` | Chuyển tiếp access token |

## Chế độ đăng ký theo app

| | Mục | Quy tắc |
|:-:|---|---|
| 🟣 | Cờ chế độ đăng ký cho mỗi app | Ba chế độ: **công khai**, **theo lời mời**, **đóng** (E2) |
| 🟣 | Đăng ký theo lời mời | Chỉ email đã được mời vào app này mới đăng ký được; vai trò lấy từ lời mời |
| 🟣 | Hạn lời mời | 7 ngày |
| 🟣 | Thông báo khi chưa được mời | "Bạn chưa được phép đăng ký" |
| 🟣 | Thông báo khi app đóng đăng ký | "Bạn không được phép đăng ký" |
| 🟣 | Vai trò mặc định của chế độ công khai | Cấu hình trên Core, mỗi app tự chọn; người đăng ký không tự chọn |
| 🟣 | Giới hạn đăng ký theo IP | Tối đa 10 lần/giờ theo IP thật (`API_IP_MAX_PER_HOUR`, 0 = tắt). Chỉ áp khi backend app gửi IP thật; không có IP thật thì bỏ qua để cả app dùng chung một IP không bị chặn nhầm |
| 🟣 | Bảng lời mời cấp app | Bảng `app_invitations` (email, vai trò, hạn 7 ngày); nhận lời mời ở bước xác minh email (không phải lúc đăng ký). Bảng `invitations` cũ giữ nguyên cho nút tài nguyên |

Lưu ý: thông báo "chưa được mời" cho biết email đó không nằm trong danh sách mời. Đã chấp nhận.

## Bảo vệ

| | Mục | Ghi chú |
|:-:|---|---|
| 🟣 | Chặn dò mật khẩu | 5 lần đăng nhập sai mỗi giờ, tính theo cặp email + IP (`API_LOGIN_MAX_FAIL_PER_HOUR`, 0 = tắt). Đủ 5 lần thì chặn cả khi nhập đúng; đăng nhập đúng thì xoá bộ đếm; phản hồi `429 TOO_MANY_ATTEMPTS`. Email không tồn tại cũng bị đếm giống hệt (không lộ tài khoản) |
| 🟣 | Nhận IP thật từ backend app | Backend app gọi Core kèm `Authorization: Bearer mx_live_…` của chính app đó và header `X-Forwarded-For: <IP người dùng>`. Core chỉ tin header khi key hợp lệ và đúng app; ngược lại dùng IP kết nối trực tiếp (IP của backend/proxy) |
| 🟣 | CLB gửi IP thật | CLB đã chuyển sang luồng backend: trình duyệt → API CLB (cookie httpOnly) → Core kèm API key và IP thật; gateway không chuyển `/api/v1/auth` sang Core nữa. Giới hạn theo IP và chặn dò mật khẩu theo (email + IP) chạy đúng với CLB. Đã test ở local, chưa triển khai. Xem [Kiến trúc CLB](../../../maox-clb/.docs/03-kien-truc.md) |
| 🟣 | Tài liệu mẫu cho app dịch vụ | Chốt: viết tài liệu mẫu, chưa làm thư viện. Xem [Tích hợp app dịch vụ](../tich-hop/00-tich-hop-app-dich-vu.md), đã khớp luồng cookie, IP thật, quên mật khẩu hai bước. Khi có từ app thứ 3 thì tách thư viện |
| 🟣 | `/me` của backend app | CLB đọc access token từ cookie, kiểm chữ ký bằng JWKS, rồi lấy dữ liệu riêng theo user id (`sub`) và trả tuỳ nghiệp vụ; khi cần thông tin người dùng thì hỏi Core bằng service key. Backend app khác có thể chuyển access token sang `GET /me` của Core |

## Token và cookie

| | Mục | Giá trị |
|:-:|---|---|
| 🟣 | Access token | JWT RS256, kiểm bằng JWKS |
| 🟣 | Token chỉ giữ định danh | Token chỉ có người dùng, app, phiên, hạn (không có danh sách quyền). Cần quyền thì backend app gọi Core |
| 🟣 | Thời hạn access token | Mặc định 15 phút (A2, `API_JWT_TTL_MINUTES`; app có thể đặt ngắn hơn bằng `access_ttl_minutes`). Token đã cấp trước đó vẫn sống hết hạn cũ. Hành động nhạy cảm hỏi thêm Core xem phiên còn sống không |
| 🟣 | Refresh token | Hạn trượt 30 ngày, tuyệt đối 90 ngày, chỉ lưu băm |
| 🟣 | Cookie httpOnly | Do backend app dịch vụ đặt; Core không đặt cookie. CLB đã làm và test ở local (`clb_access`, `clb_refresh`) |
| 🟣 | Chống CSRF và CORS | Thuộc backend app dịch vụ; Core không cần vì chỉ nhận lời gọi từ backend app bằng header `Authorization`. Backend app: cookie `SameSite=Lax`, chỉ ghi bằng POST/PUT/PATCH/DELETE, kiểm `Origin` ở lời gọi ghi, CORS chỉ cho đúng tên miền React kèm `credentials`. Điều kiện: React và backend cùng site. CLB đã làm (kiểm Origin so theo tên miền) và test ở local |
| 🟣 | Kích thước cookie | Đã đo ở local với CLB: `clb_access` 758 byte, `clb_refresh` 131 byte (cả dòng Set-Cookie), xa mức 4KB. Không nhét quyền, vai trò hay dữ liệu app vào token |

## Service key: dùng khi nào

| | Tình huống | Cần service key? |
|:-:|---|---|
| 🟣 | Đăng nhập, đăng ký, refresh, quên mật khẩu | Không, chỉ cần app code |
| 🟣 | Đã có access token (`/me`, đổi mật khẩu, đăng xuất) | Không, chuyển tiếp token |
| 🟣 | Quản trị từ backend app (gán vai trò, khoá user, liệt kê user) | Có, dùng service key (`/service`). Key toàn quyền trong app_code của nó, không chia phạm vi (B5) |

## Việc còn treo

| | Việc | Nội dung | Mã | Ý kiến của anh |
|:-:|---|---|:-:|---|
| 🟢 | Thời hạn access token | Chốt giữ 15 phút | A2 | – |
| 🟢 | Ghi rõ CSRF và cookie | Đã ghi `SameSite=Lax` và kiểm Origin ở [Tích hợp app dịch vụ](../tich-hop/00-tich-hop-app-dich-vu.md) | A3 | – |
| 🟢 | Đăng ký trả 409 `EMAIL_TAKEN` | Chốt chấp nhận: người dùng biết email đã có tài khoản | A4 | – |
| 🟣 | Spam OTP làm tê liệt người khác | Chạm trần thì không gửi mã mới, mã còn hạn vẫn dùng được; có test | A5 | – |
| 🟡 | Thiếu khoá gửi mail ở production | Để lại, chưa làm: thiếu `API_RESEND_API_KEY` thì OTP chỉ ghi ra log | A6 | – |
| 🟡 | Giữ chỗ email | Chưa cần: chưa có job dọn tài khoản chưa xác minh và OTP hết hạn | A7 | – |
| 🟡 | Mật khẩu yếu, chưa có MFA | Chưa cần kiểm mật khẩu phổ biến; MFA để sau | A8 | – |
| 🟡 | OTP 6 số băm bcrypt | Chưa cần: rủi ro thấp | A11 | – |

Việc còn làm tiếp xem ở các trang [Module](00-module.md).
