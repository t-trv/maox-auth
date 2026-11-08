# Tab Tích hợp

[← Web Core](README.md) · Route: `/apps/:code/integration` · ✅ API: `/apps/{code}`, `/apps/{code}/keys`

## Mục đích

Nơi chủ app lấy thông tin để nối ứng dụng với maox-auth, bật/tắt đăng nhập và xoá app. Hai khối: **cài đặt app** và **API key**.

## Cài đặt app

| Dòng | Hành vi |
|---|---|
| Mã ứng dụng | Chỉ đọc. Đặt vào `MAOX_APP_CODE` của ứng dụng khách; người dùng maox-demo nhập mã này để đăng nhập |
| Cho phép đăng nhập | Công tắc. Tắt = tạm dừng app: người dùng không đăng nhập được, API key bị từ chối, dữ liệu giữ nguyên (`PATCH /apps/{code}` `{status}`) |
| Xoá ứng dụng | Có hộp xác nhận. Xoá mềm (xem [Ứng dụng](ung-dung.md#đổi-tên-xoá)), sau đó về `/apps` |

## API key

Dùng cho backend ứng dụng khách gọi [Service API](../04-tich-hop/service-api.md). Ứng dụng chỉ chạy phía trình duyệt như maox-demo **không cần** API key.

| Thành phần | Hành vi |
|---|---|
| **Tạo key** | Panel phải, nhập tên (ví dụ "backend production"). Key `mx_live_…` hiện **đúng một lần** ngay trên trang, hãy lưu ngay |
| Bảng | Key (chỉ 12 ký tự đầu), Tên, Dùng lần cuối |
| **Thu hồi** | Menu ⋮, key bị vô hiệu ngay. Dòng giữ lại, ghi "(đã thu hồi)" |

Core chỉ lưu băm của key. Mỗi app có thể có nhiều key (theo môi trường); xoay key: tạo key mới, cập nhật backend, thu hồi key cũ.

| API | |
|---|---|
| `GET /apps/{code}/keys` | Danh sách |
| `POST /apps/{code}/keys` `{name}` | Tạo, trả `key` đầy đủ một lần |
| `DELETE /apps/{code}/keys/{id}` | Thu hồi |

## Chưa có

- 🟡 Thông tin kết nối để copy (địa chỉ API, JWKS).
- ⚪ Webhook báo cho backend khách khi tài nguyên đổi hoặc bị xoá.
- ⚪ Lịch sử manifest đã nộp.
