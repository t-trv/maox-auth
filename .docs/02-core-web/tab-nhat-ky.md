# Tab Nhật ký

[← Web Core](README.md) · Route: `/apps/:code/audit` · ✅ API: `GET /apps/{code}/audit?limit=100`

## Mục đích

Xem **ai đã làm gì, lúc nào** trong app. Dữ liệu ở bảng `audit_logs`.

## Bảng

| Cột | Nội dung |
|---|---|
| Thời gian | Mới nhất trước, múi giờ `Asia/Ho_Chi_Minh` |
| Người thực hiện | Email, hoặc "hệ thống" (thao tác do service API hoặc manifest) |
| Hành động | Mã hành động, ví dụ `app.update` |
| Chi tiết | Dữ liệu sau thay đổi, dạng JSON |

Chỉ 100 dòng gần nhất.

## Chưa có

- 🟡 Bộ lọc (người thao tác, hành động, ngày) và nút "Tải thêm".
- ⚪ Hiện dữ liệu **trước / sau** thay vì chỉ "sau".
- ⚪ Thời gian giữ nhật ký.
