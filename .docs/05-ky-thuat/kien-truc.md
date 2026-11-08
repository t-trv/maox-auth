# Kiến trúc và triển khai

Trang này mô tả cấu trúc mã nguồn, các dịch vụ và cấu hình của Maox Auth. Cách chạy nhanh ở [Bắt đầu nhanh](bat-dau-nhanh.md).

```
maox-auth/
├── api/            FastAPI + psycopg3 (SQL thuần) + PostgreSQL
├── web/            Next.js 15 (trang quản trị Core)
├── .docs/          tài liệu này (docsify)
└── docker-compose.yml
```

## 1. Dịch vụ & cổng

| Dịch vụ | Cổng | Ghi chú |
|---|---|---|
| `postgres` | 5436 | DB `maox` |
| `api` | 8010 | Prefix `/api/v1`; JWKS ở `/.well-known/jwks.json`; `/health` |
| `docs` | 3030 | Tài liệu (nginx) |
| `web-core` | 5180 | Trang quản trị `maox_core` |

Chạy: `docker compose up -d --build`. Web (Server Component / Server Action của Next) gọi API trực tiếp qua `API_URL`; trình duyệt không gọi API.

## 2. Backend (`api/app/`)

Luồng **Router → Service → DB**. Router mỏng (nhận request, gọi service, commit, trả `response_model`); service chứa nghiệp vụ và SQL, **không commit**.

