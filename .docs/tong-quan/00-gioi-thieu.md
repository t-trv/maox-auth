# Maox Auth

## Ký hiệu trạng thái

Bảng ký hiệu **duy nhất** của tài liệu. Mọi trang dùng đúng bốn màu này và trỏ về đây, không tự ghi lại.

| Ký hiệu | Ý nghĩa | Ví dụ |
|:-:|---|---|
| 🟣 | Đã code | Đã viết xong và có test |
| 🟢 | Đã chốt | Đã thống nhất hướng hoặc quyết định, chưa cần code thêm |
| 🟡 | Chưa chốt | Có đề xuất, chờ anh quyết định |
| 🔴 | Thiếu, hoặc chưa thảo luận | Còn thiếu, lỗ hổng chưa xử lý, hay việc chưa bàn tới |

**Maox Auth** (gọi tắt là Core) là dịch vụ xác thực và phân quyền dùng chung cho nhiều ứng dụng. Ứng dụng khách không tự làm tài khoản, vai trò, quyền: nó nhờ Core đăng nhập người dùng, lưu cây tài nguyên và trả lời câu hỏi "người này có được làm việc này trên tài nguyên kia không".

Tài liệu này chỉ đặc tả Maox Auth. App khách mẫu `maox-demo` có tài liệu riêng ở `maox-auth-demo/docs/`.

## Phạm vi

| Core làm | Core không làm |
|---|---|
| Tài khoản, mật khẩu, xác minh email và quên mật khẩu bằng OTP, phiên (JWT + refresh token) | Dữ liệu nghiệp vụ của ứng dụng khách |
| Cây tài nguyên, loại tài nguyên | Giao diện của ứng dụng khách |
| Quyền, vai trò, gán vai trò, chính sách | SSO bên thứ ba, gửi email nghiệp vụ của app khách |
| Kiểm quyền, liệt kê tài nguyên được phép | Thông báo, webhook: app đồng bộ một chiều lên Core ([chi tiết](../module/03-webhook.md#hướng-đã-chốt)) |
| Nhật ký thay đổi, API key, trang quản trị | |

## Thành phần

| Thành phần | Thư mục | Công nghệ | Cổng local |
|---|---|---|---|
| API | `api/` | FastAPI, psycopg3 (SQL thuần), PostgreSQL 16 | 8011 |
| Web Core (trang quản trị) | `web/` | Next.js 15, React 19, TanStack Query, zod, một file CSS | 8010 |
| CSDL | volume `pgdata` | PostgreSQL | 8012 |
| Tài liệu | `.docs/` | docsify qua nginx | 8013 |

## Ba lớp tiêu thụ

![Ba lớp tiêu thụ](images/ba-lop-tieu-thu.svg)

| Bên gọi | Xác thực | Nhóm API |
|---|---|---|
| Người dùng của một app | JWT RS256 của người đó | `/auth/*`, `/me`, `/my/*` |
| Backend app khách | API key `mx_live_…` | `/service/*` |
| Chủ ứng dụng (Web Core) | JWT của tài khoản trong app `maox_core` | `/apps/{code}/…` |

Core tự quản lý chính nó bằng chính cơ chế này: app hệ thống `maox_core` có loại `tenant`, `app` và vai trò `tenant_owner`, `app_manager`.

## Cấu trúc tài liệu

| Phần | Nội dung | Đọc khi |
|---|---|---|
| **Tổng quan** (trang này) | Phạm vi, thành phần, ba lớp tiêu thụ | Mới làm quen |
| [**Chi tiết**](01-chi-tiet.md) | Tám trang, từ cơ bản đến nâng cao: tính năng, tài khoản và phiên, mô hình phân quyền, Web Core, API, dữ liệu, kiến trúc và vận hành, lộ trình | Tích hợp, dùng trang quản trị, sửa hoặc mở rộng code |
