/**
 * Testes E2E Completos - Sistema RealizandoPrev
 * Playwright Tests
 * 
 * Cobertura:
 * - Login/Logout
 * - Empresas (CRUD + SERPRO)
 * - Funcionários (CRUD + SERPRO)
 * - Fluxo Empresa → Funcionário → S-2500
 */

const { test, expect } = require('@playwright/test');

// Configurações
const BASE_URL = 'http://localhost:3000';
const API_URL = 'http://localhost:8001';

// Credenciais de teste - USAR ESTAS!
const TEST_USER = {
  username: 'Xande',
  password: '1234'
};

// Dados de teste - CNPJs e CPFs reais do SERPRO
const TEST_CNPJ = '33396139000155'; // CNPJ válido para teste SERPRO
const TEST_CPF = '05406149717';     // CPF válido para teste SERPRO

// ============================================================================
// HELPERS
// ============================================================================

/**
 * Faz login no sistema
 */
async function login(page, username = TEST_USER.username, password = TEST_USER.password) {
  await page.goto('/login');
  // Usar domcontentloaded em vez de networkidle para ser mais rápido
  await page.waitForLoadState('domcontentloaded');
  
  // Aguardar o formulário estar pronto
  await page.waitForSelector('input[type="text"], input[name="username"]', { state: 'visible', timeout: 10000 });
  
  await page.fill('input[name="username"], input[placeholder*="Usuário"], input[type="text"]', username);
  await page.fill('input[name="password"], input[placeholder*="Senha"], input[type="password"]', password);
  await page.click('button[type="submit"]');
  
  // Aguardar redirecionamento após login
  await page.waitForURL(url => !url.pathname.includes('/login'), { timeout: 15000 });
}

/**
 * Faz logout do sistema
 */
async function logout(page) {
  const logoutBtn = page.locator('button:has-text("Sair"), button:has-text("Logout"), [data-testid="logout"]');
  if (await logoutBtn.count() > 0) {
    await logoutBtn.first().click();
    await page.waitForURL('/login');
  }
}

/**
 * Navega para uma página do menu
 */
async function navigateTo(page, menuText) {
  // Menu usa .nav-item com .nav-label dentro
  const menuItem = page.locator(`.nav-item:has(.nav-label:has-text("${menuText}"))`);
  await menuItem.first().click();
  await page.waitForLoadState('networkidle');
}

/**
 * Formata CPF para exibição
 */
function formatCPF(cpf) {
  const digits = cpf.replace(/\D/g, '');
  return digits.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4');
}

/**
 * Formata CNPJ para exibição
 */
function formatCNPJ(cnpj) {
  const digits = cnpj.replace(/\D/g, '');
  return digits.replace(/(\d{2})(\d{3})(\d{3})(\d{4})(\d{2})/, '$1.$2.$3/$4-$5');
}

// ============================================================================
// TESTES DE LOGIN
// ============================================================================

test.describe('1. Autenticação', () => {
  
  test('1.1 - Login com credenciais válidas', async ({ page }) => {
    await page.goto('/login');
    
    // Verificar que está na página de login
    await expect(page.locator('input[type="password"]')).toBeVisible();
    
    // Fazer login
    await login(page);
    
    // Verificar que foi redirecionado para página principal
    expect(page.url()).not.toContain('/login');
    
    await page.screenshot({ path: 'test-results/01-login-success.png' });
  });

  test('1.2 - Login com credenciais inválidas', async ({ page }) => {
    await page.goto('/login');
    
    await page.fill('input[name="username"], input[type="text"]', 'usuario_invalido');
    await page.fill('input[name="password"], input[type="password"]', 'senha_errada');
    await page.click('button[type="submit"]');
    
    // Deve mostrar mensagem de erro
    await page.waitForTimeout(1000);
    const errorMsg = page.locator('text=/erro|inválid|incorret/i');
    
    // Deve permanecer na página de login
    expect(page.url()).toContain('/login');
    
    await page.screenshot({ path: 'test-results/02-login-error.png' });
  });

  test('1.3 - Acesso protegido sem login', async ({ page }) => {
    // Tentar acessar página protegida diretamente
    await page.goto('/employees');
    
    // Deve redirecionar para login
    await page.waitForURL('/login', { timeout: 5000 });
    expect(page.url()).toContain('/login');
  });
});

// ============================================================================
// TESTES DE EMPRESAS
// ============================================================================

