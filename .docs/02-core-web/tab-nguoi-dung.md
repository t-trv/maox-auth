# Tab Người dùng

[← Web Core](README.md) · Route: `/apps/:code/users` · ✅ API: `/apps/{code}/users`

## Mục đích

Xem **người dùng của app** (cặp `(user, app)`), khoá tài khoản và gán vai trò **toàn ứng dụng**. Tài khoản Core quản lý app không nằm ở đây.

Người dùng của app tự đăng ký ở [maox-demo](../03-demo/dang-nhap.md) hoặc được tạo qua [Service API](../04-tich-hop/service-api.md#tài-khoản).

## Bảng

| Cột | Nội dung |
|---|---|
| Tài khoản | Email hoặc tên đăng nhập (tài khoản nội bộ), kèm nhãn `superuser` nếu có |
| Vai trò | Vai trò **toàn app** đã gán (tên vai trò), hoặc — |
| Trạng thái | **Hoạt động** / **Đã khoá** |
| Đăng nhập cuối | Thời điểm, hoặc — |
| ⋮ | Hành động |

Vai trò gán trên từng tài nguyên (qua Mời) không hiện ở cột này.

## Hành động (⋮)

| Hành động | Hiệu lực | API |
|---|---|---|
| **Đổi vai trò** | Mở panel chọn một vai trò, áp cho toàn ứng dụng: người đó có quyền của vai trò trên **mọi** tài nguyên. Chọn "Không có" để gỡ | `PUT /apps/{code}/users/{id}/role` `{role_code}` |
| **Làm superuser** / **Bỏ superuser** | Superuser có mọi quyền, trừ khi bị chính sách chặn | `PATCH …/users/{id}` `{is_superuser}` |
| **Khoá** / **Mở khoá** | Khoá thì không đăng nhập được, mọi quyền vô hiệu ngay, các phiên bị đăng xuất | `PATCH …/users/{id}` `{status}` |

Quyền gọi: người xem app (đọc) và người cấu hình app (ghi).

## Chưa có

- ⚪ Tìm kiếm, lọc theo trạng thái.
- ⚪ Xem chi tiết một người: các vai trò theo từng tài nguyên, "kiểm tra vì sao có/không có quyền".
- ⚪ Xoá người dùng khỏi app trên giao diện (API `DELETE …/users/{id}` ở Service API).
