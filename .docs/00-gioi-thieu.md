# Giới thiệu

## Maox là gì

Maox Auth là dịch vụ xác thực và phân quyền tập trung. Hệ thống gồm hai phần mã nguồn, và các ứng dụng khách được phát triển ở dự án riêng:

| Thành phần | Vai trò | Thư mục |
|---|---|---|
| **API** | Quản lý tài khoản, phiên đăng nhập, vai trò, quyền, cây tài nguyên và nhật ký cho nhiều ứng dụng. Cung cấp API cho ứng dụng khách. | `api/` |
| **Web Core** | Trang quản trị: tạo ứng dụng, xem quyền và vai trò, quản lý người dùng, chính sách, API key. | `web/` |

Maox Auth không chứa nghiệp vụ của ứng dụng khách; ứng dụng khách nằm ngoài repo này. Ứng dụng khách giữ dữ liệu nghiệp vụ trong cơ sở dữ liệu riêng và chỉ hỏi Maox Auth hai câu: *người dùng này là ai* và *họ được phép làm gì*.

## Các đặc điểm chính

- **Đa ứng dụng (multi-app)**: mỗi ứng dụng có người dùng, vai trò, quyền và tài nguyên tách biệt hoàn toàn.
- **Ba lớp phân quyền**: vai trò (RBAC), cây tài nguyên có kế thừa (ReBAC) và chính sách theo ngữ cảnh (ABAC-lite). Xem [Mô hình phân quyền](02-mo-hinh-phan-quyen.md).
- **Khai báo bằng manifest**: ứng dụng khách gửi một tệp mô tả loại tài nguyên, quyền và vai trò; Maox Auth tự thiết lập. Xem [Tích hợp ứng dụng khách](03-tich-hop.md).
- **Tự quản trị**: trang quản trị Core thực chất là một ứng dụng tên `maox_core`, được phân quyền bằng chính hệ thống này (dogfooding).

## Quy trình tích hợp

Một ứng dụng mới đi qua năm bước:

```
1. Tạo tài khoản trên Core          → trở thành chủ tổ chức
2. Tạo ứng dụng trên Core           → nhận mã ứng dụng (app code) và API key
3. Cấu hình vào ứng dụng khách      → mã ứng dụng và API key đưa vào .env của ứng dụng khách
4. Chạy ứng dụng khách              → tự gửi manifest lên Maox Auth
5. Maox Auth thiết lập              → loại tài nguyên, quyền, vai trò của ứng dụng
```

Sau bước 5, ứng dụng khách tạo tài nguyên (ví dụ cửa hàng) qua service API, và hỏi Maox Auth để kiểm tra quyền ở mỗi thao tác. Hướng dẫn từng bước ở [Bắt đầu nhanh](01-bat-dau-nhanh.md).

## Vai trò của từng thành phần

| | Maox Auth | Ứng dụng khách |
|---|---|---|
| Tài khoản, phiên, JWT | Cấp và quản lý | Chỉ xác minh token bằng JWKS |
| Loại tài nguyên, quyền, vai trò | Lưu và áp dụng | Khai báo trong manifest |
| Cây tài nguyên (id, loại, cha, tên) | Lưu | Tạo, sửa, xoá qua service API |
| Gán vai trò cho người dùng | Lưu và kiểm tra | Gọi API để gán |
| Dữ liệu nghiệp vụ (sản phẩm, giá, đơn hàng…) | Không biết | Lưu trong DB riêng, tham chiếu bằng `entity_id` |

## Mục lục tài liệu

1. [Bắt đầu nhanh](01-bat-dau-nhanh.md): chạy Maox Auth và tạo ứng dụng đầu tiên.
2. [Mô hình phân quyền](02-mo-hinh-phan-quyen.md): khái niệm và cách tính quyền.
3. [Tích hợp ứng dụng khách](03-tich-hop.md): manifest, service API, luồng xác thực.
4. [Kiến trúc và triển khai](04-kien-truc.md): mã nguồn, dịch vụ, cấu hình.
5. [Giao diện](05-giao-dien.md): quy chuẩn UI/UX.
6. [Cơ sở dữ liệu](06-co-so-du-lieu.md): lược đồ và hàm SQL.
