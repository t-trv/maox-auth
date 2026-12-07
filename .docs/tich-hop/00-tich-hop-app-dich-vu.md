# Tích hợp APP DỊCH VỤ

Trang này là **hướng dẫn duy nhất** để một ***APP DỊCH VỤ*** (ứng dụng có nghiệp vụ riêng, dùng **CORE** để phân quyền và quản lý người dùng) làm việc với **CORE**. Đọc Chương 0 để nắm khái niệm, rồi từ Chương 1 đến hết, làm đúng thứ tự là xong.


## Chương 0. Khái niệm và quy định chung

Đọc bảng này trước. Các chương sau dùng đúng những từ ở đây.

### Khái niệm

| Từ | Nghĩa dễ hiểu |
|---|---|
| **CORE** | Hệ thống trung tâm giữ tài khoản và phân quyền cho mọi **APP DỊCH VỤ**. **CORE** **không có nghiệp vụ riêng** của **APP DỊCH VỤ** nào |
| **APP DỊCH VỤ** | Ứng dụng có nghiệp vụ riêng (ví dụ CLB), dùng **CORE** để phân quyền và quản lý người dùng. Có phần **FE APP DỊCH VỤ** (web) và phần xử lý phía sau (**BE APP DỊCH VỤ**) |
| **FE APP DỊCH VỤ** | Phần người dùng nhìn thấy trên trình duyệt (web, ví dụ web CLB). Chỉ nói chuyện với **BE APP DỊCH VỤ** của chính **APP DỊCH VỤ** đó |
| **BE APP DỊCH VỤ** | Phần xử lý phía sau của **APP DỊCH VỤ** (máy chủ của **APP DỊCH VỤ**, ví dụ API của CLB). Không phải **CORE**, không phải **FE APP DỊCH VỤ**. Chỉ phần này được nói chuyện với **CORE** |
| **NGƯỜI DÙNG** | Người dùng **APP DỊCH VỤ**. Tài khoản do **CORE** giữ, thuộc **đúng một APP DỊCH VỤ** (cùng email ở hai **APP DỊCH VỤ** là hai tài khoản riêng) |
| **MÃ APP** (`app_code`) | Tên định danh của **APP DỊCH VỤ** trên **CORE**, ví dụ `maox_clb`. Không bí mật, không đổi được sau khi tạo |
| **KEY** (API key) | Chuỗi bí mật dạng `mx_live_…` **CORE** cấp cho **APP DỊCH VỤ**, như **chứng minh thư**. **BE APP DỊCH VỤ** gửi kèm khi gọi **CORE** để **CORE** biết "đây đúng là **APP DỊCH VỤ** này". **Chỉ để ở BE APP DỊCH VỤ, không đưa ra trình duyệt** |
| **CẤP BẬC** (`level`) | Số nguyên gắn với mỗi **VAI TRÒ**, càng lớn càng cao. Người dùng chỉ được gán, đổi, gỡ **VAI TRÒ** có cấp **thấp hơn hẳn** cấp cao nhất của chính mình |
| **MANIFEST** | Bản khai báo **APP DỊCH VỤ** có những loại dữ liệu, quyền, **VAI TRÒ** nào |
| **QUYỀN** | Một việc được phép làm, ví dụ "xem hoá đơn" |
| **VAI TRÒ** | Một nhóm quyền, ví dụ "Thu ngân". Gán **VAI TRÒ** cho người dùng |
| **TÀI NGUYÊN** | Thứ cần được bảo vệ trong **APP DỊCH VỤ**, ví dụ một câu lạc bộ, một chi nhánh |
| **TOKEN** | "Vé vào cửa" tạm thời **CORE** cấp sau khi đăng nhập, sống ngắn (15 phút) |
| **COOKIE HTTPONLY** | Nơi **BE APP DỊCH VỤ** cất **TOKEN** trong trình duyệt; mã chạy trên trang web không đọc được |
| **ĐỒNG BỘ MỘT CHIỀU** | Dữ liệu chỉ đi từ **APP DỊCH VỤ** lên **CORE**. **CORE** không tự đổi dữ liệu của **APP DỊCH VỤ** nên không gọi ngược về (không có webhook) |
| **OTP** | Mã 6 số gửi qua email để xác minh email hoặc đặt lại mật khẩu |

### Quy định chung

| Quy định | Nội dung |
|---|---|
| Ai gọi **CORE** | Chỉ **BE APP DỊCH VỤ**. Trình duyệt không gọi thẳng **CORE** |
| Giữ **KEY** | **KEY** chỉ nằm ở **BE APP DỊCH VỤ** (biến môi trường), không đưa vào mã **FE APP DỊCH VỤ**, không ghi log |
| Phạm vi | **KEY** của **APP DỊCH VỤ** nào chỉ làm việc được với dữ liệu của **APP DỊCH VỤ** đó |
| **QUYỀN** | **CORE** quyết định ai được làm gì. **BE APP DỊCH VỤ** hỏi **CORE**, không tự đoán từ **TOKEN** |
| **TOKEN** | Chỉ chứa người dùng, **APP DỊCH VỤ**, phiên, hạn. Không chứa quyền |
| Dữ liệu | **APP DỊCH VỤ** tự giữ dữ liệu nghiệp vụ của mình, rồi đồng bộ một chiều lên **CORE** (tạo, sửa, xoá người dùng và **TÀI NGUYÊN**). **CORE** không gọi ngược về **APP DỊCH VỤ** |
| Lỗi | **CORE** trả mã lỗi thống nhất (xem Chương 14) |

