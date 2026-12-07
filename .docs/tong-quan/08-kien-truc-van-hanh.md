# Kiến trúc và vận hành

| Thành phần | Thư mục | Công nghệ | Cổng local (compose) | Cổng không Docker |
|---|---|---|---|---|
| API | `api/` | FastAPI, psycopg3 (SQL thuần) | 8011 (trong container 8010) | 8010 |
| Web Core | `web/` | Next.js 15, React 19, TanStack Query, zod, một file CSS | 8010 (trong container 3000) | 5180 |
| CSDL | volume `pgdata` | PostgreSQL 16 | 8012 | tuỳ `API_DATABASE_URL` |
| Tài liệu | `.docs/` | docsify qua nginx | 8013 | |
| pgweb (chỉ local) | | pgweb | 8014, chỉ `127.0.0.1` | |

Ký hiệu trạng thái 🟣 🟢 🟡 🔴: xem [Tổng quan](00-gioi-thieu.md#ký-hiệu-trạng-thái). Mã trong ngoặc là mã việc ở các trang [Module](../module/00-module.md).

| | Mục | Tình trạng |
|:-:|---|---|
| 🟣 | Chạy bằng Docker | `docker compose up -d --build`, cổng theo compose |
| 🟣 | Cấu hình | Cả 5 biến `API_OTP_*` đã truyền qua `docker-compose.yml` (E7) |
| 🟣 | Mã nguồn, cách mở rộng | API chia theo domain, Web theo `features/` |
| 🟣 | Kiểm thử | Có test `/service/users`, chia sẻ và xoá app; Web có test trình duyệt Playwright cho đăng ký, đăng nhập, quên mật khẩu (F5) |
| 🟡 | Triển khai | Migration 0007 cần app khách trước, Core sau; khoá JWT là file PEM xoay tay (E4, E5) |
| 🟣 | Cổng trong README | `README.md` và `README-QUICK.md` đã đúng cổng (F7) |

## Chạy

```bash
docker compose up -d --build     # local: nhờ COMPOSE_FILE trỏ docker-compose.local.yml trong .env
```

| Dịch vụ | Địa chỉ local | Ghi chú |
|---|---|---|
| `postgres` | `localhost:8012` | DB `maox`, user/mật khẩu `maox` |
| `api` | `http://localhost:8011` | `/health`, `/.well-known/jwks.json`, `/docs` |
| `web-core` | `http://localhost:8010` | Trình duyệt gọi `/api/*` của Next, Next chuyển sang `WEB_API_URL` |
| `docs` | `http://localhost:8013` | nginx phục vụ thư mục `.docs`, chỉ đọc nên sửa file là thấy ngay, không cần build |
| `pgweb` | `http://127.0.0.1:8014` | Xem CSDL |

Lần đầu: mở Web Core → Đăng ký → Tạo ứng dụng → tab Tích hợp tạo API key.

Dev không Docker: `cd web && npm install && npm run dev` (5180, mặc định trỏ API `http://localhost:8010`; muốn đổi thì export `WEB_*` trong shell); API: venv trong `api/`, `uvicorn app.main:app --port 8010` với `API_DATABASE_URL` trỏ Postgres.

Kiểm thử: `cd api && .venv/bin/python -m pytest -q` (74 ca kiểm thử, chạy trên Postgres thật, DB `maox_test` tạo lại mỗi lần). Web: `cd web && npm run typecheck && npm test` (Vitest: api-client, schema form, tiện ích). Trình duyệt: `cd web && npm run test:e2e` (Playwright, cần Postgres test 5436; tự chạy API cổng 8061 và web cổng 5191, CSDL `maox_e2e` tạo lại mỗi lần, đọc mã OTP từ log API).

## Cấu hình

Một file `.env` ở gốc repo (mẫu: `.env.example`) là nguồn duy nhất. Compose đọc nó rồi truyền vào container; **tên trong `.env` là tên container đọc**. Chuẩn tên: `POSTGRES_*` (CSDL), `API_*` (api), `WEB_*` (web-core). Không đặt giá trị trong Dockerfile hay code; mặc định local nằm ở `docker-compose.yml` (`${BIEN:-mac-dinh}`).

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `POSTGRES_DB` / `POSTGRES_USER` / `POSTGRES_PASSWORD` | `maox` / `maox` / `maox` | CSDL. Compose ghép thành `API_DATABASE_URL` cho api. Mật khẩu chỉ có tác dụng khi volume tạo lần đầu |
| `API_DATABASE_URL` | `postgresql://maox:maox@localhost:8012/maox` khi dùng cổng compose local | Chỉ đặt tay khi chạy api ngoài Docker |
| `API_JWT_KEY_DIR` | `./.keys` (Docker: `/keys`, volume) | Thư mục khoá ký; `previous.pem` giữ thêm đúng 1 TTL sau khi xoay khoá |
| `API_JWT_ISSUER` | `maox-auth` | Claim `iss` |
| `API_JWT_TTL_MINUTES` | 15 | TTL access token mặc định (app đặt ngắn hơn được) |
| `API_REFRESH_TTL_DAYS` / `API_REFRESH_MAX_DAYS` / `API_REFRESH_GRACE_SECONDS` | 30 / 90 / 30 | Hạn trượt, hạn tuyệt đối, ân hạn xoay |
| `API_AUDIT_RETENTION_DAYS` | 30 | Nhật ký thao tác cũ hơn số ngày này thì job nền xoá (mỗi giờ) |
| `API_CORS_ORIGINS` | `http://localhost:5180` | Phân tách bằng dấu phẩy |
| `API_POLICY_TZ` | `Asia/Ho_Chi_Minh` | Múi giờ đánh giá điều kiện `time`/`weekday` |
| `API_RESEND_API_KEY` | (trống) | Key Resend, **chỉ cần quyền gửi**. Trống = mail chỉ ghi ra log (local). Để trong `.env`, không đưa vào git |
| `API_MAIL_FROM` | (trống) | Địa chỉ gửi, thuộc domain đã verify trên Resend, ví dụ `no-reply@mail.maox.io.vn` |
| `API_OTP_TTL_MINUTES` | 10 | Hạn của mã OTP |
| `API_OTP_MAX_ATTEMPTS` / `API_OTP_RESEND_SECONDS` / `API_OTP_MAX_PER_HOUR` | 5 / 60 / 3 | Số lần nhập sai mỗi mã, giãn cách gửi lại, trần số mã quên mật khẩu mỗi giờ mỗi email (`API_OTP_VERIFY_MAX_PER_HOUR` = 5 cho mã xác minh). Chưa truyền qua compose (mặc định trong code); muốn đổi thì thêm vào `environment` của `api` |
| `WEB_API_URL` | `http://api:8010` (ngoài Docker: `http://localhost:8010`) | Địa chỉ API mà server Next gọi |
| `WEB_SESSION_NAME` | `maox_core` | Tiền tố cookie |
| `WEB_COOKIE_SECURE` | `0` | `1` khi chạy HTTPS |

Middleware Next được bundle lúc build nên `WEB_API_URL`, `WEB_SESSION_NAME` đặt cả lúc build và chạy (compose truyền qua `build.args` và `environment`). Core tự chặn dò mật khẩu và giới hạn đăng ký, quên mật khẩu theo IP thật (`API_LOGIN_MAX_FAIL_PER_HOUR` = 5, `API_IP_MAX_PER_HOUR` = 10, 0 = tắt); IP thật chỉ được tin khi backend app gửi kèm service key của đúng app.

## Mã nguồn API

Luồng **Router → Service → DB**, thư mục `api/app/`.

```
app/
├── main.py            lifespan: mở pool → migrate → ensure_key → ensure_core; CORS; gắn router
├── core/              config · db (pool, Db, job_session, set_fields) · migrate · keys (JWT/JWKS) · auth (JWT, API key) · exceptions · schemas
└── domains/
    ├── auth/          đăng ký, đăng nhập, hồ sơ; sessions (JWT, refresh xoay vòng); otp.py (mã email)
    ├── apps/          router app + API key; deps (Actor, ViewApp, ConfigApp); bootstrap (maox_core, mục mặc định)
    ├── users/         router /apps/{code}/users + service tài khoản (tạo, sửa, khoá, xoá, vai trò toàn app, lời mời)
    ├── rbac/          router + service loại / quyền / vai trò / chính sách; catalog = chỗ ghi duy nhất
    ├── access/        engine (kiểm quyền + chính sách), explorer (cây xem được, ai có quyền), schemas dùng chung /service và /my
    ├── entities/      tạo, sửa, xoá tài nguyên
    ├── members/       thành viên và lời mời trên tài nguyên, chống leo quyền
    ├── manifest/      áp dụng manifest
    ├── service_api/   router /service/* (API key): cửa duy nhất của backend khách
    ├── my/            router /my/* (JWT người dùng)
    └── events/        router /apps/{code}/audit + hàm audit()
```

**Quy ước (bắt buộc khi sửa)**

- Mỗi domain: `schemas.py` (Pydantic), `service.py` (nghiệp vụ + SQL), `router.py` nếu có endpoint. **Chỉ router commit**; service không commit.
- Mọi endpoint (trừ 204) có `response_model`; không trả `dict`/`Any` trần.
- Route là `def` thường (FastAPI chạy threadpool); kết nối lấy từ pool qua dependency `Db`. Việc chạy ngoài request (khởi động, migrate) dùng `job_session()`.
- Lỗi chỉ qua `core/exceptions.py` (`BadRequest`, `Unauthorized`, `Forbidden`, `NotFound`, `Conflict`, `Invalid`), dạng `(code, message)`.
- Domain gọi nhau **qua service, một chiều, không vòng**. Thứ dùng chung hai router (`/service`, `/my`) đặt ở domain (như `access`), router không import chéo nhau.
- Ghi loại / quyền / vai trò chỉ qua `rbac/catalog.py` (bootstrap, Web Core, manifest cùng dùng); cập nhật động qua `core.db.set_fields`.
- Quy tắc theo `source` đặt ở `rbac/service.py` (`_only_custom`, `update_type`, `set_role_permissions`); không rải ở router.
- Mọi thay đổi dữ liệu ghi `audit(db, app_id, actor, "đối_tượng.hành_động", …)`.
- SQL thuần có tham số (`%s`); không nối chuỗi từ input. Thay đổi schema = file migration mới.

**Cơ chế chính**

| Cơ chế | Cách làm |
|---|---|
| Token | RS256, khoá ký ở `JWT_KEY_DIR`; refresh token băm, xoay vòng, ân hạn 30 giây |
| Kiểm quyền | `rbac_check` / `list_accessible` (SQL) + `access/engine.py` (chính sách) |
| API key | `mx_live_…`, chỉ lưu băm; `last_used_at` cập nhật khi dùng |
| Cô lập | `app_id` trong mọi truy vấn; app lấy từ token (`/my`) hoặc từ key (`/service`), không từ input |

## Mã nguồn web

Next.js 15 App Router, React 19, TypeScript, `output: 'standalone'`. Trang là **client component** lấy dữ liệu bằng TanStack Query; `app/` chỉ giữ routing và layout. Token **không** vào JavaScript: nằm trong cookie HttpOnly, trình duyệt gọi route proxy `/api/*` của chính Next, proxy gắn Bearer rồi chuyển sang Core.

```
web/
├── src/
│   ├── app/                 chỉ routing + layout, giữ mỏng
│   │   ├── (auth)/          login, signup, forgot-password
│   │   ├── (dashboard)/     layout (AppShell + AuthProvider), apps, apps/[code]/[tab], profile
│   │   ├── api/             auth/login|signup|logout (đặt cookie), auth/[action] (verify-email, resend-otp, forgot-password, reset-password) và [...path] (proxy)
│   │   └── error.tsx, not-found.tsx, manifest.ts, pwa-icon/
│   ├── features/            mỗi tính năng tự chứa, khớp domain backend
│   │   ├── auth/            đăng nhập, đăng ký, hồ sơ, menu người dùng
│   │   ├── apps/            danh sách, tạo, chi tiết app, tab Tổng quan + Tích hợp (cài đặt, API key)
│   │   ├── users/           tab Người dùng
│   │   ├── rbac/            tab Tài nguyên (loại), Vai trò, Quyền, Chính sách
│   │   └── events/          tab Nhật ký
│   ├── components/
│   │   ├── ui/              button, form (Input, Switch…), card, list (List, ListRow), sheet (Drawer, DetailDrawer), row-actions, url-search, query-state (skeleton, lỗi + thử lại, queryGate)
│   │   └── layout/          app-shell, bottom-tabs (mobile), side-nav (desktop), page-header
│   ├── lib/                 api-client · env · session · proxy (server) · query-client · query-keys · utils
│   ├── hooks/               useApiMutation, useDebounce
│   ├── providers/           QueryProvider, AuthProvider
│   ├── config/              hằng số, điều hướng (`APP_TABS`)
│   ├── types/               `api.d.ts` sinh từ OpenAPI + kiểu dùng chung
│   ├── styles/              `tokens.css` + `globals.css`
│   └── middleware.ts        chặn trang khi chưa có cookie phiên
└── tests/                   Vitest (api-client, schemas, utils)
```

Mỗi feature có cùng khuôn: `api.ts` (hàm gọi API) · `schemas.ts` (zod cho form) · `types.ts` (kiểu, lấy từ `api.d.ts`) · `hooks/` (query + mutation) · `components/` · `index.ts` (cửa ra duy nhất).

**Luồng dữ liệu**

![Luồng dữ liệu web](images/luong-du-lieu-web.svg)

| Việc | Cách làm |
|---|---|
| Đọc | `useXxx(code)` = `useQuery` với khoá `['apps', code, loại]`; `queryGate(...)` hiển thị skeleton / lỗi kèm "Thử lại" |
| Ghi | `useApiMutation(fn, [khoá cần làm mới])`; sau khi xong, mọi dữ liệu dưới `['apps', code]` được làm mới. Form kiểm bằng zod (`parseForm`) trước khi gửi |
| Phiên | `/api/auth/login` đổi mật khẩu lấy token rồi đặt cookie `maox_core_at` (hết hạn sớm hơn token 60 giây) và `maox_core_rt`. Proxy thiếu `_at` hoặc bị 401 thì **tự refresh một lần** và gắn cookie mới vào response. Hết phiên → 401 → `api-client` chuyển về `/login` |
| Proxy | Chỉ cho nhóm `apps` và `me` (`PROXY_PREFIXES`); `login`/`signup`/`logout` và bốn endpoint OTP (`auth/[action]`) có route riêng, đều tự gắn `app_code=maox_core` |
| Tìm kiếm, mở panel tạo mới | `UrlSearch` và `?new=1` nằm trong URL; `page.tsx` (Server Component, mỏng) đọc `searchParams` rồi truyền xuống feature |
| Kiểu API | `npm run gen:api` sinh lại `types/api.d.ts` từ `/openapi.json` khi backend đổi schema; feature lấy kiểu qua `Schemas['TênOut']` |
| Giờ | Hiển thị theo múi giờ cố định `Asia/Ho_Chi_Minh` |

**Quy ước giao diện**

- `page.tsx`/`layout.tsx` là Server Component, mỏng; mọi thứ cần state/hook là `'use client'` ở feature.
- Import qua cửa ra của thư mục (`@/features/rbac`, `@/components`, `@/lib`); cấm import sâu vào feature khác. Chiều phụ thuộc: `app → features → components/lib/hooks/config/types`; `apps → users, rbac, events`; `users → rbac`; các feature khác không import ngược. Code chỉ chạy phía server (`lib/env|session|proxy`) lấy qua `@/lib/server`.
- Không `any`; tên file `kebab-case`; không Tailwind, không thư viện UI; icon `lucide-react`; hai font Lexend và Be Vietnam Pro.
- Màu, cỡ chữ, khoảng cách chỉ lấy từ biến trong `tokens.css`, spacing theo lưới 4px. Cấm hardcode mã hex.
- Mẫu tương tác ở [Mẫu giao diện dùng chung](05-web-core.md#mẫu-giao-diện-dùng-chung). Một file `globals.css` viết **mobile-first**: mặc định là điện thoại (390px), mở rộng bằng `min-width` ở 768px (tablet) và 1024px (desktop: sidebar thay thanh dưới, sheet thành panel phải, menu ⋮ thành popover, công tắc quyền thành ma trận). Danh sách là dòng thẻ dùng chung `List`/`ListRow`, không dùng `<table>`.
- Chuyển động chỉ dùng `transform`/`opacity`, thời lượng qua token (`--dur`, `--dur-fast`, `--stagger`); bật "giảm chuyển động" thì các token về 0. Không `transform` trên tổ tiên của phần tử `position: fixed` (sheet, menu), vì `fixed` sẽ neo theo tổ tiên đó.
- Quy tắc làm UI và cách tự chụp ảnh kiểm tra nằm ở `.claude/rules/trvv-ui-rules.md`.

## Cách mở rộng

| Muốn | Các bước |
|---|---|
| Thêm bảng / cột | 1. Tạo `api/db/migrations/NNNN_ten.sql`. 2. Cập nhật `schemas.py`, `service.py` của domain; thêm test. 3. Cập nhật mục [Bảng](07-du-lieu.md#bảng) |
| Thêm endpoint | 1. Schema vào `domains/<d>/schemas.py`; logic vào `service.py` (ghi audit nếu đổi dữ liệu); route mỏng vào `router.py` (commit ở đây). 2. Dùng chung cho `/service` và `/my` → đặt logic ở domain, hai router cùng gọi. 3. Test trong `tests/`; cập nhật mục [API](06-api.md#api) (bảng và mã lỗi) |
| Thêm domain | Tạo thư mục `domains/<ten>/` với `__init__.py` (xuất `router`), `schemas.py`, `service.py`, `router.py`; thêm vào danh sách router ở `main.py` |
| Thêm nguồn / quy tắc nguồn | Sửa ràng buộc `source` bằng migration, `rbac/catalog.py`, và các hàm kiểm tra ở `rbac/service.py`; cập nhật `SOURCE_LABEL` ở `web/src/config/constants.ts` |
| Thêm tab vào trang app | Thêm `[path, nhãn]` vào `APP_TABS` (`config/nav.ts`); trong feature phù hợp tạo `api.ts`, hook, `<ten>-tab.tsx`, xuất ở `index.ts`; đăng ký vào `TAB_VIEW` ở `features/apps/components/app-detail.tsx` |
| Thêm feature web | Tạo `features/<ten>/` theo khuôn (`api.ts`, `schemas.ts`, `types.ts`, `hooks/`, `components/`, `index.ts`), kiểu lấy từ `Schemas[...]` sau khi chạy `npm run gen:api` |
| Thêm thuộc tính điều kiện chính sách | Thêm vào `Rule.attr` (`rbac/schemas.py`) và `_rule` (`access/engine.py`) kèm test thuần ở `test_engine.py` |

## Kiểm thử

| File | Phủ |
|---|---|
| `test_auth` | đăng ký/đăng nhập, JWKS, refresh xoay vòng + ân hạn + dùng lại, đăng xuất, đổi mật khẩu, xoay khoá |
| `test_otp` | chưa xác minh không đăng nhập được, nội dung mail tối thiểu, hết lượt nhập sai và dùng một lần, giới hạn gửi lại, mã mới thay mã cũ, quên/đặt lại mật khẩu (thu hồi phiên), mã `verify` không đặt lại được mật khẩu, trả lời giống nhau với email lạ |
| `test_apps` | tạo app, bootstrap, API key, quyền Core, mô tả quyền |
| `test_rbac` | loại, quyền, vai trò, chính sách, Super User |
| `test_engine` | điều kiện chính sách (thuần, không DB) |
| `test_service` | `/service/*`: CRUD tài nguyên, luật loại cha, cô lập giữa app, kiểm phiên |
| `test_members` | cây xem được (`visible`), ai có quyền (`access`), đổi vai trò, chống leo quyền |
| `test_manifest` | version tăng dần (bằng/nhỏ hơn thì bỏ qua), mục trùng bị bỏ qua, đọc lại manifest, bỏ mục, mục do manifest chỉ đọc |
| `test_my` | `/my/*` |
| `test_explorer` | duyệt cây, quyền kế thừa theo vai trò |
| `test_users_audit` | quản lý người dùng, nhật ký, cô lập giữa app |
| `test_migrate` | chạy một lần, idempotent, nâng cấp DB cũ |

Quy tắc: mọi thay đổi hành vi kèm test; test chạy trên Postgres thật, không mock DB. Core không còn sự kiện, webhook và thùng rác nên không có test cho phần đó.

## Triển khai

- Một image API (`python:3.12-slim`, uvicorn) + một image web (Next standalone) + Postgres. Khoá ký phải nằm trên volume bền (`/keys`).
- Chạy nhiều instance API được: migration tuần tự nhờ advisory lock, API không giữ trạng thái trong bộ nhớ ngoài pool.
- Đặt reverse proxy (TLS, rate limit đăng nhập) phía trước; `WEB_COOKIE_SECURE=1` cho web.

**Compose: một bộ file cho local và prod**

| File | Dùng ở | Nội dung |
|---|---|---|
| `docker-compose.yml` | cả hai | postgres, api, web-core; **không publish cổng**; giá trị đổi theo môi trường đọc từ biến (có mặc định cho local) |
| `docker-compose.local.yml` | local | nạp qua `COMPOSE_FILE` trong `.env`: mở cổng 8012 (CSDL), 8011 (API), 8010 (web), chạy `docs` 8013 và `pgweb` 8014 |
| `docker-compose.prod.yml` | prod | chỉ `web-core` vào mạng `proxy-network` của gateway nginx |

Prod chỉ sửa **một file `.env`** (không commit, đã trong `.gitignore`): `cp .env.example .env` rồi đổi giá trị. Tối thiểu:

```
COMPOSE_FILE=docker-compose.yml:docker-compose.prod.yml
POSTGRES_PASSWORD=<openssl rand -hex 24>
API_CORS_ORIGINS=https://auth.maox.io.vn
WEB_COOKIE_SECURE=1
```

`.env` luôn cần `COMPOSE_FILE`: local = `docker-compose.yml:docker-compose.local.yml`, prod = `docker-compose.yml:docker-compose.prod.yml`.

Triển khai: `git clone` → `cp .env.example .env` và sửa như trên → `docker compose up -d --build`. Cập nhật: `git pull && docker compose up -d --build`.

Gateway nginx (dùng chung nhiều dịch vụ, mỗi dịch vụ một subdomain) nằm ngoài repo, tạo mạng một lần bằng `docker network create proxy-network`. Mỗi dịch vụ một file `server`: `80` chỉ chuyển HTTPS và trả `/.well-known/acme-challenge/`; `443` chuyển **mọi đường dẫn** vào `maox_auth_web:3000`. Mạng `maox-internal` (compose của Core tự tạo, chỉ `api` tham gia) cho dịch vụ khác cùng VPS, ví dụ maox-demo, gọi `maox_auth_api:8010`; không publish ra host. Không chuyển `/api` thẳng vào API: trình duyệt gọi `/api/*` của Next (đăng nhập, proxy kèm cookie phiên), API chỉ chạy trong mạng Docker nội bộ.

Xoay khoá ký: `python -m app.core.keys rotate` rồi khởi động lại API; token cũ còn hợp lệ trong 1 TTL nhờ `previous.pem`.
