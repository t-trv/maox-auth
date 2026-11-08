# Tài nguyên dạng thư mục

[← maox-demo](README.md) · File: `src/Home.tsx` · ✅ API: `/my/entities`, `/my/resource-types`

## Mục đích

Người dùng tự tạo **tài nguyên** (space, hoá đơn… tuỳ các loại chủ app đã khai báo) và đặt vào nhau như thư mục. Mỗi nút trong cây là một tài nguyên trong maox-auth. Space chứa được space con, cứ lồng nhau.

## Bố cục

```
┌ Header: Maox Demo · app code ─────────────────────── email · [Đăng xuất] ┐
├─ Của tôi          [Tạo] ─┬─ Của tôi / Công trường A ────────────────────┤
│ ▾ Công trường A          │ Công trường A     [Mời][Đổi tên][Xoá]        │
│   ▸ Khu B                │ Space · thuộc tính (nếu có)                  │
│     Hoá đơn 01           │ Bên trong (2)         [Thêm …]               │
│ Được chia sẻ với tôi     │ [Khu B] [Hoá đơn 01]                         │
│ ▸ Toà nhà X              │ Quyền truy cập (3)                           │
└──────────────────────────┴──────────────────────────────────────────────┘
```

## Cây bên trái

| Thành phần | Hành vi |
|---|---|
| **Tạo** | Tạo ở gốc. Ở gốc chỉ tạo được loại chứa con và không bị giới hạn cha (thường là space) |
| **Của tôi** | Các nút gốc do chính mình tạo |
| **Được chia sẻ với tôi** | Nút người khác chia sẻ mà mình **không thấy cha** của nó (ví dụ được mời vào "Khu B" nhưng không được mời vào "Công trường A") |
| Nút | Mũi tên mở/đóng; có con thì hiện số con |
| Trống | "Chưa có gì. Bấm “Tạo” để bắt đầu." |

## Chi tiết một mục

| Khu vực | Nội dung |
|---|---|
| Breadcrumb | Đường dẫn từ gốc, mỗi cấp bấm được |
| Tiêu đề | Tên, loại |
| Nút | **Mời** (cần `user:invite`), **Đổi tên** (cần `<loại>:update`), **Xoá** (cần `<loại>:delete`). Không có quyền thì **không hiện nút** |
| Thuộc tính | Chỉ hiện thuộc tính đã nhập |
| Bên trong *(loại chứa con)* | Lưới mục con, nút **Thêm** (chỉ hiện nếu có loại hợp lệ mà mình có `<loại>:create`) |
| Quyền truy cập | Xem [Mời người](moi-nguoi-dung.md) |

Xoá có hộp xác nhận "Xoá “…” và mọi thứ bên trong?". Xoá mục cha là xoá cả con cháu và các quyền đã gán trên chúng.

## Modal tạo

- Tạo từ gốc: Tên và thuộc tính của space.
- Tạo trong một mục: thêm ô **Loại**, chỉ liệt kê loại **đặt được trong mục này** và mình có `<loại>:create`. Đổi loại thì các trường thuộc tính đổi theo.
- Lỗi từ server (thiếu quyền, sai loại cha…) hiện ngay trong modal.

## Quyền: theo loại tài nguyên

Mỗi thao tác kiểm quyền **của đúng loại** của mục, dạng `<loại>:<hành động>`, và quyền **kế thừa xuống** từ cha:

| Thao tác | Quyền cần | Kiểm trên |
|---|---|---|
| Thấy mục | `<loại>:view` | chính mục đó |
| Đổi tên, sửa thuộc tính | `<loại>:update` | chính mục đó |
| Xoá | `<loại>:delete` | chính mục đó |
| Tạo mục mới bên trong | `<loại mới>:create` | **mục cha** |
| Mời, đổi vai trò, gỡ quyền | `user:invite` | chính mục đó |

- **Tạo ở gốc**: ai đăng nhập cũng được. Người tạo là chủ sở hữu và được gán vai trò `admin` trên nút đó.
- Quyền chỉ **đi xuống**, không đi lên cha hay sang mục cùng cấp.
- Không có quyền xem → server trả **404** (không lộ mục có tồn tại). Xem được nhưng thiếu quyền thao tác → **403**. Nút ẩn chỉ để gọn, server luôn kiểm lại.
- Loại tạo ở Web Core tự có quyền `view/create/update/delete` (xem [tab Tài nguyên](../02-core-web/tab-tai-nguyen.md#quyền-được-tạo-sẵn)). 🟡 Chưa có quyền dự phòng `space:<hành động>` cho loại không có quyền riêng.

## API

| Thao tác | Gọi |
|---|---|
| Nạp cây | `GET /my/entities`: mọi nút mình xem được, mỗi nút kèm `caps {update, delete, invite}` và `creatable` |
| Loại và vai trò | `GET /my/resource-types`, `GET /my/roles` |
| Tạo | `POST /my/entities` `{type, name, parent_id?, attrs?}` |
| Đổi tên | `PATCH /my/entities/{id}` `{name?, attrs?}` |
| Xoá | `DELETE /my/entities/{id}` |

Chi tiết ở [API /my](../04-tich-hop/api-my.md).