## Chương 1. Cách các phần nói chuyện với nhau

**CORE** lo hai việc thay cho **APP DỊCH VỤ**: **ai là người dùng** (đăng ký, đăng nhập) và **người đó được làm gì** (phân quyền). **APP DỊCH VỤ** chỉ lo nghiệp vụ của mình.

**Đồng bộ một chiều:** **APP DỊCH VỤ** gọi lên **CORE** khi tạo, sửa, xoá người dùng hay **TÀI NGUYÊN**. Trên Web **CORE** chỉ **xem** **TÀI NGUYÊN** và **phân quyền** (gán **VAI TRÒ**, khoá người dùng); **CORE** không tạo, sửa, xoá dữ liệu của **APP DỊCH VỤ** nên **không gọi ngược** về **BE APP DỊCH VỤ**.

**Quy tắc vàng:** trình duyệt chỉ nói chuyện với **BE APP DỊCH VỤ**. **BE APP DỊCH VỤ** nói chuyện với **CORE**. **CORE** không nhận lời gọi trực tiếp từ trình duyệt.

```
Trình duyệt ──▶ BE APP DỊCH VỤ ──▶ CORE
   (cookie)        (giữ key)     (không gọi ngược)
```

## Chương 2. Tạo APP DỊCH VỤ trên Web CORE

Đăng nhập Web **CORE**, tạo **APP DỊCH VỤ**, rồi vào nó → tab **Tích hợp**.

| Việc | Làm ở đâu | Ghi chú |
|---|---|---|
| Đặt **MÃ APP** | Lúc tạo **APP DỊCH VỤ** | Chữ thường, số, dấu gạch dưới, bắt đầu bằng chữ. Không đổi được sau này |
| Lấy **MÃ APP** | Tab Tích hợp → Cài đặt | Chỉ đọc |
| Tạo **KEY** | Tab Tích hợp → **KEY** → Tạo **KEY** | **KEY** chỉ hiện **một lần**, chép lại ngay. **CORE** chỉ lưu bản băm, mất là phải tạo lại |
| Thu hồi **KEY** | Cùng chỗ | Có hiệu lực ngay. Muốn đổi **KEY**: tạo **KEY** mới → cập nhật **BE APP DỊCH VỤ** → thu hồi **KEY** cũ |
| Tạm dừng **APP DỊCH VỤ** | Cài đặt → tắt "Cho phép đăng nhập" | Người dùng không đăng nhập được, **KEY** bị từ chối, dữ liệu giữ nguyên (lỗi `APP_PAUSED`) |
| Thêm người cùng quản lý | Tab Tích hợp → **Người quản lý** | Chỉ chủ **APP DỊCH VỤ**. Người được thêm phải có tài khoản Web **CORE**; cấu hình được nhưng không xoá **APP DỊCH VỤ** |
| Xoá **APP DỊCH VỤ** | Cài đặt → Xoá, gõ lại **MÃ APP** | Chỉ chủ **APP DỊCH VỤ**. Xoá cứng toàn bộ người dùng, quyền, **KEY**; không khôi phục được |

Mỗi người dùng thuộc **đúng một APP DỊCH VỤ**. Cùng một email ở hai **APP DỊCH VỤ** là hai tài khoản riêng.

## Chương 3. Cài đặt cho BE APP DỊCH VỤ

**BE APP DỊCH VỤ** cần ba giá trị, đặt trong biến môi trường (file `.env`), không ghi vào mã nguồn.

| Biến | Giá trị | Bí mật? |
|---|---|---|
| `MAOX_URL` | Địa chỉ API **CORE**, ví dụ `http://localhost:8011` | Không |
| `MAOX_APP_CODE` | **MÃ APP** ở Chương 2 | Không |
| `MAOX_API_KEY` | **KEY** ở Chương 2 (`mx_live_…`) | **Có** |

Mọi API **CORE** nằm dưới `{MAOX_URL}/api/v1`. Dữ liệu gửi và nhận là JSON.

Có hai cách gọi **CORE**, chọn theo việc:

| Cách | Gửi kèm | Dùng cho |
|---|---|---|
| Có **KEY** | Header `Authorization: Bearer mx_live_…` | Quản trị, kiểm quyền, **MANIFEST** (Chương 4, 9–12); và để **CORE** tin IP thật (Chương 8) |
| Không cần **KEY** | Chỉ **MÃ APP** (trong nội dung gửi) | Đăng ký, đăng nhập, quên mật khẩu (Chương 6–7) |

Đăng nhập vẫn chạy khi không có **KEY**, nhưng nên luôn gửi **KEY** để **CORE** giới hạn thử sai đúng người (Chương 8).

## Chương 4. Khai báo MANIFEST

Mỗi lần **BE APP DỊCH VỤ** khởi động, gửi **MANIFEST** để **CORE** biết **APP DỊCH VỤ** có loại dữ liệu, quyền và **VAI TRÒ** gì. Thử lại nếu **CORE** chưa sẵn sàng.

