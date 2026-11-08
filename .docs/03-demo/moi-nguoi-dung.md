# Mời người và quyền truy cập

[← maox-demo](README.md) · File: `src/Home.tsx` · ✅ API: `/my/entities/{id}/members`, `/my/entities/{id}/access`

## Mục đích

Chia sẻ một mục cho người khác kèm **vai trò**. Mời vào một mục thì người được mời có quyền trên **mọi thứ bên trong** (kế thừa xuống cây, như chia sẻ thư mục). Về bản chất là tạo bộ `(người dùng, vai trò, tài nguyên)`.

## Modal "Mời vào …"

Mở từ nút **Mời** ở tiêu đề mục. Chỉ hiện với người có `user:invite` trên mục đó.

| Trường | Mô tả |
|---|---|
| Email | Một email |
| Vai trò (quyền) | Lấy từ `GET /my/roles` = [tab Phân quyền](../02-core-web/tab-phan-quyen.md) của app (kể cả vai trò tuỳ chỉnh). Mặc định chọn `viewer` |

**Server** (`POST /my/entities/{id}/members` `{email, role_code}`):

| Trường hợp | Kết quả |
|---|---|
| Email **đã có tài khoản** trong app | Gán vai trò **ngay** (`kind: member`) |
| Email **chưa có tài khoản** | Tạo lời mời hiệu lực 14 ngày (`kind: invitation`) |
| Cấp vai trò chứa quyền mà **bản thân thiếu** trên mục | 403 `ROLE_ESCALATION` (chặn nâng quyền) |
| Người mời thiếu `user:invite` trên mục | 403 |

## Nhận lời mời

Khi email có lời mời đang chờ **đăng ký** hoặc **đăng nhập** vào app, server tự gán các vai trò đã mời và đánh dấu lời mời đã nhận. Người đó thấy mục ở "Được chia sẻ với tôi".

⚠️ Chưa gửi email. Người mời tự báo người kia vào maox-demo đăng ký bằng đúng email đã mời.

## Khu "Quyền truy cập"

Dữ liệu `GET /my/entities/{id}/access`: gán trực tiếp, kế thừa từ các nút cha (dừng ở nút chặn kế thừa) và lời mời đang chờ.

| Dòng | Ghi chú | Thao tác |
|---|---|---|
| Chính mình | "Bạn" (+ "Chủ sở hữu" nếu là người tạo) | Không tự đổi, tự gỡ |
| Gán trực tiếp | "Gán trực tiếp" | Đổi vai trò (chọn trong danh sách), gỡ (✕, có xác nhận); cần `user:invite` |
| Lời mời chờ | "Đã mời · chờ đăng ký" | Đổi vai trò, huỷ lời mời |
| Kế thừa | "Kế thừa từ **<mục cha>**" (hoặc "toàn ứng dụng") | Chỉ xem; muốn sửa thì vào mục cha |

| Thao tác | Gọi |
|---|---|
| Đổi vai trò | `PATCH /my/entities/{id}/members/{member_id}` `{role_code}` (cũng áp luật chống nâng quyền) |
| Gỡ quyền, huỷ lời mời | `DELETE /my/entities/{id}/members/{member_id}` |

## Quy tắc kế thừa

```
Công trường A   ← mời b@x.vn (Vận hành)
└── Khu B        ← b@x.vn: Vận hành, kế thừa từ Công trường A
    └── Hoá đơn  ← b@x.vn: Vận hành, kế thừa
                   + mời c@x.vn (Người xem) trực tiếp
```

Quyền thực tế của một người trên một mục là **hợp** các vai trò trực tiếp và kế thừa. Chính sách `deny` ở Web Core vẫn thắng. Xem [Khái niệm](../01-khai-niem.md#3-cách-tính-quyền).

Vai trò **toàn app** do chủ app gán ở [tab Người dùng](../02-core-web/tab-nguoi-dung.md) cũng là một dạng kế thừa: hiện là "Kế thừa từ toàn ứng dụng".

## Chưa có

- 🟡 Mời nhiều email một lần (ngăn cách bằng dấu phẩy).
- 🟡 Báo trước "đã được mời trực tiếp ở đây, hãy đổi vai trò trong danh sách" khi mời trùng.
- ⚪ Gửi email mời kèm link nhận.
