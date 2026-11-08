# Câu hỏi mở

[← Tổng quan](00-gioi-thieu.md)

Các điểm chưa chốt, và các việc đã chốt hướng nhưng chưa làm (🟡). Mỗi mục trỏ về trang liên quan.

## Việc đã chốt, chưa làm 🟡

1. **Quyền dự phòng** `space:<hành động>` cho loại chưa có quyền riêng, và ô chọn bớt quyền khi tạo loại. (Quyền xem/tạo/sửa/xoá tự tạo khi thêm loại đã làm.) → [tab Tài nguyên](02-core-web/tab-tai-nguyen.md#quyền-được-tạo-sẵn)
2. **`GET /apps/{code}/public`** để trang đăng nhập tra tên và trạng thái app, kèm link `?app=` khoá sẵn mã. → [Đăng nhập maox-demo](03-demo/dang-nhap.md)
3. **Chặn dò mật khẩu**: 5 lần sai trong 15 phút thì khoá tạm. → [Đăng nhập Web Core](02-core-web/dang-nhap-dang-ky.md)
4. **Mời nhiều email** một lần. → [Mời người](03-demo/moi-nguoi-dung.md)
5. **Bộ lọc nhật ký** và tải thêm. → [tab Nhật ký](02-core-web/tab-nhat-ky.md)

## Cần quyết định ⚪

### Tài khoản và app

6. Có bắt buộc **xác thực email** không (Web Core và từng app)?
7. Cho mỗi app **tắt tự đăng ký** (app nội bộ chỉ vào bằng lời mời)?
8. **Chia sẻ quyền quản lý app** cho tài khoản Core khác (vai trò `app_manager` đã có trong DB, chưa có giao diện).
9. **Thùng rác** cho app đã xoá mềm: khôi phục, và khi nào xoá thật?
10. Giao diện **đổi tên app** và đổi thời hạn token.

### Tài nguyên và quyền

11. Thuộc tính của loại tài nguyên: hiện chỉ là text. Có cần số, danh sách chọn, bắt buộc? (`attr_schema` đã có, panel Web Core chưa có ô nhập.)
12. **Sửa loại** đã tạo (tên, loại cha) thay vì xoá tạo lại.
13. Có **khoá vai trò `admin`** không cho bỏ quyền? (Hiện cột admin trong bảng đã khoá.)
14. Có cần **kế thừa vai trò** (role hierarchy)?
15. Điều kiện chính sách: thêm thứ trong tuần, phạm vi theo tài nguyên, chọn quyền cụ thể trên form.
16. `/my` truyền **IP người dùng** vào `context` để chính sách theo IP có tác dụng.

### Mời

17. Gửi **email mời** kèm link nhận, và thông báo cho người đã có tài khoản.
18. Lời mời hết hạn 14 ngày: hiện chỉ lọc theo hạn, chưa có job chuyển trạng thái.

### Tích hợp

19. **Webhook** báo backend khách khi tài nguyên đổi hoặc bị xoá (để dọn dữ liệu nghiệp vụ).
20. Nhật ký có ghi các lần kiểm quyền **bị từ chối** không (nhiều dữ liệu)?
