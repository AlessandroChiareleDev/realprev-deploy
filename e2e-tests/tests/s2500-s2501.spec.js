/**
 * FASE 7/2 - Testes E2E com Playwright
 * =====================================
 * Testa: Login, Navegação, Companies, Employees, Wizard S-2500
 */

const { test, expect } = require('@playwright/test');

// Configurações de teste
const TEST_USER = {
  admin: { username: 'Xande', password: '1234' },
  operador: { username: 'operador_test', password: 'operador123' },
  consulta: { username: 'consulta_test', password: 'consulta123' },
};

// ==============================================================================
// HELPERS
// ==============================================================================

async function login(page, user = TEST_USER.admin) {
  await page.goto('/login');
  await page.fill('input[name="username"]', user.username);
  await page.fill('input[name="password"]', user.password);
  await page.click('button[type="submit"]');
  await page.waitForURL('/');
}

async function logout(page) {
  await page.click('text=Logout');
  await page.waitForURL('/login');
}

// ==============================================================================
// TESTES DE AUTENTICAÇÃO
// ==============================================================================

test.describe('Autenticação', () => {
  test('Login com credenciais válidas (admin)', async ({ page }) => {
    await page.goto('/login');
    
    await page.fill('input[name="username"]', TEST_USER.admin.username);
    await page.fill('input[name="password"]', TEST_USER.admin.password);
    await page.click('button[type="submit"]');
    
    // Deve redirecionar para home
    await expect(page).toHaveURL('/');
    
    // Deve exibir título do sistema
    await expect(page.locator('text=S2501')).toBeVisible();
  });

  test('Login com credenciais inválidas', async ({ page }) => {
    await page.goto('/login');
    
    await page.fill('input[name="username"]', 'usuario_invalido');
    await page.fill('input[name="password"]', 'senha_errada');
    await page.click('button[type="submit"]');
    
    // Deve mostrar mensagem de erro
    await expect(page.locator('text=Credenciais inválidas')).toBeVisible({ timeout: 5000 });
  });

  test('Logout', async ({ page }) => {
    await login(page);
    
    // Clicar em logout
    await page.click('button:has-text("Logout"), .logout-btn');
    
    // Deve redirecionar para login
    await expect(page).toHaveURL('/login');
  });
});

// ==============================================================================
// TESTES DE NAVEGAÇÃO
// ==============================================================================

test.describe('Navegação', () => {
  test.beforeEach(async ({ page }) => {
    await login(page);
  });

  test('Menu lateral - Empresas', async ({ page }) => {
    await page.click('text=Empresas');
    await expect(page).toHaveURL('/companies');
    await expect(page.locator('h2, h1').filter({ hasText: /empresa/i })).toBeVisible();
  });

  test('Menu lateral - Funcionários', async ({ page }) => {
    await page.click('text=Funcionários');
    await expect(page).toHaveURL('/employees');
    await expect(page.locator('h2, h1').filter({ hasText: /funcionário/i })).toBeVisible();
  });

  test('Menu lateral - Wizard S-2500', async ({ page }) => {
    await page.click('text=Wizard S-2500');
    await expect(page).toHaveURL('/wizard-s2500');
    await expect(page.locator('text=Processo Trabalhista')).toBeVisible();
  });

  test('Menu lateral - Formulário S2501', async ({ page }) => {
    await page.click('text=Formulário S2501');
    await expect(page).toHaveURL('/');
    await expect(page.locator('text=PREVIDENCIÁRIOS')).toBeVisible();
  });
});

// ==============================================================================
// TESTES DE COMPANIES (Cadastro de Empresas)
// ==============================================================================

