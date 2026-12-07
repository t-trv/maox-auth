import { defineConfig, devices } from '@playwright/test'
import { resolve } from 'node:path'

// Test e2e Web Core: tự chạy API (CSDL maox_e2e tạo mới) và web dev ở cổng riêng, không đụng stack 8010/8011.
// Cần Postgres test đang chạy: `docker compose --profile test up -d pg-test` (cổng 5436) hoặc đặt E2E_ADMIN_URL.
const API_PORT = 8061
const WEB_PORT = 5191
export const API_LOG = resolve(__dirname, 'e2e/.out/api.log')

export default defineConfig({
  testDir: 'e2e',
  outputDir: 'e2e/.out/results',
  fullyParallel: false,
  workers: 1,
  timeout: 60_000,
  use: { baseURL: `http://localhost:${WEB_PORT}`, trace: 'retain-on-failure' },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  webServer: [
    {
      command: 'sh e2e/api.sh',
      url: `http://127.0.0.1:${API_PORT}/.well-known/jwks.json`,
      env: { E2E_API_PORT: String(API_PORT), E2E_API_LOG: API_LOG },
      reuseExistingServer: false,
      timeout: 60_000,
    },
    {
      command: `npx next dev -p ${WEB_PORT}`,
      url: `http://localhost:${WEB_PORT}/login`,
      env: { WEB_API_URL: `http://127.0.0.1:${API_PORT}`, WEB_SESSION_NAME: 'maox_core' },
      reuseExistingServer: false,
      timeout: 120_000,
    },
  ],
})
