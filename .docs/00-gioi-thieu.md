# Tổng quan

- **maox-auth** là service phục vụ phân quyền, dùng chung cho nhiều ứng dụng. Nó giữ phần chung: tài khoản, cây tài nguyên, vai trò, quyền, chính sách.
- **maox-demo** là một ứng dụng dùng service này để phân quyền. Nó có nghiệp vụ cơ bản là quản lý tài nguyên, để thử tích hợp xác thực và phân quyền với maox-auth.

Ký hiệu trạng thái dùng trong mọi trang:

| Ký hiệu | Ý nghĩa |
|---|---|
| ✅ | Đã có trong code |
| 🟡 | Đã chốt hướng, chưa code |
| ⚪ | Đề xuất, cần thảo luận |

## Có hai giao diện

| | Cổng | Dành cho | Tài liệu |
|---|---|---|---|
| **Web Core** (`web/`) | 5180 | Chủ ứng dụng: tạo app, khai báo loại tài nguyên, quyền, vai trò, xem người dùng | [02-core-web](02-core-web/README.md) |
| **maox-demo** (`maox-auth-demo/`) | 5190 | Người dùng cuối của một app: đăng nhập bằng app code, tạo tài nguyên dạng thư mục lồng nhau, mời người khác | [03-demo](03-demo/README.md) |

Ứng dụng thật có nghiệp vụ riêng (DB riêng, backend riêng) thì dùng thêm [Service API](04-tich-hop/service-api.md) với API key. maox-demo không cần phần này.

## Cách dùng

1. Vào Web Core, tạo tài khoản, tạo app và các loại tài nguyên (resource type). Lấy **app code**.
2. Vào maox-demo, đăng nhập bằng app code.
3. Tạo tài nguyên theo các loại đã khai báo, hiển thị dạng thư mục: một space chứa space con, space con chứa tiếp, cứ lồng nhau.
4. Mời người khác bằng email và chọn vai trò. Người được mời chỉ thấy và làm được những gì được cấp.

## Cây tài liệu

```
.docs/
├── 00-gioi-thieu.md          file này
├── 01-khai-niem.md           loại tài nguyên, tài nguyên, quyền, vai trò, chính sách, cách tính quyền
├── 02-core-web/              Web Core, từng màn hình
├── 03-demo/                  maox-demo, từng màn hình
├── 04-tich-hop/              API cho ứng dụng: /my (người dùng), /service (backend khách)
├── 05-ky-thuat/              kiến trúc, cơ sở dữ liệu, giao diện, chạy thử
└── 99-cau-hoi-mo.md          các điểm chưa chốt
```

Đọc theo thứ tự: [Khái niệm](01-khai-niem.md) → [Web Core](02-core-web/README.md) → [maox-demo](03-demo/README.md) → [Tích hợp](04-tich-hop/api-my.md) → [Câu hỏi mở](99-cau-hoi-mo.md).