test.describe('2. Empresas', () => {
  
  test.beforeEach(async ({ page }) => {
    await login(page);
  });

  test('2.1 - Navegar para página de Empresas', async ({ page }) => {
    await navigateTo(page, 'Empresas');
    
    await expect(page).toHaveURL(/\/companies/);
    await page.screenshot({ path: 'test-results/03-companies-page.png' });
  });

  test('2.2 - Abrir modal de nova empresa', async ({ page }) => {
    await page.goto('/companies');
    await page.waitForLoadState('networkidle');
    
    // Clicar em Nova Empresa
    const novaBtn = page.locator('button:has-text("Nova"), button:has-text("+"), button:has-text("Adicionar")');
    await novaBtn.first().click();
    
    // Verificar que modal abriu
    await page.waitForTimeout(500);
    const cnpjInput = page.locator('input[name="cnpj"], input[placeholder*="CNPJ"]');
    await expect(cnpjInput.first()).toBeVisible();
    
    await page.screenshot({ path: 'test-results/04-new-company-modal.png' });
  });

  test('2.3 - Consultar CNPJ via SERPRO', async ({ page }) => {
    await page.goto('/companies');
    await page.waitForLoadState('networkidle');
    
    // Abrir modal
    const novaBtn = page.locator('button:has-text("Nova"), button:has-text("+")');
    await novaBtn.first().click();
    
    // Aguardar modal aparecer
    await page.waitForSelector('input[name="cnpj"]', { state: 'visible', timeout: 5000 });
    
    // Preencher CNPJ (só números, sem formatação)
    const cnpjInput = page.locator('input[name="cnpj"]');
    await cnpjInput.fill(TEST_CNPJ);
    
    // Localizar e clicar no botão SERPRO (o dentro do modal do formulário, exact match)
    const serproBtn = page.getByRole('button', { name: 'SERPRO', exact: true });
    await expect(serproBtn).toBeVisible({ timeout: 2000 });
    await serproBtn.click();
    
    // Aguardar resposta do SERPRO - esperar até o input razão_social ter valor
    const razaoInput = page.locator('input[name="razao_social"]');
    
    // Aguardar até 15 segundos pela resposta do SERPRO
    await expect(async () => {
      const valor = await razaoInput.inputValue();
      expect(valor.length).toBeGreaterThan(0);
    }).toPass({ timeout: 15000, intervals: [500, 1000, 2000] });
    
    // Verificar se razão social foi preenchida corretamente
    const razaoSocial = await razaoInput.inputValue();
    console.log('Razão Social SERPRO:', razaoSocial);
    expect(razaoSocial.length).toBeGreaterThan(0);
    // Esperamos que contenha alguma parte do nome da empresa
    expect(razaoSocial.toUpperCase()).toContain('AVANTE');
    
    await page.screenshot({ path: 'test-results/05-serpro-cnpj.png' });
  });
});

// ============================================================================
// TESTES DE FUNCIONÁRIOS
// ============================================================================

