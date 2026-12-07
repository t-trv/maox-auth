# Phân quyền và manifest

Ký hiệu trạng thái 🟣 🟢 🟡 🔴: xem [Tổng quan](../tong-quan/00-gioi-thieu.md#ký-hiệu-trạng-thái). Mô hình hiện có xem ở [Mô hình phân quyền](../tong-quan/04-mo-hinh-phan-quyen.md).

**Hướng đi hiện tại:** làm **quyền (permission)** cho chắc trước. **Chính sách (policy)** chưa triển khai, sẽ bổ sung sau. Các việc về chính sách được xếp riêng ở bảng cuối, để đó chưa làm.

## Quyền

Cách quyền hoạt động: mỗi người được gán **vai trò** (ví dụ Người xem, Quản lý). Mỗi vai trò gồm nhiều **quyền** (ví dụ xem bài, sửa bài). Khi người dùng làm việc gì, hệ thống xem vai trò của họ có quyền đó không.

| | Việc | Nội dung | Mã | Ý kiến của anh |
|:-:|---|---|:-:|---|
| 🟣 | Chống tự nâng quyền | Mỗi vai trò có một số `level` (số càng lớn càng cao). Một người chỉ được thêm, sửa, gỡ vai trò thấp hơn vai trò cao nhất của chính họ. Làm sai sẽ bị từ chối (lỗi 403 `ROLE_ESCALATION`) | B4 | – |
| 🟣 | Super User | **Super User là gì:** là một tài khoản được đánh dấu đặc biệt trong một app. Người này **có mọi quyền ở mọi nơi trong app đó**, không cần được gán vai trò nào, và luôn được tính là cấp cao nhất. Ai bật được dấu này thì có toàn quyền. **Đã làm:** (1) mỗi lần bật hoặc tắt ghi một dòng nhật ký riêng (`user.superuser`); (2) Web Core hiện hộp cảnh báo trước khi bật; (3) chỉ bật được ở Web Core, app gọi qua API sẽ bị từ chối (403 `SUPERUSER_WEB_ONLY`) | B3 | – |
| 🟣 | Vai trò có hạn dùng | Khi gán vai trò có thể chọn ngày hết hạn; qua ngày đó vai trò tự mất tác dụng. **Đã làm:** API thêm thành viên và đổi vai trò nhận `expires_at` (phải ở tương lai); Web Core có ô chọn ngày và hiện hạn ở dòng thành viên. Chỉ áp cho người đã có tài khoản, lời mời vẫn có hạn riêng 14 ngày | B6 | – |
| 🟣 | Xem "ai đang có quyền gì" | **Đã làm:** trang chi tiết người dùng có mục "Vai trò theo từng nút": vai trò toàn app và vai trò ở từng nút, kèm hạn (vai trò hết hạn có nhãn đỏ). API: `GET /apps/{code}/users/{id}/roles` | B7 | – |
| 🟣 | Cây lớn có chậm không | **Đã đo** (script `api/tests/bench_tree.py`). Cây 11 nghìn nút: kiểm 1 nút 10 ms, liệt kê nút xem được 49 ms, kiểm 100 nút một lượt 187 ms, màn trình quản lý 0,6 giây. Cây 111 nghìn nút: kiểm 1 nút 14 ms, liệt kê 0,75 giây, màn trình quản lý 9 giây vì trả về cả 111 nghìn nút. **Kết luận:** đủ nhanh cho cây vài chục nghìn nút, chưa cần sửa. Khi cây lớn hơn thì làm màn trình quản lý tải theo trang | B8 | – |
| 🟢 | Vai trò kế thừa vai trò | Ví dụ "Quản lý" tự có hết quyền của "Nhân viên". **Đã chốt: không làm.** Chỉ làm khi có nhu cầu thật; hiện ba vai trò có sẵn và quyền dạng `*` là đủ | B10 | – |

## Chính sách (để sau)

Chính sách là **luật thêm vào ngoài quyền**, dùng điều kiện như địa chỉ IP hoặc giờ. Ví dụ: "chỉ cho vào từ mạng công ty". Chính sách có hai kiểu:
- **Chặn (`deny`)**: nếu điều kiện đúng thì bị chặn. Ví dụ: chặn mọi người dùng IP nước ngoài.
- **Bắt buộc (`allow`)**: người dùng **phải** thoả điều kiện mới được vào. Ví dụ: bắt buộc dùng IP công ty. Nếu có nhiều luật bắt buộc thì phải thoả **tất cả**. Tên `allow` (nghĩa là "cho phép") dễ hiểu nhầm thành "thoả điều kiện là được phép", trong khi thực tế là "không thoả thì bị chặn".

Phần này chưa triển khai. Khi quay lại làm chính sách thì xử lý các việc sau:

| | Việc | Nội dung | Mã | Ý kiến của anh |
|:-:|---|---|:-:|---|
| 🟡 | Luật chặn IP không chạy khi không biết IP | Nếu hệ thống không biết IP của người dùng thì luật "chặn IP này" bị bỏ qua, người cần chặn vẫn vào được. Hiện các API `/my/*` chưa gửi IP | B1 | – |
| 🟡 | Đổi tên `allow` cho dễ hiểu | Đổi thành `require` ("bắt buộc"), ghi rõ nhiều luật bắt buộc là phải thoả hết, kèm ví dụ | B2 | – |
| 🟡 | Chính sách gắn vào vai trò | Luật áp cho mọi nơi người đó giữ vai trò, chưa xét xem đang kiểm ở nút nào | B12 | – |

## Manifest

**Manifest** là bản khai báo của app: app có những quyền, vai trò, loại tài nguyên nào. App gửi lên Core mỗi lần khởi động.

| | Việc | Nội dung | Mã | Ý kiến của anh |
|:-:|---|---|:-:|---|
| 🟣 | Mức `level` trong manifest | Mỗi vai trò khai `level` bắt đầu từ 1, tăng dần. Mặc định: viewer 0, operator 50, admin 100 | B4 | – |
| 🟣 | `version` phải tự tăng bằng tay | Quên tăng thì Core bỏ qua manifest mới. **Đã làm:** Core so nội dung với bản đang áp dụng. Nếu version không tăng mà nội dung đã khác thì: trả về `reason: VERSION_NOT_HIGHER` và `content_changed: true`, ghi log cảnh báo "Hãy tăng version", ghi nhật ký `manifest.skip`. Nếu nội dung y hệt thì im lặng như cũ | C1 | – |
| 🟣 | Xem trước khi áp dụng | **Đã làm:** `PUT /service/manifest?dry_run=true` chạy thử, cho biết sẽ tạo, cập nhật, xoá gì nhưng không ghi gì (kể cả khi version chưa tăng). Chưa làm: Web Core hiện bảng so sánh | C2 | – |
| 🟣 | Lịch sử manifest | **Đã làm:** mỗi lần áp dụng thành công lưu một bản (nội dung và kết quả). API: `GET /apps/{code}/manifest/history` và `…/history/{version}`; Web Core tab Manifest hiện danh sách các version. Cần chạy migration 0010 | C4 | – |