```
PUT /service/manifest        (có key)
{
  "version": 1,
  "resource_types": [{"code": "product", "name": "Sản phẩm", "parents": ["space"]}],
  "permissions": [{"type": "product", "action": "view", "name": "Xem sản phẩm"}],
  "roles": [{"code": "cashier", "name": "Thu ngân", "level": 2, "permissions": ["space:view", "product:view"]}]
}
```

| Trường | Ý nghĩa |
|---|---|
| `version` | Số nguyên 1–99999. **Phải tăng** mỗi khi đổi **MANIFEST**; bằng hoặc nhỏ hơn bản đang dùng thì **CORE** bỏ qua cả **MANIFEST** |
| `resource_types` | Loại dữ liệu cần phân quyền (ví dụ ban, hoạt động). `parents` là loại cha hợp lệ |
| `permissions` | Quyền, mã sinh ra dạng `loại:hành động` (ví dụ `product:view`) |
| `roles` | **VAI TRÒ** = danh sách mã quyền, kèm `level` (**CẤP BẬC**, số nguyên 0–1000, **bắt buộc**, càng lớn càng cao). **Quy ước: bắt đầu từ 1, mỗi bậc hơn kém nhau 1** (1, 2, 3, 4…), vì **CORE** đã dành sẵn `viewer` = 0, `operator` = 50, `admin` = 100. Thiếu `level` thì lỗi 422. Đã nộp qua **MANIFEST** thì Web **CORE** không sửa tay được, muốn đổi thì sửa `level` trong **MANIFEST** rồi tăng `version` |

**CORE** xử lý:

| Tình huống | **CORE** làm gì |
|---|---|
| Mục mới | Tạo, đánh dấu nguồn "**MANIFEST**" (không sửa hoặc xoá tay được) |
| Trùng mã với mục tạo tay | Bỏ qua, không lỗi, không ghi đè |
| Bỏ một loại khỏi **MANIFEST** | Ngừng dùng loại đó |
| Bỏ quyền khỏi **MANIFEST** | Xoá quyền |
| Bỏ **VAI TRÒ** khỏi **MANIFEST** | Xoá, trừ khi đang có người được gán thì giữ lại |
| **VAI TRÒ** `admin` | Tự nhận mọi quyền mới |
| Tham chiếu sai | Lỗi `MANIFEST_PARENT_UNKNOWN`, `MANIFEST_PERMISSION_UNKNOWN` |

## Chương 5. Chọn cách cho người dùng đăng ký

Mỗi **APP DỊCH VỤ** tự chọn một chế độ (Web **CORE** → vào **APP DỊCH VỤ** → tab **Đăng ký**, hoặc `PATCH /apps/{MÃ APP}`).

| Chế độ | Ai đăng ký được | **VAI TRÒ** khi vào |
|---|---|---|
| **Công khai** (mặc định) | Bất kỳ ai | **VAI TRÒ** mặc định của **APP DỊCH VỤ** (chọn trong tab Đăng ký; có thể để trống = chưa có quyền gì) |
| **Theo lời mời** | Chỉ email đã được mời | **VAI TRÒ** ghi trong lời mời |
| **Đóng** | Không ai | — |

Lời mời tạo ở tab Đăng ký hoặc bằng `POST /service/invitations` `{email, role}`: hạn **7 ngày**, mời lại thì làm mới, thu hồi bằng `DELETE /service/invitations/{id}`. **CORE** **chưa gửi email mời**, người mời tự báo cho người được mời.

Trang đăng nhập của **FE APP DỊCH VỤ** muốn biết có hiện nút "Đăng ký" không thì hỏi `GET /apps/{MÃ APP}/public` (không cần **KEY**): trả `code`, `name`, `status`, `signup_mode`.

**VAI TRÒ** được gán **sau khi người dùng xác minh email**, không phải lúc bấm đăng ký.

| Lỗi khi đăng ký | Nghĩa |
|---|---|
| `SIGNUP_CLOSED` (403) | **APP DỊCH VỤ** đang đóng đăng ký |
| `SIGNUP_NOT_INVITED` (403) | **APP DỊCH VỤ** theo lời mời và email này chưa được mời |
| `EMAIL_TAKEN` (409) | Email đã có tài khoản trong **APP DỊCH VỤ** này |

## Chương 6. Đăng ký và đăng nhập

**BE APP DỊCH VỤ** nhận form từ **FE APP DỊCH VỤ** rồi gọi **CORE**.

| Việc | Gọi | Gửi | **CORE** trả / làm |
|---|---|---|---|
| Đăng ký | `POST /auth/signup` | `app_code`, `email`, `name` (họ tên), `password` (≥ 8 ký tự), `password_confirm` | `201`. **CORE** gửi mã 6 số qua email. Chưa đăng nhập được cho tới khi xác minh |
| Xác minh email | `POST /auth/verify-email` | `app_code`, `email`, `code` | `204`. Mã sống 10 phút, dùng một lần, sai 5 lần thì huỷ |
| Gửi lại mã | `POST /auth/resend-otp` | `app_code`, `email` | Luôn `204` (kể cả email lạ, để không lộ ai có tài khoản). Cách nhau 60 giây |
| Đăng nhập | `POST /auth/login` | `app_code`, `login` (email), `password` | `access_token`, `expires_in` (giây, mặc định 900), `refresh_token`, `must_change_password` |

