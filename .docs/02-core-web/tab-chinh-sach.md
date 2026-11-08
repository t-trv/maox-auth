# Tab Chính sách

[← Web Core](README.md) · Route: `/apps/:code/policies` · ✅ API: `/apps/{code}/policies`

## Mục đích

Thêm **điều kiện** lên quyền đến từ vai trò. Chính sách chỉ **thu hẹp** quyền, không bao giờ cấp thêm.

| Kiểu | Ý nghĩa | Ví dụ |
|---|---|---|
| **Chặn** (`deny`) | Điều kiện đúng thì cấm. Không có điều kiện = cấm luôn, kể cả superuser | Cấm vai trò `viewer` ngoài mạng nội bộ |
| **Chỉ cho phép khi** (`allow`) | Quyền chỉ có hiệu lực lúc điều kiện đúng | Chỉ cho `operator` làm việc 08:00–18:00 |

## Bảng

| Cột | Nội dung |
|---|---|
| Tên | Tên chính sách, nhãn vai trò áp dụng, nhãn **Đã tắt** nếu tạm tắt |
| Kiểu | **Chặn** (đỏ) / **Chỉ cho phép khi** (xanh) |
| Điều kiện | Viết thành câu, hoặc "không điều kiện" |
| ⋮ | **Tắt** / **Bật**; **Xoá** |

## Thêm chính sách

| Trường | Mô tả |
|---|---|
| Tên | Bắt buộc |
| Kiểu | Chặn / Chỉ cho phép khi |
| Vai trò | Một vai trò, hoặc "Mọi người" |
| Giờ từ, Giờ đến | Khoảng giờ trong ngày (múi giờ `POLICY_TZ`, mặc định `Asia/Ho_Chi_Minh`) |
| Dải IP | Các CIDR cách nhau bằng dấu phẩy, ví dụ `10.0.0.0/8` |

Điều kiện hỗ trợ ở engine: giờ (`time`), thứ trong tuần (`weekday`), dải IP (`ip`). Form hiện nhập được giờ và IP. 🟡 Thứ trong tuần, phạm vi theo tài nguyên, và chọn quyền cụ thể (hiện áp cho mọi quyền) chưa có trên form.

## Áp dụng ở đâu

Chính sách được đánh giá mỗi lần kiểm quyền (`/service/check`, `/my/*`). Điều kiện lấy từ `context` của request (`ip`, `time`). Thiếu dữ liệu (ví dụ không có IP) thì điều kiện đó coi là **sai**: "Chặn" không áp, "Chỉ cho phép khi" không thoả (tức bị chặn).

⚪ `/my/*` chưa truyền IP người dùng vào `context` (xem [câu hỏi mở](../99-cau-hoi-mo.md)).