```
app/
├── main.py           lifespan (mở pool, migrate, ensure key/core), CORS, routers
├── core/             config · db (pool, set_fields) · migrate · keys · auth (JWT, API key) · exceptions · schemas
├── domains/
│   ├── auth/         router · service (đăng ký, đăng nhập, hồ sơ) · sessions (JWT, refresh token xoay vòng)
│   ├── apps/         router CRUD app + API key; deps (Actor, ViewApp, ConfigApp); bootstrap maox_core
│   ├── users/        router `/apps/{code}/users` + service tài khoản: tạo, sửa, khoá, xoá, vai trò toàn app
│   ├── rbac/         router + service quản trị loại, quyền, vai trò, chính sách; catalog = phần ghi dùng chung
│   ├── access/       engine kiểm quyền (hàm SQL + chính sách giờ/thứ/IP), explorer (cây xem được, ai có quyền), schemas dùng chung của `/service` và `/my`
│   ├── entities/     tạo, sửa, xoá tài nguyên (do `/service` và `/my` gọi)
│   ├── members/      thành viên và lời mời trên tài nguyên
│   ├── manifest/     áp dụng manifest do app khách nộp
│   ├── service_api/  router `/service/*` (API key): cửa duy nhất của app khách, ghép các domain khác
│   ├── my/           router `/my/*` (JWT người dùng): cây tài nguyên, mời người; dùng cho app chạy ở trình duyệt
│   └── events/       audit log: router `/apps/{code}/audit` + hàm `audit()` để các service ghi
```

Quy ước:
- Mỗi domain có `schemas.py`, `service.py` (và `router.py` nếu có endpoint); **commit chỉ ở router**.
- Mọi endpoint (trừ 204) có `response_model`. Không dùng `Any`/dict trần.
- Lỗi luôn dạng `{"detail": {"code": "...", "message": "..."}}` (kể cả lỗi validate và 404).
- Domain gọi nhau chỉ qua service, một chiều, không vòng. Router `service_api` ghép nhiều domain vì là cửa duy nhất của app service; dùng chung giữa `/service` và `/my` thì đặt ở domain (ví dụ `access`), không import chéo giữa hai router.
- Ghi loại, quyền, vai trò chỉ qua `rbac/catalog.py` (bootstrap, Core và manifest cùng dùng), cập nhật động qua `core.db.set_fields`.
- Route là `def` thường (FastAPI chạy trong threadpool); kết nối lấy từ pool qua dependency `get_db`, khởi động dùng `job_session()`.

### Lựa chọn thiết kế
- Dùng **psycopg3 + SQL thuần** thay SQLAlchemy async (yêu cầu gốc của dự án; schema và hàm SQL ở [Cơ sở dữ liệu](co-so-du-lieu.md)).

### Cơ chế chính
- **Token**: JWT RS256, khoá ký là tệp PEM trong `JWT_KEY_DIR` (`current.pem`, `previous.pem`), công khai qua JWKS. Refresh token xoay vòng, có cửa sổ ân hạn 30 giây, luôn trả trong body.
- **Phân quyền**: hàm SQL `rbac_check`, `list_accessible` tính vai trò và cây tài nguyên; `access/engine.py` áp chính sách.
- **Bốn nhóm API**: `/auth` + `/me` (JWT người dùng), `/my/*` (JWT người dùng của app, xem [API /my](../04-tich-hop/api-my.md)), `/apps/{code}/…` (JWT tài khoản Core), `/service/*` (API key, xem [Service API](../04-tich-hop/service-api.md)).
- **An toàn**: audit log mọi thay đổi (chống dò mật khẩu nên đặt rate limit ở reverse proxy).

### Biến môi trường chính
`DATABASE_URL`, `JWT_TTL_MINUTES` (60), `REFRESH_TTL_DAYS` (30), `REFRESH_MAX_DAYS` (90), `REFRESH_GRACE_SECONDS` (30), `CORS_ORIGINS`, `POLICY_TZ` (Asia/Ho_Chi_Minh), `JWT_KEY_DIR` (`./.keys`; Docker dùng volume `/keys`).

### Test
Pytest chạy trên Postgres thật (DB `maox_test`) bằng TestClient: `api/.venv/bin/python -m pytest -q` (hiện 63 test: auth, apps, rbac, service, members, manifest, my, migrate, engine, users + audit).

## 3. Frontend (`web/`)

Next.js 15 (App Router), React 19, TypeScript; `output: 'standalone'`. **Server-first**: Server Component gọi API trực tiếp, trình duyệt không bao giờ thấy token. Web chỉ phục vụ trang quản trị Core (`maox_core`). Mã nguồn nằm trong `web/src/`, mỗi thư mục có `index.ts`:

| Thư mục | Vai trò |
|---|---|
| `app/` | Route của Next (`page.tsx`, `layout.tsx`) |
| `components/` | View và leaf client của từng màn: Ứng dụng → tab Tài nguyên / Quyền & vai trò / Người dùng / Chính sách / Tích hợp / Nhật ký; Hồ sơ; `site-header` (đầu trang dùng chung, đặt trong `app/(main)/layout.tsx`) |
| `components/ui/` | Thành phần giao diện dùng chung: `Drawer`, `RowActions`, `NavLinks`, `UserMenu`, `Icon`, form, thẻ |
| `server/` | Lớp server: `serverApi`, `getMe`, token, middleware xác thực |
| `actions/` | Server Action (`mutate`, đăng nhập, đăng xuất, đăng ký) |
| `api/` | Gọi ghi dữ liệu từ client (`call`) và lỗi `ApiError` |
| `hooks/`, `utils/` | Hook (`useAction`, `useForm`) và hàm tiện ích |
| `config/`, `types/` | Hằng số, điều hướng và kiểu dữ liệu |
| `styles/` | **Một file CSS** `globals.css` |

### Luồng dữ liệu
```
Trình duyệt ──cookie HttpOnly──► Next (middleware ► Server Component) ──Bearer──► API
     ▲                                   │ đọc: serverApi()   ghi: Server Action mutate()
     └────── HTML / RSC (đã có dữ liệu) ◄┘
```
- **Đọc**: `page.tsx` → view (Server Component, `async`) → `serverApi<T>(path)` (`@/server`). 401 → `/login`; 404 → trang không tìm thấy. `getMe()` được `cache()` nên dùng nhiều nơi vẫn một lần gọi.
- **Ghi**: client leaf gọi `call(method, path, json)` → Server Action `mutate` (chỉ cho phép `/apps`, `/me/password`) → API → `revalidatePath` nên trang tự làm mới với dữ liệu mới. Lỗi trả về dạng dữ liệu (`ActionResult`) để Drawer / dropdown hiển thị.
- **Phiên**: hai cookie HttpOnly (`maox_core_*`): `_at` (access, hết hạn sớm hơn token 60 giây) và `_rt` (refresh). `middleware.ts` chặn trang khi chưa đăng nhập; khi `_at` hết hạn mà còn `_rt` thì **tự refresh ngay tại middleware** và chuyển cookie mới cho chính request đó. Đăng nhập/đăng xuất/đăng ký là Server Action (`loginAction`, `logoutAction`, `signupAction`).
- **Tìm kiếm** (`UrlSearch`) và **mở panel tạo mới** (`?new=1`) đều lưu trong URL để Server Component tự lọc / tự hiển thị.
- Giờ hiển thị luôn theo múi giờ `Asia/Ho_Chi_Minh` (server và trình duyệt giống nhau, không lệch hydration).

### Cấu trúc
- `server/` và `actions/` chỉ dùng phía server; `components/ui`, `api`, `hooks` an toàn cho client. Middleware ở `src/middleware.ts` gọi `authMiddleware` từ `@/server/middleware`.
- Mỗi tab / màn trong `components/` = một **view Server Component** (`*-tab.tsx`, `*-view.tsx`) + một **file leaf client** nhỏ (`*-actions.tsx`: nút thêm + Drawer, `RowActions`, checkbox…).

### Quy ước (skill `trvv-frontend-design`)
- `page.tsx`/`layout.tsx` là Server Component; `'use client'` chỉ ở component lá.
- Mọi thư mục `src/` có `index.ts` (barrel); import qua alias `@/…`; types gom ở `src/types`; không `any`; tên file kebab-case.
- Không Tailwind/thư viện UI; icon dùng `lucide-react`; chỉ hai font Lexend và Be Vietnam Pro.
- Mẫu tương tác chung: **nút "Thêm" → panel phải (`Drawer`)**, **bảng có cột hành động ⋮ → dropdown (`RowActions`)** — xem [Giao diện](giao-dien.md).

### Biến môi trường (web)
`API_URL` (Docker: `http://api:8010`, dev: `http://localhost:8010`), `SESSION_NAME` (`maox_core`), `COOKIE_SECURE=1` khi chạy HTTPS. Middleware được bundle lúc build nên Dockerfile đặt `API_URL`, `SESSION_NAME` ở cả build lẫn runtime.