Lưu ý:
- Form phải có ô **Họ và tên** và ô **Nhập lại mật khẩu**. Họ tên chỉ nhập ở **CORE**, **FE APP DỊCH VỤ** không tự làm ô riêng.
- Chưa xác minh email mà đăng nhập → lỗi `EMAIL_NOT_VERIFIED`: **FE APP DỊCH VỤ** chuyển sang bước nhập mã.
- **APP DỊCH VỤ** **không** tự gửi mail hay tự làm mã **OTP**. **CORE** làm hết.
- Đăng nhập sai nhiều lần thì **CORE** chặn (Chương 8).

## Chương 7. Giữ đăng nhập, đăng xuất, quên mật khẩu

Cất **TOKEN** ở đâu: **BE APP DỊCH VỤ** đặt hai **COOKIE HTTPONLY** (trình duyệt giữ nhưng mã JavaScript không đọc được, nên khó bị đánh cắp). **FE APP DỊCH VỤ** chỉ nhận `{"ok": true}`.

| **COOKIE** | Chứa | Sống | Đường dẫn |
|---|---|---|---|
| access | `access_token` | `expires_in` (15 phút) | `/` |
| refresh | `refresh_token` | 30 ngày | Chỉ đường dẫn refresh |

Cả hai: `HttpOnly`, `SameSite=Lax`, thêm `Secure` khi chạy HTTPS. Mỗi **COOKIE** chỉ ~100–800 byte, xa giới hạn 4KB: không nhét quyền hay dữ liệu của **APP DỊCH VỤ** vào **TOKEN**.

| Việc | Gọi | **CORE** làm gì |
|---|---|---|
| Lấy thông tin người dùng | `GET /me` (kèm `Authorization: Bearer <access_token>`) | Trả `id`, `email`, `name`, `status`… |
| Làm mới phiên | `POST /auth/refresh` `{refresh_token}` | Trả cặp **TOKEN** mới, **TOKEN** cũ còn dùng được 30 giây (để hai tab không lỗi). Dùng lại **TOKEN** cũ sau 30 giây = coi là bị lộ, thu hồi cả phiên |
| Đăng xuất | `POST /auth/logout` (Bearer access) `{refresh_token}` | Thu hồi phiên. **BE APP DỊCH VỤ** xoá hai **COOKIE** |
| Đổi mật khẩu | `POST /me/password` (Bearer access) `{old_password, new_password}` | Đăng xuất các phiên khác |
| Quên mật khẩu, bước 1 | `POST /auth/forgot-password` `{app_code, email}` | Luôn `204`. Gửi mã nếu email có tài khoản |
| Quên mật khẩu, bước 2 | `POST /auth/check-reset-code` `{app_code, email, code}` | `204` nếu mã đúng (chưa tiêu mã). Sai vẫn tính vào 5 lần |
| Quên mật khẩu, bước 3 | `POST /auth/reset-password` `{app_code, email, code, new_password}` | Đặt mật khẩu mới, thu hồi mọi phiên cũ |

**FE APP DỊCH VỤ** quên mật khẩu nên làm **ba màn**: email → nhập mã (đúng mới qua) → nhập mật khẩu mới hai lần.

Phía **FE APP DỊCH VỤ**: gặp `401` thì gọi refresh của **BE APP DỊCH VỤ** **một lần** rồi gọi lại; refresh cũng `401` thì về màn đăng nhập.

## Chương 8. Gửi IP thật của người dùng để CORE chặn kẻ dò mật khẩu

**CORE** chặn dò mật khẩu theo **email + IP**: sai 5 lần trong một giờ thì chặn (lỗi `TOO_MANY_ATTEMPTS`, 429). Đăng ký giới hạn 10 lần mỗi giờ mỗi IP, quên mật khẩu 3 mã mỗi giờ mỗi email và 10 lần mỗi giờ mỗi IP.

Vì **BE APP DỊCH VỤ** gọi **CORE** nên **CORE** chỉ thấy IP của **BE APP DỊCH VỤ**. Để **CORE** biết **IP người dùng thật**, **BE APP DỊCH VỤ** gửi thêm:

| Header | Giá trị |
|---|---|
| `Authorization` | `Bearer mx_live_…` (**KEY** của **APP DỊCH VỤ**) |
| `X-Forwarded-For` | Đúng **một** IP của người dùng |

Dùng cho `login`, `signup`, `forgot-password`. **CORE** **chỉ tin** header này khi **KEY** hợp lệ và đúng **APP DỊCH VỤ**; ngược lại **CORE** bỏ qua và dùng IP của **BE APP DỊCH VỤ**.

Lấy IP người dùng ở **BE APP DỊCH VỤ** (không lấy phần tử đầu của `X-Forwarded-For`, vì người dùng tự gửi được):

