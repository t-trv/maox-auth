/** Hằng số dùng chung (không rải chuỗi/số cứng trong component). */
export const API_PREFIX = '/api/v1'
export const CORE_APP_CODE = 'maox_core'
export const LOGIN_PATH = '/login'
export const APP_TZ = 'Asia/Ho_Chi_Minh'
export const SIGNUP_PATH = '/signup'
export const FORGOT_PATH = '/forgot-password'
export const PUBLIC_PATHS = [LOGIN_PATH, SIGNUP_PATH, FORGOT_PATH]
/** Route proxy `/api/*` chỉ chuyển tiếp các nhóm đường dẫn này sang Maox Auth (login/signup/logout có route riêng) */
export const PROXY_PREFIXES = ['apps', 'me', 'overview']
/** Access token hết hạn sớm hơn thực tế chừng này giây để proxy kịp refresh */
export const ACCESS_COOKIE_MARGIN_S = 60
export const REFRESH_COOKIE_DAYS = 30

/** PWA: màu nền/theme phải là giá trị cụ thể (manifest không đọc được biến CSS) — giữ khớp --ground / --ink trong tokens.css */
export const PWA = { name: 'Maox Core', shortName: 'Maox', startUrl: '/apps', background: '#f0f1f3', theme: '#f0f1f3', iconBg: '#17181a', iconFg: '#ffffff' } as const
export const PWA_ICON_SIZES = [180, 192, 512] as const

/** Nguồn của loại tài nguyên / vai trò: do hệ thống tạo sẵn, do manifest của app khách, hay tạo tay trên Core */
export const SOURCE_LABEL: Record<string, string> = { builtin: 'Hệ thống', manifest: 'Manifest', custom: 'Tự tạo' }

/** Tên hiển thị của các hành động quyền chuẩn; thứ tự khoá cũng là thứ tự sắp xếp */
export const ACTION_VI: Record<string, string> = { view: 'Xem', create: 'Tạo', update: 'Sửa', delete: 'Xoá' }

/** Độ dày nét icon lucide dùng chung */
export const ICON_STROKE = 1.75
