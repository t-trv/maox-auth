# Maox Auth

**Maox Auth** (gọi tắt là Core) là dịch vụ xác thực và phân quyền dùng chung cho nhiều ứng dụng. Ứng dụng khách không tự làm tài khoản, vai trò, quyền: nó nhờ Core đăng nhập người dùng, lưu cây tài nguyên và trả lời câu hỏi "người này có được làm việc này trên tài nguyên kia không".

Tài liệu này chỉ đặc tả Maox Auth. App khách mẫu `maox-demo` có tài liệu riêng ở `maox-auth-demo/docs/`.

## Phạm vi

| Core làm | Core không làm |
|---|---|
| Tài khoản, mật khẩu, phiên (JWT + refresh token) | Dữ liệu nghiệp vụ của ứng dụng khách |
| Cây tài nguyên, loại tài nguyên | Giao diện của ứng dụng khách |
| Quyền, vai trò, gán vai trò, chính sách | Gửi email, xác thực email, SSO bên thứ ba |
| Kiểm quyền, liệt kê tài nguyên được phép | Thông báo |
| Sự kiện webhook cho app ([chi tiết](07-su-kien-webhook.md)) | |
| Nhật ký thay đổi, API key, trang quản trị | |

## Thành phần

| Thành phần | Thư mục | Công nghệ | Cổng |
|---|---|---|---|
| API | `api/` | FastAPI, psycopg3 (SQL thuần), PostgreSQL 16 | 8010 |
| Web Core (trang quản trị) | `web/` | Next.js 15, React 19, TanStack Query, zod, một file CSS | 5180 |
| CSDL | volume `pgdata` | PostgreSQL | 5436 |
| Tài liệu | `.docs/` | docsify qua nginx | 3030 |

## Ba lớp tiêu thụ

![Ba lớp tiêu thụ](images/ba-lop-tieu-thu.svg)

| Bên gọi | Xác thực | Nhóm API |
|---|---|---|
| Người dùng của một app | JWT RS256 của người đó | `/auth/*`, `/me`, `/my/*` |
| Backend app khách | API key `mx_live_…` | `/service/*` |
| Chủ ứng dụng (Web Core) | JWT của tài khoản trong app `maox_core` | `/apps/{code}/…` |

Core tự quản lý chính nó bằng chính cơ chế này: app hệ thống `maox_core` có loại `tenant`, `app` và vai trò `tenant_owner`, `app_manager`.

## Đọc tài liệu theo mục đích

| Muốn | Đọc |
|---|---|
| Hiểu mô hình và cách tính quyền | [Mô hình](01-mo-hinh.md) |
| Dùng trang quản trị | [Web Core](02-web-core.md) |
| Tích hợp một ứng dụng | [API](03-api.md) |
| Nắm bảng, ràng buộc, hàm SQL | [Dữ liệu](04-du-lieu.md) |
| Chạy, sửa, mở rộng code | [Kiến trúc và vận hành](05-kien-truc.md) |
| Biết cái gì chưa làm | [Lộ trình](06-lo-trinh.md) |

Ký hiệu trạng thái: ✅ đã có trong code · 🟡 đã chốt hướng, chưa làm · ⚪ đề xuất, cần quyết định.
