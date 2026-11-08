# Giao diện (UI/UX)

Mẫu giao diện chuẩn cho **web Core** (`maox_core`). Các thành phần dùng chung nằm trong `web/src/components/ui/`.

## 1. Bố cục

Hai bố cục khác nhau theo kích thước màn hình (mốc 900px), cùng một bộ mục điều hướng.

- **Desktop (≥ 900px)**: thanh bên trái cố định 248px. Từ trên xuống: tên thương hiệu, **Ứng dụng**, **Hồ sơ**; khi đang ở trong một app thì thêm mã app và sáu mục Tài nguyên, Phân quyền, Người dùng, Chính sách, Tích hợp, Nhật ký; dưới cùng là avatar kèm tên, bấm mở menu Đăng xuất. Nội dung ở bên phải, rộng tối đa 960px.
- **Trang Ứng dụng**: tiêu đề, nút **Tạo ứng dụng**, ô tìm kiếm, lưới thẻ ứng dụng (tên, mã, số người dùng và tài nguyên).
- **Trang một ứng dụng**: tên và trạng thái, mã ứng dụng, rồi nội dung của mục đang chọn ở thanh bên.
- **Đăng nhập, đăng ký**: một cột ở giữa, chỉ có tên thương hiệu và form.
- **Điện thoại (< 900px)**: thanh trên gọn (thương hiệu và avatar), thanh điều hướng cố định ở dưới cùng gồm icon và nhãn ngắn. Ngoài app có hai mục Ứng dụng và Hồ sơ; trong app thay bằng sáu mục của app, kèm liên kết quay lại ở đầu trang. Lưới thẻ một cột, bảng chuyển thành thẻ.

## 2. Bảng màu, font, CSS

Nền be (`#f4f3ef`, `#fafaf7`), màu nhấn **đen than** (`#1C1C1A`), phong cách minimalistic (nút bo tròn hoàn toàn, viền mảnh, nhiều khoảng trắng).

| Vai trò | Màu | Dùng cho |
|---|---|---|
| Nền trang | `#F4F3EF` | Nền toàn trang |
| Bề mặt | `#FAFAF7` | Thẻ, chip, ô tìm kiếm |
| Bề mặt đậm | `#EBE9E2` | Pill trạng thái, hover |
| **Chủ đạo** | `#1C1C1A` | Nút chính, chip đang chọn, avatar |
| Chữ | `#1C1C1A` | Tiêu đề, nội dung |
| Chữ phụ | `#77756D` | Mô tả, nhãn, ngày tháng |
| Viền | `#E0DED5` | Khung thẻ, đường kẻ |

Trạng thái: xanh lá `#166534` (hoạt động), cam `#92400E` (chờ/cảnh báo), đỏ `#B91C1C` (khoá/xoá).

- **Font**: tiêu đề / mục cần chú ý dùng **Lexend**; chữ nội dung dùng **Be Vietnam Pro**. Chỉ hai font này (mã/ID cũng dùng Be Vietnam Pro, không monospace).
- **CSS**: một file chung `web/src/styles/globals.css`, không dùng Tailwind hay thư viện UI; mọi màn tái dùng cùng bộ class (`card`, `table`, `pill`, `page-title`, `section-title`, `form`…).
- **Bảng trên điện thoại** tự chuyển thành thẻ nhờ thuộc tính `data-label`, không cuộn ngang.

## 3. Thành phần

- **Chip**: nút bo tròn hết, viền mảnh; đang chọn thì nền đen than chữ trắng. Dùng cho điều hướng và tab.
- **Ô tìm kiếm**: hình viên thuốc, viền mảnh, biểu tượng kính lúp bên trái; giá trị lưu trong URL (`?q=`).
- **Thẻ ứng dụng**: bo 20px, viền mảnh; hover đổi viền sang đen than. Không có thẻ nền đen, banner hay thẻ hồ sơ.
- **Biểu tượng**: dùng `lucide-react`, nét 1.75px.
- **Tạo mới**: chỉ có nút "Thêm …" trên đầu bảng; bấm → **panel trượt từ bên phải** chứa form → gửi → đang tải → hoàn tất → tự đóng. Lỗi hiện trong panel.
- **Cột hành động**: cuối mỗi hàng bảng là nút ⋮ (3 chấm dọc); bấm → **dropdown** thả ngay dưới nút (xoá/thu hồi màu đỏ), bấm ra ngoài thì đóng.

