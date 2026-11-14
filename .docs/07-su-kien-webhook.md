# Sự kiện và webhook

Core báo cho app dịch vụ khi dữ liệu **của chính app đó** thay đổi ở phía Core (người dùng bị xoá, tài nguyên bị xoá hay đổi tên…). **Core chỉ báo; app làm gì với dữ liệu của mình là việc của app.**

## Tóm tắt

- App đăng ký một `webhook_url`. Core gửi sự kiện của app đó (và chỉ của app đó) tới đấy bằng `POST`.
- Mỗi sự kiện có `actor` cho biết ai gây ra, để app tự quyết định có cần đồng bộ hay không.
- Gửi lại khi lỗi trong tối đa 3 ngày. Lỡ thì có thể hỏi lại luồng sự kiện (`GET /service/events`).
- Người dùng bị xoá mềm vào **thùng rác**; sau 30 ngày Core tự **xoá vĩnh viễn** và báo `user.purged`.

## Phong bì chung

```json
{
  "id": "evt_000000000123",
  "type": "user.deleted",
  "created_at": "2026-11-13T07:30:00+00:00",
  "app_code": "maox_clb",
  "actor": { "type": "user", "id": "…" },
  "data": { }
}
```

| Trường | Ý nghĩa |
|---|---|
| `id` | Duy nhất, tăng dần trong toàn hệ thống. Dùng để bỏ qua sự kiện đã xử lý và làm con trỏ cho `GET /service/events` |
| `type` | `<đối tượng>.<hành động>`, bảng bên dưới |
| `actor.type` | `user` (tài khoản Core thao tác trên giao diện, `id` = mã tài khoản), `service` (app gọi bằng API key, `id` = mã key), `system` (job tự động của Core, ví dụ xoá thùng rác quá hạn) |
| `data` | Chỉ có mã định danh, không có thông tin cá nhân |

### Dùng `actor` để phân loại

- `service`: việc do chính app gây ra qua API; app đã tự đồng bộ lúc gọi nên thường bỏ qua.
- `user` và `system`: việc xảy ra ngoài tầm app; app **cần đồng bộ**.

Sự kiện do chính app gây ra vẫn được gửi (để luồng sự kiện đầy đủ). Việc bỏ qua do app quyết định.

## Các loại sự kiện

### Người dùng

| `type` | Khi nào | `data` | App nên làm |
|---|---|---|---|
| `user.deleted` | Xoá mềm (vào thùng rác) | `user_id`, `deleted_at`, `purge_at` | Ẩn khỏi giao diện, **chưa** xoá dữ liệu |
| `user.restored` | Khôi phục từ thùng rác | `user_id` | Hiện lại |
| `user.purged` | Xoá vĩnh viễn (thủ công hoặc hết hạn thùng rác) | `user_id`, `purged_at` | **Xoá hoặc ẩn danh dữ liệu cá nhân** của mã này. Core không đợi app xác nhận |
| `user.locked`, `user.unlocked` | Khoá, mở khoá | `user_id` | Chặn hoặc cho dùng |
| `user.renamed` | Đổi họ và tên (tab Người dùng hoặc `PATCH /service/users/{id}`) | `user_id`, `name` | Nếu app có lưu bản sao họ tên thì cập nhật theo. Chỉ phát khi tên thật sự đổi |

Sau `user.deleted`: người đó không đăng nhập được, mọi phiên bị thu hồi (token đã cấp còn dùng tới khi hết hạn, tối đa `API_JWT_TTL_MINUTES`). `user.purged` luôn đến sau `user.deleted` của cùng `user_id`.

### Tài nguyên (entity)

| `type` | Khi nào | `data` |
|---|---|---|
| `entity.deleted` | Nút bị xoá (kèm toàn bộ nút con) | `entity_id`, `type` (loại tài nguyên), `child_ids` (mọi nút con cháu đã bị xoá theo) |
| `entity.renamed` | Đổi tên | `entity_id`, `name` |

Dự kiến, **chưa có**: `role.assigned`, `role.revoked`.

## Đăng ký webhook

Hai cách, cùng kết quả:

- Web Core: app → tab **Tích hợp** → mục **Webhook** → Đăng ký.
- API (API key của app):

```
PUT /api/v1/service/webhook      {"url": "https://app.example/hooks/maox", "events": ["user.deleted", "user.purged"]}
```

`events` bỏ trống (hoặc `null`) = nhận mọi loại. Lần đầu, kết quả có `secret` (dạng `whsec_…`) **chỉ hiện một lần**; lưu lại để xác minh chữ ký. Các lệnh khác:

| Lệnh | Việc |
|---|---|
| `GET /service/webhook` | Cấu hình hiện tại, kèm `pending` (đang chờ gửi) và `failed` (đã bỏ cuộc) |
| `POST /service/webhook/secret` | Tạo secret mới (cái cũ ngừng dùng ngay) |
| `DELETE /service/webhook` | Gỡ; sự kiện đang chờ bị huỷ |

Cùng các lệnh này ở trang quản trị: `GET|PUT|DELETE /apps/{code}/webhook`, `POST /apps/{code}/webhook/secret`.

`url` phải truy cập được từ container `api` của Core. App trong cùng mạng Docker dùng tên container (ví dụ `http://maox_clb_api:8011/api/v1/webhooks/maox`).

## Nhận và xác minh

Core gọi `POST <url>` với body JSON như trên và các header:

| Header | Nội dung |
|---|---|
| `X-Maox-Signature` | `sha256=` + HMAC-SHA256 của **body thô** bằng `secret`, dạng hex |
| `X-Maox-Event-Id` | Giống `id` trong body |
| `X-Maox-Event-Type` | Giống `type` |

