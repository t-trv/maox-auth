-- Quyền có thêm mô tả (không bắt buộc), hiển thị ở chi tiết quyền trên Web Core.
ALTER TABLE permissions ADD COLUMN description text;