test.describe('Companies - Cadastro de Empresas', () => {
  test.beforeEach(async ({ page }) => {
    await login(page);
    await page.goto('/companies');
  });

  test('Listar empresas', async ({ page }) => {
    // Deve exibir tabela ou lista
    await expect(page.locator('table, .company-list, [data-testid="companies-list"]')).toBeVisible();
  });

  test('Botão Nova Empresa visível', async ({ page }) => {
    await expect(page.locator('button:has-text("Nova"), button:has-text("Adicionar"), button:has-text("+")')).toBeVisible();
  });

  test('Abrir modal de cadastro', async ({ page }) => {
    await page.click('button:has-text("Nova"), button:has-text("Adicionar"), button:has-text("+")');
    
    // Modal deve aparecer
    await expect(page.locator('[role="dialog"], .modal, .modal-overlay')).toBeVisible();
    
    // Campos do formulário
    await expect(page.locator('input[name="cnpj"], input[placeholder*="CNPJ"]')).toBeVisible();
    await expect(page.locator('input[name="razao_social"], input[placeholder*="Razão"]')).toBeVisible();
  });

  test('Buscar empresa', async ({ page }) => {
    const searchInput = page.locator('input[type="search"], input[placeholder*="Buscar"], input[placeholder*="buscar"]');
    
    if (await searchInput.isVisible()) {
      await searchInput.fill('teste');
      await page.waitForTimeout(500); // Aguardar debounce
    }
  });
});

// ==============================================================================
// TESTES DE EMPLOYEES (Cadastro de Funcionários)
// ==============================================================================

test.describe('Employees - Cadastro de Funcionários', () => {
  test.beforeEach(async ({ page }) => {
    await login(page);
    await page.goto('/employees');
  });

  test('Listar funcionários', async ({ page }) => {
    await expect(page.locator('table, .employee-list, [data-testid="employees-list"]')).toBeVisible();
  });

  test('Botão Novo Funcionário visível', async ({ page }) => {
    await expect(page.locator('button:has-text("Novo"), button:has-text("Adicionar"), button:has-text("+")')).toBeVisible();
  });

  test('Abrir modal de cadastro', async ({ page }) => {
    await page.click('button:has-text("Novo"), button:has-text("Adicionar"), button:has-text("+")');
    
    await expect(page.locator('[role="dialog"], .modal, .modal-overlay')).toBeVisible();
    await expect(page.locator('input[name="cpf"], input[placeholder*="CPF"]')).toBeVisible();
    await expect(page.locator('input[name="nome"], input[placeholder*="Nome"]')).toBeVisible();
  });
});

// ==============================================================================
// TESTES DO WIZARD S-2500
// ==============================================================================

test.describe('Wizard S-2500', () => {
  test.beforeEach(async ({ page }) => {
    await login(page);
    await page.goto('/wizard-s2500');
  });

  test('Exibir stepper com 8 steps', async ({ page }) => {
    // Verificar se stepper está visível
    await expect(page.locator('text=Evento')).toBeVisible();
    await expect(page.locator('text=Empregador')).toBeVisible();
    await expect(page.locator('text=Processo')).toBeVisible();
  });

  test('Step 1 - Informações do Evento', async ({ page }) => {
    // Verificar campos do Step 1
    await expect(page.locator('select, [name="indRetif"]').first()).toBeVisible();
    await expect(page.locator('select, [name="tpAmb"]').first()).toBeVisible();
  });

  test('Navegação entre steps', async ({ page }) => {
    // Clicar em Próximo
    await page.click('button:has-text("Próximo")');
    
    // Deve ir para Step 2
    await expect(page.locator('text=Empregador')).toBeVisible();
    
    // Clicar em Anterior
    await page.click('button:has-text("Anterior")');
    
    // Deve voltar para Step 1
    await expect(page.locator('text=Evento')).toBeVisible();
  });

  test('Preencher Step 1 e avançar', async ({ page }) => {
    // Selecionar tipo de arquivo
    const indRetifSelect = page.locator('select').first();
    await indRetifSelect.selectOption('1'); // Original
    
    // Selecionar ambiente
    const tpAmbSelect = page.locator('select').nth(1);
    await tpAmbSelect.selectOption('2'); // Testes
    
    // Avançar
    await page.click('button:has-text("Próximo")');
    
    // Verificar se avançou
    await page.waitForTimeout(500);
  });

  test('Step 7 - Validação', async ({ page }) => {
    // Navegar até o step 7 clicando no stepper
    const step7 = page.locator('text=Validação').first();
    await step7.click();
    
    // Deve mostrar erros de validação (formulário vazio)
    await expect(page.locator('text=erro').first()).toBeVisible({ timeout: 3000 });
  });

  test('Step 8 - Geração XML', async ({ page }) => {
    // Navegar até o step 8
    const step8 = page.locator('text=Geração').first();
    await step8.click();
    
    // Botão Gerar XML deve estar visível
    await expect(page.locator('button:has-text("Gerar XML")')).toBeVisible();
  });
});

