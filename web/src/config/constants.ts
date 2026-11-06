/** Hằng số dùng chung (không rải chuỗi/số cứng trong component). */
export const API_PREFIX = '/api/v1'
export const CORE_APP_CODE = 'maox_core'
export const LOGIN_PATH = '/login'
export const APP_TZ = 'Asia/Ho_Chi_Minh'
export const SIGNUP_PATH = '/signup'
export const PUBLIC_PATHS = [LOGIN_PATH, SIGNUP_PATH]
/** Server action `mutate` chỉ được gọi các nhóm đường dẫn này */
export const MUTABLE_PREFIXES = ['/apps', '/me/password']
/** Access token hết hạn sớm hơn thực tế chừng này giây để middleware kịp refresh */
export const ACCESS_COOKIE_MARGIN_S = 60
export const REFRESH_COOKIE_DAYS = 30

/** PWA: màu nền/theme phải là giá trị cụ thể (manifest không đọc được biến CSS) — giữ khớp --ground / --ink trong tokens.css */
export const PWA = { name: 'Maox Core', shortName: 'Maox', startUrl: '/apps', background: '#f0f1f3', theme: '#f0f1f3', iconBg: '#17181a', iconFg: '#ffffff' } as const
export const PWA_ICON_SIZES = [180, 192, 512] as const
