// @ts-check
const { defineConfig, devices } = require('@playwright/test');

module.exports = defineConfig({
  testDir: './tests',
  fullyParallel: false,
  forbidOnly: !!process.env.CI,
  retries: 0, // Não repetir - queremos ver os erros
  workers: 1,
  reporter: [
    ['html', { open: 'never' }],
    ['list'] // Mostra progresso no terminal
  ],
  
  use: {
    baseURL: 'http://localhost:3000',
    trace: 'on', // Sempre gravar trace
    screenshot: 'on', // Sempre tirar screenshots
    video: 'on', // Gravar vídeo sempre
    actionTimeout: 15000, // 15s para cada ação
    navigationTimeout: 30000, // 30s para navegação
    
    // MODO VISUAL - navegador aberto e devagar
    headless: false, // Abre o navegador real
    slowMo: 500, // 500ms entre cada ação (mais lento)
    launchOptions: {
      slowMo: 500,
    },
  },
  
  // Timeout global por teste
  timeout: 120000, // 2 minutos por teste (mais tempo)
  
  // Esperar mais tempo entre expect
  expect: {
    timeout: 10000, // 10s para cada expect
  },

  projects: [
    {
      name: 'chromium',
      use: { 
        channel: 'chrome',
        viewport: { width: 1920, height: 1080 },
        launchOptions: {
          args: ['--start-maximized', '--window-size=1920,1080'],
          headless: false,
        }
      },
    },
  ],
});
