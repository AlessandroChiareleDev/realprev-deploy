// @ts-check
const { defineConfig, devices } = require('@playwright/test');

module.exports = defineConfig({
  testDir: './tests',
  fullyParallel: false,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: 1,
  reporter: 'html',
  
  use: {
    baseURL: 'http://localhost:3000',
    trace: 'on-first-retry',
    screenshot: 'on', // Sempre tirar screenshots
    video: 'on', // Gravar vídeo sempre
    actionTimeout: 10000, // 10s para cada ação
    navigationTimeout: 30000, // 30s para navegação
  },
  
  // Timeout global por teste
  timeout: 60000, // 60 segundos por teste

  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],

  // WebServer desabilitado - usar Docker que já está rodando
  // webServer: [
  //   {
  //     command: 'cd ../python-backend && python -m uvicorn main:app --host 0.0.0.0 --port 8001',
  //     url: 'http://localhost:8001',
  //     reuseExistingServer: true,
  //     timeout: 120000,
  //   },
  //   {
  //     command: 'cd ../frontend && npm start',
  //     url: 'http://localhost:3000',
  //     reuseExistingServer: true,
  //     timeout: 120000,
  //   },
  // ],
});