```python
import hashlib, hmac

def valid(secret: str, raw_body: bytes, header: str) -> bool:
    want = "sha256=" + hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(want, header)
```

Quy tắc cho app nhận:

1. Tính chữ ký trên **body thô** trước khi parse JSON; sai thì trả 401.
2. Trả **2xx** khi đã nhận, kể cả loại sự kiện app chưa quan tâm (không thì Core gửi lại mãi).
3. Trả lời trong 10 giây; việc nặng thì ghi hàng đợi rồi trả luôn.
4. **Xử lý lặp lại được**: cùng một sự kiện có thể đến nhiều lần (gửi lại, hoặc đồng bộ qua `GET /service/events`). Dùng `id` để bỏ qua.

## Gửi lại

- Mã khác 2xx, lỗi mạng hoặc quá 10 giây: thử lại sau 1 phút, 5 phút, 30 phút, 2 giờ, rồi cứ 6 giờ một lần.
- Quá `API_WEBHOOK_MAX_DAYS` (mặc định 3 ngày) kể từ lúc phát sinh thì bỏ cuộc (đếm vào `failed`).
- **Thứ tự theo từng đối tượng**: sự kiện sau của cùng một `user_id` / `entity_id` chờ sự kiện trước gửi xong, nên `user.deleted` luôn tới trước `user.purged`. Các đối tượng khác nhau có thể đến lệch thứ tự.

## Đồng bộ bù khi lỡ webhook

```
GET /api/v1/service/events?after=evt_000000000123&limit=100&type=user.purged
```

Trả danh sách sự kiện theo thứ tự tăng dần (`after` bỏ trống = từ đầu; `limit` tối đa 500; `type` tuỳ chọn). App lưu `id` của sự kiện xử lý cuối và hỏi định kỳ, hoặc mỗi khi khởi động.

Hỏi trạng thái một người dùng: `GET /service/users/{id}`:

| Kết quả | Nghĩa |
|---|---|
| 200, `status: "active"` hoặc `"locked"` | Bình thường |
| 200, `status: "deleted"`, `deleted_at` | Đang ở thùng rác |
| **410** `USER_PURGED` | Đã xoá vĩnh viễn |
| 404 `USER_NOT_FOUND` | Chưa từng có trong app này |

## Thùng rác người dùng

- Xoá: `DELETE /apps/{code}/users/{id}` (trang quản trị) hoặc `DELETE /service/users/{id}`. Đều là **xoá mềm**.
- Xem thùng rác: `GET /apps/{code}/users?trash=true`. Khôi phục: `POST …/users/{id}/restore`. Xoá vĩnh viễn ngay: `DELETE …/users/{id}/purge` (chỉ khi đang ở thùng rác).
- Tự xoá vĩnh viễn sau `API_TRASH_RETENTION_DAYS` (mặc định 30 ngày); job chạy mỗi 10 phút, actor `system`.
- Người ở thùng rác vẫn giữ email, nên chưa đăng ký lại bằng email đó được cho tới khi khôi phục hoặc xoá vĩnh viễn. Sau xoá vĩnh viễn, Core giữ một bản ghi mỏng (chỉ `user_id` và `purged_at`) để trả 410.

## Ví dụ: CLB

| Sự kiện | CLB làm |
|---|---|
| `user.deleted` | Đặt `members.deleted_at`, ẩn khỏi danh sách thành viên, số chờ duyệt và danh sách ban |
| `user.restored` | Bỏ `deleted_at` |
| `user.renamed` | Cập nhật `members.name` |
| `user.purged` | Xoá mã điểm danh, điểm danh, đăng ký hoạt động, trạng thái đọc thông báo, rồi hồ sơ |
| `entity.deleted` / `entity.renamed` (actor khác `service`) | Xoá hoặc đổi tên ban và hoạt động có `external_entity_id` tương ứng |

Điểm nhận: `POST /api/v1/webhooks/maox`, xác minh bằng `API_MAOX_WEBHOOK_SECRET`. Việc dữ liệu liên quan có mất theo hay không là quyết định của từng app.

## Cấu hình Core

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `API_TRASH_RETENTION_DAYS` | 30 | Số ngày ở thùng rác trước khi xoá vĩnh viễn |
| `API_WEBHOOK_MAX_DAYS` | 3 | Hạn thử lại webhook |

## Các bước cho app mới

1. Có API key; tạo endpoint nhận webhook theo các quy tắc ở trên.
2. Đăng ký (`PUT /service/webhook`), lưu `secret` vào cấu hình của app.
3. Với mỗi loại sự kiện cần quan tâm, quyết định cách xử lý (ẩn, xoá, ẩn danh). Dữ liệu cá nhân phải bị xoá khi nhận `user.purged`.
4. Khi khởi động, gọi `GET /service/events?after=<id cuối>` để bắt kịp phần đã lỡ.

## Họ tên: Core là nguồn duy nhất

Core cấp `user id`, email và họ và tên (nhập lúc đăng ký). App khách:

1. **Không hỏi lại họ tên** ở form đăng ký hay form hồ sơ. Form đăng ký của app gửi `email`, `name`, `password`, `password_confirm` sang `POST /auth/signup`.
2. **Lần đầu người dùng vào app**, tạo hồ sơ cục bộ và lấy `name` từ `GET /service/users/{id}` (hoặc `/me`). Đừng đoán từ email.
3. **Sau đó chỉ khai thông tin nghiệp vụ** của app (CLB: mã sinh viên, lớp, ban…). Không cho sửa họ tên trong app; muốn đổi thì đổi ở Core.
4. **Nếu lưu bản sao họ tên** (để tìm kiếm, sắp xếp, hiển thị nhanh), nhận `user.renamed` để cập nhật. Bản sao này chỉ là cache, bị lệch thì bù bằng `GET /service/users/{id}`.
