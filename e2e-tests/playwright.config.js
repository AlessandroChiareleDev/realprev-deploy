// @ts-check
const { defineConfig, devices } = require('@playwright/test');

module.exports = defineConfig({
  testDir: './tests',
  fullyParallel: false,
  forbidOnly: !!process.env.CI,
  
  // =====================================
  // RETRY FORTE - 2 tentativas em caso de falha
  // =====================================
  retries: 2,
  
  workers: 1, // Um teste por vez
  reporter: [
    ['html', { open: 'never' }],
    ['list'] // Mostra progresso no terminal
  ],
  
  use: {
    baseURL: 'http://localhost:3000',
    trace: 'retain-on-failure', // Trace apenas em falhas
    screenshot: 'on', // Sempre tirar screenshots
    video: 'retain-on-failure', // Vídeo apenas em falhas
    actionTimeout: 20000, // 20s para cada ação
    navigationTimeout: 45000, // 45s para navegação
    
    // =====================================
    // MODO VISUAL - DEVAGAR
    // =====================================
    headless: false, // Abre o navegador real
    slowMo: 800, // 800ms entre cada ação (BEM LENTO)
    launchOptions: {
      slowMo: 800, // Duplica aqui também
    },
  },
  
  // Timeout global por teste - 3 MINUTOS
  timeout: 180000,
  
  // Esperar mais tempo entre expect
  expect: {
    timeout: 15000, // 15s para cada expect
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
          slowMo: 800,
        }
      },
    },
  ],
});
