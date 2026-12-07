# maox-auth

**Maox Auth** (gọi tắt là Core) là dịch vụ xác thực và phân quyền dùng chung cho nhiều ứng dụng của hệ sinh thái Maox. Ứng dụng khách không tự làm tài khoản, vai trò, quyền: nó nhờ Core đăng nhập người dùng, lưu cây tài nguyên và hỏi "người này có được làm việc này trên tài nguyên kia không".

## Tổng quan

| Core làm | Core không làm |
|---|---|
| Tài khoản, mật khẩu, phiên (JWT RS256 + refresh token) | Dữ liệu nghiệp vụ của ứng dụng khách |
| Cây tài nguyên, vai trò, quyền, chính sách | Giao diện của ứng dụng khách |
| Kiểm quyền, liệt kê tài nguyên được phép | Gửi email, SSO bên thứ ba |
| Nhật ký thay đổi, API key, trang quản trị | Webhook, thông báo |

### Thành phần

| Thành phần | Thư mục | Công nghệ |
|---|---|---|
| API | [api/](api/) | FastAPI, psycopg3, PostgreSQL 16 |
| Web Core (trang quản trị) | [web/](web/) | Next.js 15, React 19, TanStack Query, zod |
| Tài liệu | [.docs/](.docs/) | docsify |

Ứng dụng khách mẫu nằm ở repo riêng `maox-auth-demo`.

### Ba lớp tiêu thụ

| Bên gọi | Xác thực | Nhóm API |
|---|---|---|
| Người dùng của một app | JWT của người đó | `/auth/*`, `/me`, `/my/*` |
| Backend app khách | API key `mx_live_…` | `/service/*` |
| Chủ ứng dụng (Web Core) | JWT của tài khoản trong app `maox_core` | `/apps/{code}/…` |

Chi tiết: [.docs/tong-quan/01-chi-tiet.md](.docs/tong-quan/01-chi-tiet.md) (tám trang từ cơ bản đến nâng cao: tính năng, tài khoản, phân quyền, Web Core, API, dữ liệu, vận hành, lộ trình; việc đang làm ở `.docs/module/`, hướng dẫn tích hợp ở `.docs/tich-hop/`; tổng quan ở [.docs/tong-quan/00-gioi-thieu.md](.docs/tong-quan/00-gioi-thieu.md)).

## Cấu hình: một file `.env` duy nhất

Cả repo chỉ có **một** file env ở gốc, mẫu là [.env.example](.env.example). Docker Compose đọc nó rồi chèn vào api và web lúc build và chạy; `api/` và `web/` không có file env riêng. Tên biến theo chuẩn tiền tố, tên trong `.env` là tên container đọc:

| Tiền tố | Dùng cho | Ví dụ |
|---|---|---|
| `POSTGRES_*` | CSDL | `POSTGRES_PASSWORD` |
| `API_*` | api | `API_CORS_ORIGINS`, `API_JWT_TTL_MINUTES` |
| `WEB_*` | web-core | `WEB_COOKIE_SECURE`, `WEB_SESSION_NAME` |

Biến nào không đặt thì dùng mặc định trong `docker-compose.yml` (chạy được ngay ở local). Gửi OTP qua Resend cần `API_RESEND_API_KEY` và `API_MAIL_FROM` (domain đã verify); để trống thì mã chỉ ghi ra log. Danh sách đầy đủ: [.docs/tong-quan/08-kien-truc-van-hanh.md](.docs/tong-quan/08-kien-truc-van-hanh.md#cấu-hình) mục Cấu hình.

## Chạy ở local

Cần Docker và Docker Compose. Không cần file `.env`.

```bash
docker compose up -d --build
```

`docker-compose.local.yml` (chọn bằng `COMPOSE_FILE=docker-compose.yml:docker-compose.local.yml` trong `.env`, mẫu `.env.example`) mở các cổng ra máy:

| Dịch vụ | Địa chỉ |
|---|---|
| Web Core | http://localhost:8010 |
| API | http://localhost:8011 (`/health`, `/docs`) |
| PostgreSQL | `localhost:8012` (DB và user là `maox`, mật khẩu theo `POSTGRES_PASSWORD`, mặc định `maox`) |
| Tài liệu | http://127.0.0.1:8013 (chỉ máy này, sửa được file `.md`) |
| pgweb | http://127.0.0.1:8014 |

Lần đầu: mở Web Core → Đăng ký → Tạo ứng dụng → tab Tích hợp để tạo API key.

Chạy test API (cần DB riêng `maox_pg_test` ở cổng 5436, không đụng DB thật):

```bash
docker compose --profile test up -d pg-test
cd api && .venv/bin/python -m pytest tests -q
docker compose --profile test rm -sf pg-test
```

Dừng: `docker compose down` (thêm `-v` để xoá cả dữ liệu).

## Chạy ở prod

Prod dùng cùng `docker-compose.yml` cộng `docker-compose.prod.yml`. **Không publish cổng nào**: chỉ `web-core` vào mạng `proxy-network` để nginx gateway chuyển vào. API, DB và docs không ra ngoài; trình duyệt chỉ gọi `/api/*` của Next, Next chuyển tiếp sang API trong mạng nội bộ.

Điều kiện một lần trên VPS: đã có Docker, mạng `proxy-network` (`docker network create proxy-network`) và gateway nginx trỏ mọi đường dẫn của `auth.maox.io.vn` vào `maox_auth_web:3000` (xem [.docs/tong-quan/08-kien-truc-van-hanh.md](.docs/tong-quan/08-kien-truc-van-hanh.md#triển-khai) mục Triển khai).

```bash
git clone git@github.com:t-trv/maox-auth.git && cd maox-auth
```

Tạo file `.env` từ mẫu (file duy nhất cần sửa trên prod, không commit):

```bash
cp .env.example .env
```

Trong `.env` phải đổi tối thiểu:

```
COMPOSE_FILE=docker-compose.yml:docker-compose.prod.yml
POSTGRES_PASSWORD=<openssl rand -hex 24>
API_CORS_ORIGINS=https://auth.maox.io.vn
WEB_COOKIE_SECURE=1
```

```bash
docker compose up -d --build
```

Cập nhật phiên bản mới:

```bash
git pull && docker compose up -d --build
```

Lưu ý: `POSTGRES_PASSWORD` chỉ có tác dụng khi volume Postgres được tạo lần đầu; đổi sau đó phải đổi cả trong DB.