| Bước | Quy tắc |
|---|---|
| 1 | Mỗi proxy của bạn (nginx, Cloudflare…) nối thêm IP bên gọi vào **cuối** danh sách |
| 2 | Đếm từ cuối lên đúng bằng số proxy đứng trước **BE APP DỊCH VỤ**: chỉ có nginx thì lấy phần tử **cuối**; thêm Cloudflare thì lấy phần tử **thứ hai từ cuối** |
| 3 | Kiểm IP hợp lệ; thiếu hoặc sai thì **không gửi** header |

Nếu không gửi **KEY**: **CORE** coi mọi người cùng một IP (của **BE APP DỊCH VỤ**), nên một người sai nhiều lần có thể chặn nhầm người khác. Sau khi triển khai, thử đăng nhập sai một lần và kiểm IP **CORE** ghi có đúng IP của bạn không.

## Chương 9. Mỗi request: biết ai đang gọi

Với mọi yêu cầu cần đăng nhập, **BE APP DỊCH VỤ** làm theo thứ tự:

| Bước | Việc | Nếu sai |
|---|---|---|
| 1 | Lấy `access_token` từ **COOKIE** | Không có → trả 401 |
| 2 | Kiểm chữ ký bằng khoá công khai của **CORE** (`GET /.well-known/jwks.json`). Lưu tạm theo `kid`, tải lại khi gặp `kid` lạ | Sai → 401 |
| 3 | Kiểm chưa hết hạn (`exp`) | Hết hạn → 401 (**FE APP DỊCH VỤ** sẽ refresh) |
| 4 | Kiểm `app` trong **TOKEN** **bằng đúng MÃ APP của mình** | Khác → 403 |
| 5 | Lấy `sub` làm mã người dùng (`user_id`) | |

**TOKEN** chỉ chứa **ai là ai** (người dùng, **APP DỊCH VỤ**, phiên, hạn), không chứa quyền. Muốn biết quyền thì hỏi **CORE** (Chương 10).

**TOKEN** đã cấp vẫn dùng được tới khi hết hạn dù người dùng bị khoá hay phiên bị thu hồi. Với thao tác nhạy cảm, hỏi thêm `POST /service/sessions/check` `{user_id, session_id}` (`session_id` là `sid` trong **TOKEN**) → `{active}`.

## Chương 10. Kiểm quyền (có KEY)

Quyền có dạng `loại:hành động`, ví dụ `activity:update`. **BE APP DỊCH VỤ** phải tự hỏi **CORE** trước mọi thao tác ghi.

| Muốn biết | Gọi | Gửi | Nhận |
|---|---|---|---|
| Người này làm được việc này không | `POST /service/check` | `user_id`, `action`, `entity_id?`, `context?` | `{allowed}` |
| Nhiều việc một lúc (tối đa 500) | `POST /service/check/batch` | `user_id`, `checks: [{action, entity_id?}]` | `{results: [true/false…]}` đúng thứ tự |
| Người này truy cập được những mục nào | `POST /service/accessible` | `user_id`, `action`, `type?` | `{entity_ids}` |
| Cây mục người này xem được | `POST /service/entities/visible` | `user_id` | Cây kèm quyền, cho màn quản lý |
| Danh sách loại, **VAI TRÒ** | `GET /service/types`, `GET /service/roles` | — | — |
| **KEY** đang dùng là của **APP DỊCH VỤ** nào | `GET /service/whoami` | — | `{app_code, key_id}` |

`context` là `{ip?, time?}` để **CORE** áp **chính sách** (ví dụ chỉ cho làm trong giờ hành chính).

Quy ước trả lời người dùng:

| Tình huống | Trả |
|---|---|
| Không có quyền **xem** mục đó | `404` (không để lộ mục có tồn tại) |
| Xem được nhưng thiếu quyền **thao tác** | `403` |

**Cách quyền hoạt động:** quyền = **VAI TRÒ** + vị trí trên cây. Gán **VAI TRÒ** ở một nút thì có hiệu lực ở nút đó và mọi nút con, không đi lên cha hay sang nút cùng cấp. Chi tiết: [Mô hình phân quyền](../tong-quan/04-mo-hinh-phan-quyen.md).

## Chương 11. TÀI NGUYÊN và thành viên (có KEY)

***TÀI NGUYÊN*** (entity) là một nút trên cây phân quyền, ví dụ một ban hoặc một hoạt động.

| Việc | Gọi | Gửi / ghi chú |
|---|---|---|
| Tạo nút | `POST /service/entities` | `type`, `name`, `parent_id?`, `attrs?`, `owner_user_id?` (nút gốc có `owner_user_id` thì người đó thành chủ + `admin`) |
| Xem, đổi tên, xoá | `GET`, `PATCH`, `DELETE /service/entities/{id}` | Xoá là xoá cả cây con |
| Ai có quyền trên nút | `GET /service/entities/{id}/access` | |
| Xem, thêm thành viên | `GET`, `POST /service/entities/{id}/members` | Thêm: `email`, `role_code`, `by_user_id` (bắt buộc) |
| Đổi **VAI TRÒ**, gỡ thành viên | `PATCH`, `DELETE /service/entities/{id}/members/{member_id}` (gỡ: `?by_user_id=`) | Đổi: `role_code`, `by_user_id` (bắt buộc) |

