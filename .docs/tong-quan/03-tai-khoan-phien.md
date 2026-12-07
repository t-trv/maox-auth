# Tài khoản và phiên

Ký hiệu trạng thái 🟣 🟢 🟡 🔴: xem [Tổng quan](00-gioi-thieu.md#ký-hiệu-trạng-thái). Mã trong ngoặc là mã việc ở các trang [Module](../module/00-module.md).

| | Chủ đề | Quy tắc chính |
|:-:|---|---|
| 🟣 | Access token | JWT RS256, mặc định 15 phút (`API_JWT_TTL_MINUTES`), mỗi app đặt thấp hơn bằng `access_ttl_minutes` (A2). Token đã cấp trước đó vẫn sống hết hạn cũ |
| 🟣 | Refresh token | Xoay vòng, ân hạn 30 giây, hạn trượt 30 ngày, tuyệt đối 90 ngày; dùng lại sau ân hạn = coi là bị lộ, thu hồi cả phiên |
| 🟡 | Đăng ký | Tự đăng ký thì chờ xác minh email; tài khoản admin hay `/service/users` tạo coi như đã xác minh. Chế độ đăng ký theo app (công khai, theo lời mời, đóng) đã làm (E2). Chưa chốt: giữ chỗ email (A7) |
| 🟡 | OTP | 6 số, băm bcrypt, 10 phút, một lần, 5 lần sai, gửi lại cách 60 giây, 3 mã quên mật khẩu mỗi giờ mỗi email, 10 lần mỗi giờ theo IP thật (A5 đã làm). Chưa chốt: băm bcrypt cho mã ngắn (A11) |
| 🟡 | Không lộ tài khoản | `forgot-password`, `resend-otp` luôn 204; `OTP_INVALID` dùng chung cho mã sai, hết hạn và email lạ. Riêng `signup` vẫn trả 409 `EMAIL_TAKEN` (A4) |
| 🟡 | Mật khẩu | Tối thiểu 8 ký tự, băm trong CSDL; đổi hoặc đặt lại thì thu hồi phiên. Chưa có MFA, chưa kiểm mật khẩu đã lộ (A8) |
| 🟣 | Chặn dò mật khẩu | Core tự chặn: 5 lần sai mỗi giờ theo cặp email + IP thật, trả 429 `TOO_MANY_ATTEMPTS` (A1). Xem [Auth](../module/01-auth.md#bảo-vệ) |
| 🟡 | Email gửi qua | Resend; không có key thì mã chỉ ghi ra log (A6) |

## Access token và JWT

RS256, ký bằng khoá trong `API_JWT_KEY_DIR`; công khai qua JWKS (có `kid`). Claim: `iss`, `aud` = `app`, `sub` = user id, `app` = app code, `sid` = id phiên, `iat`, `exp`, `email`. Token cũ có thể còn claim `username` (đã bỏ); app khách không nên dựa vào claim này.

Mỗi request, Core còn kiểm phiên chưa thu hồi và user còn `active`. Backend khách tự verify bằng JWKS thì không có kiểm này, nên dùng [`/service/sessions/check`](06-api.md#service-api) cho thao tác nhạy cảm.

Xoay khoá: `python -m app.core.keys rotate` rồi khởi động lại API; `previous.pem` giữ thêm đúng một TTL nên token cũ còn hợp lệ trong thời gian đó.

## Refresh token xoay vòng

Mỗi lần refresh nhận token mới; token cũ còn dùng được `API_REFRESH_GRACE_SECONDS` (30) để hai tab không lỗi. Dùng lại token cũ sau ân hạn = bị lộ → thu hồi cả phiên. Hạn trượt 30 ngày, tuyệt đối 90 ngày. Token chỉ lưu băm (`token_hash`, `prev_token_hash`).

## Đăng ký, xác minh email, quên mật khẩu

| Luồng | Các bước | Kết quả |
|---|---|---|
| Đăng ký | `signup` → Core gửi mã OTP → `verify-email` | Tài khoản dùng được; **không** tự đăng nhập, người dùng về `/login` |
| Đăng nhập khi chưa xác minh | `login` → 403 `EMAIL_NOT_VERIFIED` | Giao diện chuyển sang bước nhập mã |
| Quên mật khẩu | `forgot-password` → nhận mã → `check-reset-code` (kiểm mã, chưa tiêu) → `reset-password` | Mật khẩu mới, **mọi** phiên cũ bị thu hồi, gỡ cờ chờ xác minh |
| Xin lại mã | `resend-otp` | Chỉ gửi nếu tài khoản đang chờ xác minh |

Ai bị yêu cầu xác minh: chỉ tài khoản **tự đăng ký** qua `/auth/signup`. Tài khoản có từ trước khi có tính năng này, và tài khoản do admin hay `/service/users` tạo, coi như đã xác minh (cột `email_unverified = false`). Tài khoản bị khoá không nhận mã đặt lại. Đăng ký trùng email đang chờ xác minh vẫn trả 409 `EMAIL_TAKEN`; người thật dùng `resend-otp` hoặc quên mật khẩu để lấy mã.

## Quy tắc mã OTP

| Quy tắc | Giá trị (đổi bằng biến `API_OTP_*`, xem [Cấu hình](08-kien-truc-van-hanh.md#cấu-hình)) |
|---|---|
| Mã | 6 chữ số sinh bằng `secrets`; DB chỉ lưu bản băm bcrypt (`crypt`), không lưu mã gốc |
| Hạn | 10 phút (`API_OTP_TTL_MINUTES`) |
| Dùng một lần | Mã đúng bị đánh dấu đã dùng; xin mã mới thì mã cũ mất hiệu lực |
| Nhập sai | Tối đa 5 lần mỗi mã (`API_OTP_MAX_ATTEMPTS`), quá thì mã bị huỷ, phải xin mã mới |
| Gửi lại | Cách nhau tối thiểu 60 giây (`API_OTP_RESEND_SECONDS`), tối đa 3 mã quên mật khẩu mỗi giờ mỗi email (`API_OTP_MAX_PER_HOUR`) và 5 mã xác minh (`API_OTP_VERIFY_MAX_PER_HOUR`). Vượt giới hạn: im lặng không gửi, vẫn trả 204 |
| Mục đích | `verify` và `reset` tách nhau: mã xác minh không đặt lại được mật khẩu |
| Không lộ tài khoản | `resend-otp` và `forgot-password` luôn 204; `verify-email` và `reset-password` dùng chung một lỗi `OTP_INVALID` cho mã sai, hết hạn lẫn email lạ. Mail gửi nền sau khi trả lời nên thời gian phản hồi không để lộ |
| Nội dung mail | Chỉ có mã và thời hạn, không tên hay thông tin khác |

Gửi mail qua [Resend](https://resend.com) (`core/mail.py`, gọi REST bằng `httpx`). Lỗi gửi chỉ ghi log, không làm hỏng request; người dùng bấm gửi lại. Chưa đặt `API_RESEND_API_KEY` thì mail **chỉ ghi ra log** (tiện cho local, đừng dùng ở prod).
