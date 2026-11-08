# maox-demo

[← Tổng quan](../00-gioi-thieu.md) · Cổng **5190** · Vite + React 19 + Tailwind v4, thư mục `maox-auth-demo/`

Một ứng dụng dùng maox-auth để xác thực và phân quyền. Nghiệp vụ của nó là **quản lý tài nguyên cơ bản**: không có nghiệp vụ cụ thể nào (camera, cửa hàng…). Loại tài nguyên nào chủ app khai báo ở [Web Core](../02-core-web/tab-tai-nguyen.md) thì người dùng tạo được tài nguyên loại đó ở đây.

Mục đích: thử toàn bộ đường tích hợp (đăng nhập theo app code, cây tài nguyên, kế thừa quyền, mời người, đổi vai trò) mà không phải viết nghiệp vụ.

## Màn hình

| Màn | Tài liệu | Trạng thái |
|---|---|---|
| Đăng nhập, đăng ký theo app code | [dang-nhap.md](dang-nhap.md) | ✅ |
| Cây tài nguyên: tạo, đổi tên, xoá | [tai-nguyen.md](tai-nguyen.md) | ✅ |
| Mời người và quyền truy cập | [moi-nguoi-dung.md](moi-nguoi-dung.md) | ✅ |

## Luồng chính

```
Web Core: tạo tài khoản → tạo app → khai báo loại tài nguyên → lấy app code
   │
   ▼
maox-demo: đăng nhập (app code + email + mật khẩu)
   │
   ├── Tạo space ──► Space con ──► tài nguyên loại khác … (lồng nhau)
   │
   └── Mời ──► email + vai trò ──► quyền kế thừa xuống bên trong
```

## Kiến trúc

Chỉ có phần trình duyệt, **không có server riêng, không có API key**.

```
Trình duyệt ──► nginx (5190) ──/api/──► maox-auth api (8010)  /api/v1/auth/*, /api/v1/my/*
```

- nginx phục vụ file tĩnh và chuyển `/api/` sang maox-auth, nên không cần CORS.
- Token lưu `localStorage['maox_demo_tokens']`, gặp 401 thì tự refresh một lần.
- Mọi dữ liệu đi qua [API `/my`](../04-tich-hop/api-my.md): app lấy từ token, không cần khai báo cấu hình app nào trong demo.

## Mã nguồn

```
maox-auth-demo/src/
├── api.ts       fetch /api/v1, token, refresh khi 401, login/signup/logout
├── App.tsx      chuyển giữa Login và Home
├── Login.tsx    đăng nhập / đăng ký
└── Home.tsx     cây bên trái, chi tiết, bên trong, quyền truy cập, hai modal (Tạo, Mời)
```

Chạy: `cd maox-auth-demo && docker compose up -d --build` rồi mở `http://localhost:5190`.