`by_user_id` là người đang thao tác, **bắt buộc** ở cả thêm, đổi và gỡ (thiếu thì lỗi 422). **CORE** kiểm hai điều trước khi cho làm:

1. Người đó có quyền `user:invite` trên **TÀI NGUYÊN** này.
2. **CẤP BẬC** cao nhất của người đó trên **TÀI NGUYÊN** này (kể cả **VAI TRÒ** kế thừa từ nút cha) **cao hơn hẳn** cấp của mọi **VAI TRÒ** liên quan: **VAI TRÒ** mới, và **VAI TRÒ** hiện tại của người bị đổi hoặc gỡ.

Vi phạm thì lỗi `ROLE_ESCALATION`. Cấp **bằng** cũng bị chặn: ngang cấp thì không đổi, không gỡ, không gán cho nhau được. Ví dụ trong CLB: phó ban (3) gán được thành viên ban (1), không gán được phó ban (3) hay trưởng ban (4). Việc cần quyền cao hơn (ví dụ bổ nhiệm người ngang cấp cao nhất) thì làm trên Web **CORE**.

**Tạo dữ liệu nghiệp vụ gắn với cây:**
1. `POST /service/entities` lấy `entity_id`.
2. Ghi dữ liệu của **APP DỊCH VỤ** vào CSDL riêng, kèm `entity_id`.
3. Bước 2 lỗi thì gọi `DELETE /service/entities/{id}` để dọn.

## Chương 12. Quản lý tài khoản người dùng (có KEY)

| Việc | Gọi | Ghi chú |
|---|---|---|
| Tạo tài khoản | `POST /service/users` | `email`, `name`, `password` (≥ 8). Trùng email: `EMAIL_TAKEN`. Tài khoản này coi như đã xác minh |
| Xem | `GET /service/users/{id}` | `status` là `active` hoặc `locked`. Đã xoá thì `404` |
| Sửa | `PATCH /service/users/{id}` | `name`, `status` (`active` hoặc `locked`), `password`, `must_change_password`. Không đặt được `is_superuser` (403 `SUPERUSER_WEB_ONLY`). Khoá hoặc đặt lại mật khẩu thì đăng xuất mọi phiên |
| Xoá | `DELETE /service/users/{id}` | **Xoá cứng**: mất tài khoản, phiên và **VAI TRÒ**; email đăng ký lại được. Không khôi phục được |

**Họ tên chỉ kê khai ở CORE.** Đổi tên bằng `PATCH /service/users/{id}` `{name}`; **APP DỊCH VỤ** có lưu bản sao thì cập nhật bản sao ngay lúc gọi.

**Xoá người dùng: CORE không có xoá mềm.**

| Tình huống | **APP DỊCH VỤ** làm | **CORE** |
|---|---|---|
| Người dùng xoá tài khoản (xoá mềm) | Đặt `deleted_at` trong CSDL của mình, **không** gọi **CORE** | Không đổi gì, vẫn cho đăng nhập |
| Người đã xoá mềm đăng nhập lại | **CORE** đăng nhập thành công; **BE APP DỊCH VỤ** kiểm `deleted_at` của mình rồi tuỳ nghiệp vụ (chặn, hoặc cho khôi phục) | Xong việc ở bước đăng nhập |
| Khôi phục | Xoá `deleted_at` trong CSDL của mình | Không đổi gì |
| Xoá vĩnh viễn | Xoá dữ liệu của mình, rồi gọi `DELETE /service/users/{id}` | Xoá cứng |
| Muốn chặn hẳn đăng nhập mà chưa xoá | Gọi `PATCH /service/users/{id}` `{status: "locked"}` | Khoá, đăng xuất mọi phiên |

**Thay đổi từ Web CORE:** người quản trị chỉ khoá, mở khoá, gán **VAI TRÒ** trên Web **CORE**. **CORE** không báo về; **BE APP DỊCH VỤ** biết khi người đó đăng nhập hoặc refresh (bị từ chối), khi kiểm quyền (Chương 10), hoặc hỏi `POST /service/sessions/check` cho thao tác nhạy cảm (Chương 9).

## Chương 13. Việc BE APP DỊCH VỤ phải tự làm để an toàn

| Việc | Cách làm |
|---|---|
| Chống giả mạo yêu cầu (CSRF) | **COOKIE** `SameSite=Lax`; chỉ ghi bằng POST, PUT, PATCH, DELETE (không ghi bằng GET); với yêu cầu ghi có header `Origin` khác tên miền của **APP DỊCH VỤ** thì từ chối 403 |
| React và **BE APP DỊCH VỤ** cùng site | Ví dụ `clb.vn` và `api.clb.vn`, hoặc cùng tên miền qua proxy. Khác site thì **COOKIE** `Lax` không được gửi |
| Cất **KEY** | Chỉ ở **BE APP DỊCH VỤ**. Lộ **KEY** thì thu hồi và tạo **KEY** mới ngay |
| Kiểm quyền ở **BE APP DỊCH VỤ** | Ẩn hiện nút ở **FE APP DỊCH VỤ** chỉ để cho đẹp, **BE APP DỊCH VỤ** phải cấm thật |
| **KEY** của **APP DỊCH VỤ** sai | **BE APP DỊCH VỤ** trả `503` cho trình duyệt (không trả 401), để **FE APP DỊCH VỤ** không tự đăng xuất người dùng; báo cho người vận hành |
| **CORE** không phản hồi | Trả `503`, giữ nguyên **COOKIE** |