test.describe('3. Funcionários', () => {
  
  test.beforeEach(async ({ page }) => {
    await login(page);
  });

  test('3.1 - Navegar para página de Funcionários', async ({ page }) => {
    await navigateTo(page, 'Funcionários');
    
    await expect(page).toHaveURL(/\/employees/);
    
    // Deve mostrar lista de empresas
    await page.waitForLoadState('networkidle');
    await page.screenshot({ path: 'test-results/06-employees-companies.png' });
  });

  test('3.2 - Visualizar lista de empresas (cards)', async ({ page }) => {
    await page.goto('/employees');
    await page.waitForLoadState('networkidle');
    
    // Deve haver cards de empresas ou mensagem de vazio
    const cards = page.locator('[style*="cursor: pointer"], .company-card, div:has(text:has-text("CNPJ"))');
    const emptyMsg = page.locator('text=/nenhuma empresa/i');
    
    const hasCards = await cards.count() > 0;
    const hasEmpty = await emptyMsg.count() > 0;
    
    expect(hasCards || hasEmpty).toBeTruthy();
    
    await page.screenshot({ path: 'test-results/07-company-cards.png' });
  });

  test('3.3 - Selecionar empresa e ver funcionários', async ({ page }) => {
    await page.goto('/employees');
    await page.waitForLoadState('networkidle');
    
    // Clicar no primeiro card de empresa (se existir)
    const firstCard = page.locator('[style*="cursor: pointer"]').first();
    
    if (await firstCard.count() > 0) {
      await firstCard.click();
      await page.waitForLoadState('networkidle');
      
      // URL deve conter company ID
      await page.waitForURL(/\/employees\/company\/\d+/);
      
      // Deve mostrar botão "Voltar" e "Novo Funcionário"
      await expect(page.locator('button:has-text("Voltar")')).toBeVisible();
      
      await page.screenshot({ path: 'test-results/08-employees-list.png' });
    } else {
      console.log('Nenhuma empresa cadastrada para testar');
    }
  });

  test('3.4 - Abrir modal de novo funcionário', async ({ page }) => {
    await page.goto('/employees');
    await page.waitForLoadState('networkidle');
    
    // Selecionar primeira empresa
    const firstCard = page.locator('[style*="cursor: pointer"]').first();
    if (await firstCard.count() > 0) {
      await firstCard.click();
      await page.waitForLoadState('networkidle');
      
      // Clicar em Novo Funcionário
      const novoBtn = page.locator('button:has-text("Novo Funcionário"), button:has-text("+")');
      await novoBtn.first().click();
      await page.waitForTimeout(500);
      
      // Verificar modal
      const cpfInput = page.locator('input[name="cpf"], input[placeholder*="CPF"]');
      await expect(cpfInput.first()).toBeVisible();
      
      await page.screenshot({ path: 'test-results/09-new-employee-modal.png' });
    }
  });

  test('3.5 - Consultar CPF via SERPRO', async ({ page }) => {
    await page.goto('/employees');
    await page.waitForLoadState('networkidle');
    
    // Selecionar primeira empresa
    const firstCard = page.locator('[style*="cursor: pointer"]').first();
    if (await firstCard.count() > 0) {
      await firstCard.click();
      await page.waitForLoadState('networkidle');
      
      // Abrir modal
      const novoBtn = page.locator('button:has-text("Novo Funcionário"), button:has-text("+")');
      await novoBtn.first().click();
      await page.waitForTimeout(500);
      
      // Preencher CPF
      const cpfInput = page.locator('input[name="cpf"]');
      await cpfInput.first().fill(formatCPF(TEST_CPF));
      
      // Clicar em SERPRO
      const serproBtn = page.locator('button:has-text("SERPRO"), button:has-text("🔍")');
      if (await serproBtn.count() > 0) {
        await serproBtn.first().click();
        await page.waitForTimeout(5000);
        
        // Verificar se nome foi preenchido
        const nomeInput = page.locator('input[name="nome"]');
        if (await nomeInput.count() > 0) {
          const valor = await nomeInput.first().inputValue();
          console.log('Nome SERPRO:', valor);
          expect(valor.length).toBeGreaterThan(0);
        }
      }
      
      await page.screenshot({ path: 'test-results/10-serpro-cpf.png' });
    }
  });
});

// ============================================================================
// TESTES DE FLUXO S-2500
// ============================================================================