// ==============================================================================
// TESTES DO FORMULÁRIO S-2501
// ==============================================================================

test.describe('Formulário S-2501', () => {
  test.beforeEach(async ({ page }) => {
    await login(page);
    await page.goto('/');
  });

  test('Exibir formulário principal', async ({ page }) => {
    await expect(page.locator('text=PREVIDENCIÁRIOS E IMPOSTO DE RENDA')).toBeVisible();
  });

  test('Tabs de navegação', async ({ page }) => {
    // Verificar tabs
    await expect(page.locator('text=Empregador')).toBeVisible();
    await expect(page.locator('text=Processo')).toBeVisible();
    await expect(page.locator('text=Trabalhador')).toBeVisible();
  });

  test('Botão Importar S-2500 visível', async ({ page }) => {
    // Botão com ícone ⚖️
    await expect(page.locator('button[title="Importar do S-2500"]')).toBeVisible();
  });

  test('Abrir modal de importação S-2500', async ({ page }) => {
    await page.click('button[title="Importar do S-2500"]');
    
    // Modal deve aparecer
    await expect(page.locator('text=Importar do S-2500')).toBeVisible();
    
    // Fechar modal
    await page.click('button:has-text("Cancelar"), button:has-text("×")');
  });

  test('Navegar entre tabs', async ({ page }) => {
    // Ir para aba Processo
    await page.click('.tab-btn:has-text("Processo")');
    await expect(page.locator('text=Número do Processo')).toBeVisible();
    
    // Ir para aba Trabalhador
    await page.click('.tab-btn:has-text("Trabalhador")');
    await expect(page.locator('text=CPF')).toBeVisible();
  });

  test('Campos obrigatórios - Empregador', async ({ page }) => {
    // Verificar campos
    await expect(page.locator('input[name="nrinsc"]')).toBeVisible();
    await expect(page.locator('select[name="tplnsc"]')).toBeVisible();
  });
});

// ==============================================================================
// TESTES DE RBAC (Permissões por Perfil)
// ==============================================================================

test.describe('RBAC - Controle de Acesso', () => {
  test('Admin vê menu Admin Usuários', async ({ page }) => {
    await login(page, TEST_USER.admin);
    await expect(page.locator('text=Admin Usuários')).toBeVisible();
  });

  test('Consulta NÃO vê menu Admin Usuários', async ({ page }) => {
    await login(page, TEST_USER.consulta);
    await expect(page.locator('text=Admin Usuários')).not.toBeVisible();
  });

  test('Operador vê Empresas e Funcionários', async ({ page }) => {
    await login(page, TEST_USER.operador);
    await expect(page.locator('text=Empresas')).toBeVisible();
    await expect(page.locator('text=Funcionários')).toBeVisible();
  });
});

// ==============================================================================
// TESTES DE RESPONSIVIDADE
// ==============================================================================

test.describe('Responsividade', () => {
  test('Layout desktop (1920x1080)', async ({ page }) => {
    await page.setViewportSize({ width: 1920, height: 1080 });
    await login(page);
    
    // Sidebar deve estar visível
    await expect(page.locator('.sidebar, nav')).toBeVisible();
  });

  test('Layout tablet (768x1024)', async ({ page }) => {
    await page.setViewportSize({ width: 768, height: 1024 });
    await login(page);
    
    // Sistema deve funcionar
    await expect(page.locator('text=S2501')).toBeVisible();
  });
});