## Chương 14. Mã lỗi thống nhất

Mọi lỗi của **CORE** có dạng `{"detail": {"code": "MÃ_LỖI", "message": "…"}}`. Dùng `code` để xử lý, `message` để hiện cho người dùng. **BE APP DỊCH VỤ** nên chuyển nguyên `code` và `message` cho **FE APP DỊCH VỤ**.

| HTTP | Mã | Nghĩa | Nên làm |
|---|---|---|---|
| 400 | `OTP_INVALID` | Mã sai, hết hạn hoặc email lạ | Báo "Mã không đúng hoặc đã hết hạn" |
| 400 | `PASSWORD_WRONG`, `PASSWORD_MISMATCH` | Mật khẩu hiện tại sai, hai mật khẩu không khớp | Báo tại ô nhập |
| 401 | `LOGIN_FAILED` | Sai tài khoản hoặc mật khẩu | Báo chung, không nói sai cái nào |
| 401 | `TOKEN_MISSING`, `TOKEN_INVALID`, `SESSION_ENDED` | Chưa đăng nhập, **TOKEN** sai, phiên đã bị thu hồi | Refresh một lần, vẫn lỗi thì về đăng nhập |
| 401 | `API_KEY_MISSING`, `API_KEY_INVALID` | Thiếu hoặc sai **KEY** | Lỗi cấu hình, xem Chương 13 |
| 403 | `EMAIL_NOT_VERIFIED` | Chưa xác minh email | Chuyển sang nhập mã |
| 403 | `ACCOUNT_LOCKED` | Tài khoản bị khoá | Báo liên hệ quản trị |
| 403 | `APP_PAUSED` | **APP DỊCH VỤ** đang tạm dừng | Báo bảo trì |
| 403 | `SIGNUP_CLOSED`, `SIGNUP_NOT_INVITED` | Đăng ký bị đóng hoặc chưa được mời | Báo "Bạn không được phép đăng ký" / "Bạn chưa được phép đăng ký" |
| 403 | `FORBIDDEN`, `ROLE_ESCALATION` | Không đủ quyền; **VAI TRÒ** không thấp hơn hẳn cấp của mình | Báo không có quyền |
| 404 | `NOT_FOUND`, `USER_NOT_FOUND`, `ENTITY_NOT_FOUND`, `MEMBER_NOT_FOUND` | Không thấy | |
| 409 | `EMAIL_TAKEN` | Email đã có tài khoản | Báo trùng |
| 409 | `TYPE_MANAGED`, `ROLE_MANAGED`, `PERMISSION_MANAGED` | Mục do **MANIFEST** quản lý, không sửa tay | Sửa trong **MANIFEST** |
| 422 | `VALIDATION_ERROR` | Dữ liệu gửi lên sai hoặc thiếu (ví dụ thiếu `by_user_id`, thiếu `level` trong **MANIFEST**) | Sửa dữ liệu |
| 422 | `MANIFEST_PARENT_UNKNOWN`, `MANIFEST_PERMISSION_UNKNOWN` | **MANIFEST** tham chiếu mục không có | Sửa **MANIFEST** |
| 429 | `TOO_MANY_ATTEMPTS` | Sai quá nhiều lần | Báo thử lại sau 1 giờ |

