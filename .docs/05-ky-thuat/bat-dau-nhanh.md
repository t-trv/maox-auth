# Bắt đầu nhanh

Hướng dẫn chạy Maox Auth trên máy và tạo ứng dụng đầu tiên để ứng dụng khách tích hợp.

## Yêu cầu

- Docker và Docker Compose

## 1. Khởi động

```bash
docker compose up -d --build
```

| Dịch vụ | Địa chỉ | Mô tả |
|---|---|---|
| `postgres` | `localhost:5436` | CSDL của Maox Auth |
| `api` | `http://localhost:8010` | API (`/health`, `/.well-known/jwks.json`) |
| `web-core` | `http://localhost:5180` | Trang quản trị Core |
| `docs` | `http://localhost:3030` | Tài liệu này |

## 2. Tạo ứng dụng trên Core

1. Mở `http://localhost:5180`, đăng ký tài khoản. Bạn trở thành chủ tổ chức.
2. Vào **Ứng dụng → Tạo ứng dụng**, nhập mã ứng dụng, ví dụ `my_app`.
3. Mở ứng dụng vừa tạo, vào tab **Tích hợp**, tạo **API key**. Key có dạng `mx_live_…` và chỉ hiển thị một lần.

## 3. Đưa cấu hình vào ứng dụng khách

Đặt mã ứng dụng và API key vào cấu hình của ứng dụng khách:

```
MAOX_URL=http://localhost:8010
MAOX_APP_CODE=my_app
MAOX_API_KEY=mx_live_...
```

Khi chạy, ứng dụng khách gửi manifest lên Maox Auth. Sau đó, tab **Phân quyền** của ứng dụng trên Core hiển thị các loại tài nguyên, quyền và vai trò mà manifest khai báo. Chi tiết ở [Tích hợp ứng dụng khách](../04-tich-hop/service-api.md).

## 4. Chạy kiểm thử

```bash
cd api && .venv/bin/python -m pytest -q
```

Kiểm thử chạy trên PostgreSQL thật (CSDL `maox_test`).

## Chạy phát triển không dùng Docker

```bash
cd web && npm install
npm run dev         # http://localhost:5180
npm run typecheck
```
