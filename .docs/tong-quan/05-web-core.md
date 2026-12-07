# Web Core

Trang quản trị của Maox Auth, thư mục `web/`. Dùng bởi chủ ứng dụng để tạo app, khai báo phân quyền và theo dõi người dùng. Kiến trúc code ở [Mã nguồn web](08-kien-truc-van-hanh.md#mã-nguồn-web).

Ký hiệu trạng thái 🟣 🟢 🟡 🔴: xem [Tổng quan](00-gioi-thieu.md#ký-hiệu-trạng-thái). Mã trong ngoặc là mã việc ở các trang [Module](../module/00-module.md).

| | Màn | Route | Làm gì |
|:-:|---|---|---|
| 🟣 | Đăng nhập, đăng ký, quên mật khẩu | `/login`, `/signup`, `/forgot-password` | Tài khoản Core, không cần đăng nhập sẵn |
| 🟣 | Tổng quan (trang chủ) | `/apps` | Số liệu gộp các app mình quản lý (số app, người dùng, người mới, hoạt động 7 ngày, tài nguyên), đồ thị người dùng mới và lượt đăng nhập theo ngày (7/30/90 ngày), người dùng theo app; nút tạo app. Danh sách app chỉ hiện ở mobile (desktop đã có ở sidebar) |
| 🟡 | Chi tiết app | `/apps/{code}/{tab}` | 5 tab, mỗi tab gộp vài mục, xem bảng dưới |
| 🟣 | Tài khoản | `/me` | Hồ sơ, tổ chức, đổi mật khẩu, đăng xuất. Desktop: bấm vào người dùng ở chân sidebar; mobile: mục **Tài khoản** ở thanh dưới. `/profile` cũ tự chuyển sang `/me` |

## Điều hướng

`/apps/{code}` chuyển tới `/apps/{code}/overview`. Tab không hợp lệ → 404. Chi tiết app có **10 tab**, mỗi mục một tab; địa chỉ cũ (`signup`, `tree`, `permissions`, `integration`) tự chuyển sang tab mới.

**Nguyên tắc:** mỗi mục một tab riêng, **không có tab con, không mở drawer cho phần cài đặt** (vì có nhiều form và thao tác). Cài đặt của một mục nằm ngay trong tab đó: block trên là cài đặt, block dưới là danh sách. Thanh tab cuộn ngang khi không đủ chỗ, không xuống dòng. Danh sách dạng **bảng** ở màn rộng và **thẻ** ở mobile.

| | Tab (`{tab}`) | Nhãn | Nội dung |
|:-:|---|---|---|
| 🟣 | `overview` | Tổng quan | Số liệu và thông tin app |
| 🟣 | `users` | Người dùng | Block trên **Đăng ký** (chế độ đăng ký, vai trò mặc định, lời mời); block dưới **Danh sách người dùng**: ô tìm theo tên, email, vai trò; khoá, vai trò toàn app (có ngày hết hạn), Super User; bấm dòng xem chi tiết kèm vai trò theo từng nút (B6, B7) |
| 🟡 | `resources` | Tài nguyên | Cây tài nguyên, bấm nút để gán vai trò (có hạn) |
| 🟣 | `types` | Loại tài nguyên | Bảng loại tài nguyên, thêm/sửa/xoá loại tự tạo |
| 🔴 | `access` | Phân quyền | Công tắc quyền × vai trò |
| 🟣 | `roles` | Vai trò | Bảng vai trò |
| 🔴 | `policies` | Chính sách | Chính sách (để sau) |
| 🟣 | `system` | Hệ thống | Tích hợp: cài đặt app, API key, người quản lý app |
| 🟣 | `manifest` | Manifest | Bản mới nhất, lịch sử version |
| 🟣 | `audit` | Nhật ký | 100 dòng gần nhất |

Chưa có: mời nhiều email một lần; bộ lọc và tải thêm cho nhật ký; bảng so sánh cho chạy thử manifest (C2).

**Khung điều hướng** (mobile-first, đổi bằng CSS):

| Cỡ màn hình | Điều hướng chính | Mục trong một app |
|---|---|---|
| Dưới 1024px | Thanh dưới cùng: **Tổng quan**, **Tài khoản** (icon đang chọn tô đặc); danh sách app nằm cuối trang Tổng quan | Chip cuộn ngang, chip đang chọn tự cuộn vào giữa |
| Từ 1024px | Sidebar trái: Tổng quan, **danh sách ứng dụng** (bấm là vào app, app đang mở được tô sáng, nút + tạo app); chân sidebar là người dùng, bấm vào mở trang Tài khoản `/me` (có Đăng xuất) | Chip xuống dòng, không cuộn |

Đầu mỗi trang dính trên cùng: (nút quay lại) + tiêu đề. Trong một app, tiêu đề là tên app kèm nhãn trạng thái.

## Mẫu giao diện dùng chung

| Mẫu | Hành vi |
|---|---|
| **Danh sách** | Mỗi mục là một **dòng thẻ** (avatar/icon, tiêu đề, dòng phụ, nhãn trạng thái, nút ⋮), một markup cho mọi cỡ màn hình. Chỉ hiện nhãn khi khác mặc định (vd. "Đã khoá") |
| **Tạo mới** | Nút "Thêm …" (mobile chỉ có dấu `+`, từ 768px kèm chữ) cùng hàng với ô tìm. Mở **Drawer**: sheet từ đáy trên mobile, panel phải trên desktop (`?new=1` cho trang Ứng dụng). Gửi → đang xử lý → hoàn tất → tự đóng; lỗi hiện trong sheet. Đóng bằng X, Esc hoặc bấm nền |
| **Xem chi tiết** | Bấm dòng mở **DetailDrawer** chỉ đọc. Dòng chỉ tóm tắt, chi tiết đầy đủ ở sheet |
| **Hành động dòng** | Nút ⋮ (`RowActions`) mở bottom sheet (mobile) hoặc popover ngay dưới nút (desktop); hành động nguy hiểm màu đỏ và **hỏi xác nhận** (khoá user, xoá, thu hồi) |
| **Tìm kiếm** | Ô tìm lưu trong URL `?q=`, Server Component tự lọc |
| **Nhãn nguồn** | `Hệ thống` / `Manifest` / `Tự tạo` ở mọi danh sách có `source` |
| **Giờ** | Luôn múi giờ `Asia/Ho_Chi_Minh` |
| **Chuyển động** | Nhẹ, chỉ `transform`/`opacity`: nhấn nút thu nhẹ, danh sách và trang hiện dần, sheet trượt. Tắt khi hệ điều hành bật "giảm chuyển động" |
| **Trạng thái dữ liệu** | Đang tải: khung chờ (skeleton). Lỗi: thông báo kèm nút **Thử lại**. Rỗng: câu giải thích (khác với "không có kết quả khớp") |

Mọi lỗi API hiện nguyên `message`; hành động ghi xong tự làm mới dữ liệu (TanStack Query). Form kiểm tra bằng zod trước khi gửi.

## Tài khoản Core

| Màn | Hành vi |
|---|---|
| Đăng nhập `/login` | Email + mật khẩu, app code ngầm định `maox_core`. Sai → thông báo chung (không lộ email có tồn tại). `EMAIL_NOT_VERIFIED` → chuyển sang bước nhập mã. Có liên kết **Quên mật khẩu?**. Thành công → route `/api/auth/login` đặt hai cookie HttpOnly `maox_core_at` (access) và `maox_core_rt` (refresh), token không trả về trình duyệt → `/apps` |
| Đăng ký `/signup` | Xem bảng dưới. Xong chuyển sang **bước xác minh**: nhập mã, có nút **Gửi lại mã**; đúng thì về `/login` (không tự đăng nhập) |
| Quên mật khẩu `/forgot-password` | Ba màn trên một trang. (1) Nhập email → **Gửi mã**. (2) Nhập mã → **Tiếp tục** (mã sai thì ở lại màn này, có **Gửi lại mã**, **Đổi email**). (3) Mã đúng mới hiện: mật khẩu mới (≥ 8 ký tự) nhập hai lần → **Đặt lại mật khẩu**, xong về `/login`; mọi phiên cũ bị đăng xuất. Thông báo ở màn 2 luôn trung tính ("Nếu email … có tài khoản…") |
| Tài khoản `/me` | Thẻ tài khoản (tên, email), nhóm **Tổ chức**, nhóm **Tài khoản** gồm **Đổi mật khẩu** (mở sheet; các phiên khác bị đăng xuất, phiên hiện tại giữ) và **Đăng xuất** |

Trường form đăng ký:

| Trường | Ràng buộc |
|---|---|
| Họ và tên | Bắt buộc (API trả 422 nếu thiếu) |
| Email | Bắt buộc, duy nhất trong `maox_core` |
| Tên tổ chức | Bắt buộc |
| Mật khẩu | Tối thiểu 8 ký tự |
| Nhập lại mật khẩu | Phải trùng mật khẩu; form gửi cả hai trường, Core cũng kiểm lại |

Server tạo user ở trạng thái chờ xác minh, một tài nguyên `tenant` mang tên tổ chức, gán user vai trò `tenant_owner` trên đó, rồi gửi mã OTP 6 số qua email. App tạo sau nằm dưới tổ chức này. Quy tắc mã: [Tài khoản và phiên](03-tai-khoan-phien.md#quy-tắc-mã-otp).

## Ứng dụng

Danh sách dòng (lưới 2 cột từ 768px, 3 cột từ 1024px): tên, mã, số người dùng, số tài nguyên, nhãn **Tạm dừng**; ô tìm theo tên/mã; bấm dòng vào `overview`.

**Tạo ứng dụng** (Drawer, `?new=1`):

| Trường | Ràng buộc |
|---|---|
| Mã app | `^[a-z][a-z0-9_]*$`, **không đổi sau khi tạo**; người dùng đăng nhập bằng mã này |
| Tên | Bắt buộc |

Server: kiểm quyền `app:create` trên tổ chức; tạo tài nguyên `app` dưới tổ chức; tạo mục sẵn có (xem [Mục tạo sẵn](04-mo-hinh-phan-quyen.md#mục-tạo-sẵn-cho-mỗi-app)). Lỗi: 409 `APP_CODE_TAKEN`, 422 sai định dạng.

## Tab Tổng quan

4 ô số (2×2 trên mobile, 1 hàng từ 768px) bấm được (người dùng, tài nguyên, vai trò, quyền; mở tab tương ứng) và thẻ thông tin: mã, mô tả, ngày tạo.

## Tab Người dùng

Mỗi dòng: họ tên và email, dòng phụ gồm vai trò toàn app (hoặc "Chưa có vai trò") và lần đăng nhập cuối, nhãn **Đã khoá** / **Super User** khi có. Bấm dòng mở chi tiết, gồm mục **Vai trò theo từng nút** (toàn app và từng nút, kèm hạn).

| Hành động ⋮ | Hiệu lực | API |
|---|---|---|
| Đổi vai trò | Gán một vai trò toàn app ("Không có" để gỡ) | `PUT /apps/{code}/users/{id}/role` |
| Đặt làm / Bỏ Super User | Mọi quyền trong app, chỉ bị `deny` chặn. Có hộp cảnh báo, ghi nhật ký | `PATCH …/users/{id}` `{is_superuser}` |
| Khoá / Mở khoá | Khoá: không đăng nhập, quyền vô hiệu ngay, phiên bị đăng xuất | `PATCH …/users/{id}` `{status}` |

## Tab Tài nguyên

Mỗi dòng là một **loại** tài nguyên: tên loại, dòng phụ `mã · nguồn · số thuộc tính · số quyền`, nhãn `chứa con` / `Ngừng dùng`, ⋮. Bấm dòng mở chi tiết.

Panel chi tiết (chỉ đọc): mã, nguồn, đặc điểm, **Nằm trong** (loại cha; trống = đặt ở đâu cũng được), **Thuộc tính**, **Quyền** (tên + mã).

| Hành động ⋮ | Điều kiện |
|---|---|
| Ngừng dùng / Dùng lại | Mọi nguồn. Ngừng dùng: không tạo mới được, dữ liệu cũ giữ |
| Xoá | Chỉ nguồn Tự tạo và chưa có tài nguyên thuộc loại (`TYPE_IN_USE`) |

Quy tắc theo nguồn: Hệ thống không xoá; Manifest không sửa/xoá tay (409 `TYPE_MANAGED`); Tự tạo sửa và xoá được.

**Thêm loại**: Mã (không đổi sau tạo), Tên, Nằm trong (mã loại cha, cách nhau dấu phẩy; trống = không giới hạn), Thuộc tính (`mã:Nhãn,…`, đều là text), Là container. Server tự sinh 4 quyền `view/create/update/delete` và gán vai trò như [Mục tạo sẵn](04-mo-hinh-phan-quyen.md#mục-tạo-sẵn-cho-mỗi-app).

## Tab Vai trò

Mỗi dòng: tên vai trò, dòng phụ `mã · nguồn`, số quyền. **Thêm vai trò**: mã, tên, mô tả; vai trò mới trống quyền. ⋮ → Xoá (chỉ Tự tạo; các lần gán vai trò đó bị xoá theo). `admin` luôn đủ quyền, không sửa được quyền (409 `ROLE_ADMIN_FIXED`).

## Tab Quyền

Ô tìm (tên, mã, mô tả) + **Thêm quyền** + chip lọc theo loại + danh sách quyền nhóm theo loại. Mỗi quyền là một thẻ: tên hiển thị (bấm mở chi tiết) và mã, kèm công tắc cho từng vai trò. Mobile xếp công tắc dọc trong thẻ (cả dòng bấm được); từ 1024px thành ma trận với tiêu đề cột là tên vai trò.

- Bật/tắt công tắc **lưu ngay** (`PUT /apps/{code}/roles/{role}/permissions`), lỗi hiện dưới công tắc.
- Công tắc `admin` khoá (luôn đủ quyền, ghi "Mặc định, không đổi được"). Vai trò **Manifest** khoá (409 `ROLE_MANAGED`, ghi "Do manifest quản lý"). Khoá luôn kèm biểu tượng khoá và lý do; một dòng chú thích chung nằm trên danh sách.
- Panel chi tiết quyền: tên hiển thị, mã, loại tài nguyên, nguồn, mô tả (nullable, trống ghi "Chưa có mô tả"), các vai trò đang có quyền; quyền Tự tạo có nút Xoá.
- **Thêm quyền**: Loại (mã có sẵn), Hành động (`^[a-z][a-z0-9_]*$`), Tên hiển thị, Mô tả (tuỳ chọn). Mã = `<loại>:<hành động>`; tự vào `admin`.

> Quyền tự tạo chỉ có tác dụng khi code ứng dụng kiểm đúng mã đó.

## Tab Chính sách

Mỗi dòng: tên, dòng phụ `vai trò áp · điều kiện (viết thành câu)`, nhãn kiểu (**Chặn** / **Chỉ cho phép khi**) và **Đã tắt** khi có, ⋮ (Tắt/Bật, Xoá).

**Thêm**: Tên, Kiểu, Vai trò (hoặc "Mọi người"), Giờ từ/đến, Dải IP (CIDR, dấu phẩy). Form chưa có thứ trong tuần, phạm vi nút, chọn quyền (API có; xem [Lộ trình](09-lo-trinh.md#lộ-trình) #6). Ngữ nghĩa ở [Chính sách](04-mo-hinh-phan-quyen.md#chính-sách).

## Tab Nhật ký

100 bản ghi gần nhất, mới trước. Mỗi dòng: hành động (`app.update`, `api_key.create`, `manifest.apply`, …), dòng phụ `người thực hiện · chi tiết` (email hoặc "hệ thống" khi qua service/manifest; chi tiết là dữ liệu sau thay đổi), thời gian. Chưa lọc/phân trang.

## Tab Tích hợp

| Mục | Nội dung |
|---|---|
| **Cài đặt** | Mã app (chỉ đọc; đặt vào `MAOX_APP_CODE`); công tắc **Cho phép đăng nhập** (tắt = tạm dừng: người dùng không đăng nhập được, API key bị từ chối, dữ liệu giữ); **Xoá ứng dụng** (chỉ chủ app; gõ lại mã app để xác nhận; xoá cứng toàn bộ dữ liệu, mã app dùng lại được) |
| **API key** | **Tạo key** (tên) → `mx_live_…` hiện **một lần**; danh sách key (tên, 12 ký tự đầu, dùng lần cuối, nhãn **Đã thu hồi**); **Thu hồi** (hiệu lực ngay, dòng giữ lại). Core chỉ lưu băm. Xoay key: tạo mới → cập nhật backend → thu hồi cũ |
| **Người quản lý** | Chỉ chủ app thấy. Thêm tài khoản Web Core khác bằng email (vai trò `app_manager`), gỡ được; chủ app không gỡ được. Người quản lý cấu hình được app nhưng không xoá app, không thêm người quản lý khác |

## Tab Manifest

Chỉ đọc. Bốn ô: version đang áp dụng, số mục Tạo mới / Cập nhật / Trùng bỏ qua; dòng thời điểm áp dụng. Bên dưới là ba nhóm (Loại tài nguyên, Quyền, Vai trò) liệt kê đúng nội dung manifest đã gửi, mỗi mục có nhãn **Tạo mới**, **Cập nhật** hoặc **Trùng, bỏ qua** (trùng mã với mục Hệ thống/Tự tạo). Mục bị bỏ khỏi manifest ở lần áp dụng đó hiện ở nhóm "Không còn trong manifest" (Ngừng dùng / Đã xoá / Giữ lại). Chưa nhận manifest thì hiện thông báo trống.

## Quyền quản trị trên Core

| Thao tác | Quyền cần (trên tài nguyên `app`) |
|---|---|
| Xem mọi tab | `app:view` |
| Ghi (loại, quyền, vai trò, chính sách, người dùng, key, cài đặt) | `app:configure` |
| Thêm, gỡ người quản lý | `app:share` |
| Xoá app | `app:delete` |
| Tạo app | `app:create` (trên tổ chức) |

Vai trò Core: `tenant_owner` (mọi quyền `tenant:*`, `app:*`), `app_manager` (`app:view`, `app:configure`). Chủ app thêm người quản lý ở tab Hệ thống, mục **Người quản lý**.