Danh sách đầy đủ mọi mã: [API](../tong-quan/06-api.md#mã-lỗi).

## Chương 15. Bảng tổng hợp toàn bộ API

Mọi đường dẫn nằm dưới `{MAOX_URL}/api/v1`. Cột "Gửi kèm": **KEY** = header `Authorization: Bearer mx_live_…`; **TOKEN** = header `Authorization: Bearer <access_token>` của người dùng; "Không" = chỉ cần **MÃ APP** trong nội dung gửi. Cột "Chương" chỉ nơi giải thích chi tiết.

### Khai báo và thông tin chung

| Việc | Gọi | Gửi kèm | Chương |
|---|---|---|---|
| Nộp **MANIFEST** | `PUT /service/manifest` | **KEY** | 4 |
| Kiểm **KEY** là của **APP DỊCH VỤ** nào | `GET /service/whoami` | **KEY** | 10 |
| Lấy khoá công khai để kiểm **TOKEN** | `GET /.well-known/jwks.json` | Không | 9 |
| Tên, trạng thái, chế độ đăng ký của **APP DỊCH VỤ** | `GET /apps/{MÃ APP}/public` | Không | 5 |
| Xem loại **TÀI NGUYÊN** | `GET /service/types` | **KEY** | 10 |
| Xem danh sách **VAI TRÒ** | `GET /service/roles` | **KEY** | 10 |

### Đăng ký, đăng nhập, phiên

| Việc | Gọi | Gửi kèm | Chương |
|---|---|---|---|
| Đăng ký | `POST /auth/signup` | Không (nên kèm **KEY** + IP thật) | 6, 8 |
| Xác minh email | `POST /auth/verify-email` | Không | 6 |
| Gửi lại mã **OTP** | `POST /auth/resend-otp` | Không | 6 |
| Đăng nhập | `POST /auth/login` | Không (nên kèm **KEY** + IP thật) | 6, 8 |
| Làm mới phiên | `POST /auth/refresh` | Không | 7 |
| Đăng xuất | `POST /auth/logout` | **TOKEN** | 7 |
| Xem thông tin người đang đăng nhập | `GET /me` | **TOKEN** | 7 |
| Đổi mật khẩu | `POST /me/password` | **TOKEN** | 7 |
| Quên mật khẩu, bước 1 (gửi mã) | `POST /auth/forgot-password` | Không (nên kèm **KEY** + IP thật) | 7, 8 |
| Quên mật khẩu, bước 2 (kiểm mã) | `POST /auth/check-reset-code` | Không | 7 |
| Quên mật khẩu, bước 3 (mật khẩu mới) | `POST /auth/reset-password` | Không | 7 |
| Phiên còn sống không | `POST /service/sessions/check` | **KEY** | 9 |

### Kiểm quyền

| Việc | Gọi | Gửi kèm | Chương |
|---|---|---|---|
| Làm được việc này không | `POST /service/check` | **KEY** | 10 |
| Kiểm nhiều việc một lúc (tối đa 500) | `POST /service/check/batch` | **KEY** | 10 |
| Truy cập được những mục nào | `POST /service/accessible` | **KEY** | 10 |
| Cây mục xem được | `POST /service/entities/visible` | **KEY** | 10 |

### TÀI NGUYÊN và thành viên

| Việc | Gọi | Gửi kèm | Chương |
|---|---|---|---|
| Tạo nút | `POST /service/entities` | **KEY** | 11 |
| Xem nút | `GET /service/entities/{id}` | **KEY** | 11 |
| Đổi tên nút | `PATCH /service/entities/{id}` | **KEY** | 11 |
| Xoá nút (kèm cây con) | `DELETE /service/entities/{id}` | **KEY** | 11 |
| Ai có quyền trên nút | `GET /service/entities/{id}/access` | **KEY** | 11 |
| Xem thành viên | `GET /service/entities/{id}/members` | **KEY** | 11 |
| Thêm thành viên (cần `by_user_id`) | `POST /service/entities/{id}/members` | **KEY** | 11 |
| Đổi **VAI TRÒ** thành viên (cần `by_user_id`) | `PATCH /service/entities/{id}/members/{member_id}` | **KEY** | 11 |
| Gỡ thành viên (cần `by_user_id`) | `DELETE /service/entities/{id}/members/{member_id}?by_user_id=` | **KEY** | 11 |

### Tài khoản người dùng và lời mời

| Việc | Gọi | Gửi kèm | Chương |
|---|---|---|---|
| Tạo tài khoản | `POST /service/users` | **KEY** | 12 |
| Xem tài khoản | `GET /service/users/{id}` | **KEY** | 12 |
| Sửa (tên, khoá, mật khẩu…) | `PATCH /service/users/{id}` | **KEY** | 12 |
| Xoá cứng | `DELETE /service/users/{id}` | **KEY** | 12 |
| Xem lời mời | `GET /service/invitations` | **KEY** | 5 |
| Tạo lời mời | `POST /service/invitations` | **KEY** | 5 |
| Thu hồi lời mời | `DELETE /service/invitations/{id}` | **KEY** | 5 |

**CORE** không gọi ngược vào **BE APP DỊCH VỤ**: không có webhook.

## Chương 16. Kiểm tra trước khi chạy thật

| STT | Việc | Xong khi |
|---|---|---|
| 1 | Tạo **APP DỊCH VỤ** trên Web **CORE**, có **MÃ APP** và **KEY** | **BE APP DỊCH VỤ** gọi `GET /service/whoami` thấy đúng **MÃ APP** |
| 2 | Nộp **MANIFEST** | Phản hồi `applied: true`, Web **CORE** tab **MANIFEST** hiện đúng |
| 3 | Chọn chế độ đăng ký | Đăng ký thử đúng như chế độ đã chọn |
| 4 | Đăng ký, xác minh, đăng nhập | **COOKIE HTTPONLY** có mặt, JavaScript không đọc được **TOKEN** |
| 5 | Để **TOKEN** hết hạn | **FE APP DỊCH VỤ** tự refresh, không bị đăng xuất |
| 6 | Đăng nhập sai nhiều lần | Bị chặn ở lần thứ 6, IP **CORE** ghi đúng IP của bạn |
| 7 | Kiểm quyền | Người không có quyền nhận 403 hoặc 404 đúng quy ước |
| 8 | Xoá người dùng | Xoá mềm: người đó vẫn đăng nhập được ở **CORE**, **BE APP DỊCH VỤ** chặn theo `deleted_at`. Xoá vĩnh viễn: gọi `DELETE /service/users/{id}`, sau đó đăng nhập trả `LOGIN_FAILED` |
| 9 | **KEY** sai (thử cố ý) | **FE APP DỊCH VỤ** không tự đăng xuất, báo lỗi 503 |
| 10 | Quên mật khẩu | Mã sai thì ở lại màn nhập mã; mã đúng mới hiện ô mật khẩu mới |