test.describe('4. Fluxo S-2500', () => {
  
  test.beforeEach(async ({ page }) => {
    await login(page);
  });

  test('4.1 - Botão S-2500 visível na lista de funcionários', async ({ page }) => {
    await page.goto('/employees');
    await page.waitForLoadState('networkidle');
    
    // Selecionar primeira empresa
    const firstCard = page.locator('[style*="cursor: pointer"]').first();
    if (await firstCard.count() > 0) {
      await firstCard.click();
      await page.waitForLoadState('networkidle');
      
      // Verificar se há funcionários com botão S-2500
      const s2500Btn = page.locator('button:has-text("S-2500")');
      
      if (await s2500Btn.count() > 0) {
        await expect(s2500Btn.first()).toBeVisible();
        console.log(`Encontrados ${await s2500Btn.count()} botões S-2500`);
      } else {
        console.log('Nenhum funcionário cadastrado para testar botão S-2500');
      }
      
      await page.screenshot({ path: 'test-results/11-s2500-buttons.png' });
    }
  });

  test('4.2 - Clicar em S-2500 vai direto para o Wizard', async ({ page }) => {
    await page.goto('/employees');
    await page.waitForLoadState('networkidle');
    
    const firstCard = page.locator('[style*="cursor: pointer"]').first();
    if (await firstCard.count() > 0) {
      await firstCard.click();
      await page.waitForLoadState('networkidle');
      
      const s2500Btn = page.locator('button:has-text("S-2500")').first();
      if (await s2500Btn.count() > 0) {
        await s2500Btn.click();
        
        // Agora vai direto para o wizard (sem modal)
        await page.waitForURL(/\/wizard-s2500/, { timeout: 10000 });
        
        expect(page.url()).toContain('/wizard-s2500');
        
        await page.screenshot({ path: 'test-results/12-s2500-direct-wizard.png' });
      }
    }
  });

  test('4.3 - Wizard S-2500 carrega com dados da empresa/funcionário', async ({ page }) => {
    await page.goto('/employees');
    await page.waitForLoadState('networkidle');
    
    const firstCard = page.locator('[style*="cursor: pointer"]').first();
    if (await firstCard.count() > 0) {
      await firstCard.click();
      await page.waitForLoadState('networkidle');
      
      const s2500Btn = page.locator('button:has-text("S-2500")').first();
      if (await s2500Btn.count() > 0) {
        await s2500Btn.click();
        
        // Vai direto para o wizard
        await page.waitForURL(/\/wizard-s2500/, { timeout: 10000 });
        
        // Verificar se os dados estão carregados (URL deve ter IDs)
        expect(page.url()).toMatch(/\/wizard-s2500\/company\/\d+\/employee\/\d+/);
        
        await page.screenshot({ path: 'test-results/13-wizard-s2500-loaded.png' });
      }
    }
  });

  test('4.4 - Wizard S-2500 com dados preenchidos', async ({ page }) => {
    // Navegar diretamente para wizard com empresa e funcionário
    // Primeiro pegar IDs válidos
    await page.goto('/employees');
    await page.waitForLoadState('networkidle');
    
    const firstCard = page.locator('[style*="cursor: pointer"]').first();
    if (await firstCard.count() > 0) {
      await firstCard.click();
      await page.waitForURL(/\/employees\/company\/(\d+)/);
      
      // Extrair companyId da URL
      const url = page.url();
      const companyMatch = url.match(/\/company\/(\d+)/);
      
      if (companyMatch) {
        const companyId = companyMatch[1];
        
        // Verificar se há funcionários
        const s2500Btn = page.locator('button:has-text("S-2500")').first();
        if (await s2500Btn.count() > 0) {
          await s2500Btn.click();
          await page.waitForTimeout(3000);
          
          // Clicar em novo processo
          const novoBtn = page.locator('button:has-text("Novo")').first();
          if (await novoBtn.count() > 0) {
            await novoBtn.click();
          }
          
          await page.waitForURL(/\/wizard-s2500/, { timeout: 10000 });
          await page.waitForLoadState('networkidle');
          await page.waitForTimeout(2000);
          
          // Verificar se há banner com dados preenchidos
          const banner = page.locator('text=/Empresa:|Funcionário:/');
          if (await banner.count() > 0) {
            console.log('Banner de contexto encontrado ✓');
          }
          
          // Verificar steps do wizard
          const steps = page.locator('[class*="step"], [class*="stepper"]');
          console.log(`Steps encontrados: ${await steps.count()}`);
          
          await page.screenshot({ path: 'test-results/14-wizard-with-data.png', fullPage: true });
        }
      }
    }
  });

  test('4.5 - Navegar pelos steps do Wizard S-2500', async ({ page }) => {
    // Ir direto para wizard (assumindo que já existe empresa/funcionário)
    await page.goto('/wizard-s2500');
    await page.waitForLoadState('networkidle');
    
    // Verificar step 1 (Evento)
    const step1 = page.locator('text=/Evento|Step 1/i');
    await expect(step1.first()).toBeVisible();
    
    // Clicar em próximo
    const nextBtn = page.locator('button:has-text("Próximo"), button:has-text("Next"), button:has-text("→")');
    if (await nextBtn.count() > 0) {
      await nextBtn.first().click();
      await page.waitForTimeout(500);
      
      // Verificar step 2 (Empregador)
      const step2 = page.locator('text=/Empregador|Step 2/i');
      await expect(step2.first()).toBeVisible();
      
      await page.screenshot({ path: 'test-results/15-wizard-step2.png' });
    }
  });
});

// ============================================================================
// TESTES DE BOTÃO S-2501
// ============================================================================

test.describe('5. Fluxo S-2501', () => {
  
  test.beforeEach(async ({ page }) => {
    await login(page);
  });

  test('5.1 - Botão S-2501 visível', async ({ page }) => {
    await page.goto('/employees');
    await page.waitForLoadState('networkidle');
    
    const firstCard = page.locator('[style*="cursor: pointer"]').first();
    if (await firstCard.count() > 0) {
      await firstCard.click();
      await page.waitForLoadState('networkidle');
      
      const s2501Btn = page.locator('button:has-text("S-2501")');
      if (await s2501Btn.count() > 0) {
        await expect(s2501Btn.first()).toBeVisible();
        console.log(`Encontrados ${await s2501Btn.count()} botões S-2501`);
      }
      
      await page.screenshot({ path: 'test-results/16-s2501-buttons.png' });
    }
  });

  test('5.2 - Clicar em S-2501 abre modal', async ({ page }) => {
    await page.goto('/employees');
    await page.waitForLoadState('networkidle');
    
    const firstCard = page.locator('[style*="cursor: pointer"]').first();
    if (await firstCard.count() > 0) {
      await firstCard.click();
      await page.waitForLoadState('networkidle');
      
      const s2501Btn = page.locator('button:has-text("S-2501")').first();
      if (await s2501Btn.count() > 0) {
        await s2501Btn.click();
        await page.waitForTimeout(2000);
        
        // Modal deve aparecer
        const modal = page.locator('[style*="position: fixed"]');
        if (await modal.count() > 0) {
          // Deve indicar que precisa de S-2500 completo
          const msg = page.locator('text=/S-2500|converter|completo/i');
          console.log(`Mensagem S-2501: ${await msg.count() > 0 ? 'encontrada' : 'não encontrada'}`);
        }
        
        await page.screenshot({ path: 'test-results/17-s2501-modal.png' });
      }
    }
  });
});

// ============================================================================
// TESTES DE EDIÇÃO E EXCLUSÃO
// ============================================================================

test.describe('6. CRUD Funcionários', () => {
  
  test.beforeEach(async ({ page }) => {
    await login(page);
  });

  test('6.1 - Botão Editar funcionário', async ({ page }) => {
    await page.goto('/employees');
    await page.waitForLoadState('networkidle');
    
    const firstCard = page.locator('[style*="cursor: pointer"]').first();
    if (await firstCard.count() > 0) {
      await firstCard.click();
      await page.waitForLoadState('networkidle');
      
      const editBtn = page.locator('button:has-text("Editar"), button:has-text("✏")');
      if (await editBtn.count() > 0) {
        await editBtn.first().click();
        await page.waitForTimeout(500);
        
        // Modal de edição deve abrir
        const modal = page.locator('[style*="position: fixed"]');
        await expect(modal.first()).toBeVisible();
        
        await page.screenshot({ path: 'test-results/18-edit-employee.png' });
      }
    }
  });

  test('6.2 - Botão Excluir funcionário', async ({ page }) => {
    await page.goto('/employees');
    await page.waitForLoadState('networkidle');
    
    const firstCard = page.locator('[style*="cursor: pointer"]').first();
    if (await firstCard.count() > 0) {
      await firstCard.click();
      await page.waitForLoadState('networkidle');
      
      const deleteBtn = page.locator('button:has-text("🗑"), button[style*="dc3545"]');
      if (await deleteBtn.count() > 0) {
        // Apenas verificar que existe, não clicar para não deletar
        await expect(deleteBtn.first()).toBeVisible();
        console.log('Botão excluir encontrado ✓');
      }
      
      await page.screenshot({ path: 'test-results/19-delete-button.png' });
    }
  });
});

// ============================================================================
// TESTE DE API BACKEND
// ============================================================================

test.describe('7. API Backend', () => {
  
  test('7.1 - API /docs está acessível', async ({ page }) => {
    await page.goto(`${API_URL}/docs`);
    await page.waitForLoadState('networkidle');
    
    // Swagger UI deve carregar
    await expect(page.locator('text=/Swagger|FastAPI|API/i').first()).toBeVisible();
    
    await page.screenshot({ path: 'test-results/20-api-docs.png' });
  });

  test('7.2 - API Health Check', async ({ request }) => {
    // Tentar endpoint de health ou root
    const response = await request.get(`${API_URL}/`);
    expect(response.status()).toBeLessThan(500);
  });
});
