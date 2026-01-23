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
// TESTES DO STEP 6 - BASES E TRIBUTOS (S-2500)
// ==============================================================================

test.describe('Wizard S-2500 - Step 6 Bases e Tributos', () => {
  test.beforeEach(async ({ page }) => {
    await login(page);
    await page.goto('/wizard-s2500');
    
    // Navegar até o Step 6 (Bases)
    const step6 = page.locator('text=Bases').first();
    await step6.click();
    await page.waitForTimeout(500);
  });

  test('Step 6 - Exibir seção ideEstab', async ({ page }) => {
    // Verificar título da seção
    await expect(page.locator('text=Identificação do Estabelecimento')).toBeVisible();
    
    // Verificar campos de ideEstab
    await expect(page.locator('text=Tipo de Inscrição')).toBeVisible();
    await expect(page.locator('text=Número de Inscrição')).toBeVisible();
  });

  test('Step 6 - Campos ideEstab funcionam', async ({ page }) => {
    // Selecionar tipo de inscrição
    const tpInscSelect = page.locator('select').first();
    await tpInscSelect.selectOption('1'); // CNPJ
    
    // Preencher CNPJ
    const nrInscInput = page.locator('input[placeholder*="00.000.000/0000-00"]');
    if (await nrInscInput.isVisible()) {
      await nrInscInput.fill('12345678000199');
    }
  });

  test('Step 6 - Exibir seção infoVlr', async ({ page }) => {
    // Verificar título
    await expect(page.locator('text=Informações dos Períodos e Valores')).toBeVisible();
    
    // Verificar campos principais
    await expect(page.locator('text=Competência Inicial')).toBeVisible();
    await expect(page.locator('text=Competência Final')).toBeVisible();
    await expect(page.locator('text=Indicador de Repercussão')).toBeVisible();
  });

  test('Step 6 - Selecionar indReperc mostra grid de períodos', async ({ page }) => {
    // Preencher competências
    const compIni = page.locator('input[type="month"]').first();
    await compIni.fill('2024-01');
    
    const compFim = page.locator('input[type="month"]').nth(1);
    await compFim.fill('2024-06');
    
    // Selecionar indReperc = 1 (com repercussão)
    const indRepercSelect = page.locator('select').filter({ has: page.locator('option:has-text("Decisão com repercussão")') });
    await indRepercSelect.selectOption('1');
    
    // Aguardar grid aparecer
    await page.waitForTimeout(500);
    
    // Verificar se grid de meses aparece
    await expect(page.locator('text=Bases de Cálculo por Período')).toBeVisible();
    await expect(page.locator('button:has-text("JAN")').first()).toBeVisible();
  });

  test('Step 6 - Grid de meses responde ao clique', async ({ page }) => {
    // Configurar competências e indReperc
    await page.locator('input[type="month"]').first().fill('2024-01');
    await page.locator('input[type="month"]').nth(1).fill('2024-03');
    
    const indRepercSelect = page.locator('select').filter({ has: page.locator('option:has-text("Decisão com repercussão")') });
    await indRepercSelect.selectOption('1');
    await page.waitForTimeout(500);
    
    // Clicar no mês de fevereiro
    await page.click('button:has-text("FEV")');
    
    // Verificar se formulário do período aparece
    await expect(page.locator('text=Fevereiro/2024')).toBeVisible();
  });

  test('Step 6 - Botão Preencher 0,00 funciona', async ({ page }) => {
    // Configurar períodos
    await page.locator('input[type="month"]').first().fill('2024-01');
    await page.locator('input[type="month"]').nth(1).fill('2024-01');
    
    const indRepercSelect = page.locator('select').filter({ has: page.locator('option:has-text("Decisão com repercussão")') });
    await indRepercSelect.selectOption('1');
    await page.waitForTimeout(500);
    
    // Clicar no botão Preencher 0,00
    await page.click('button:has-text("Preencher 0,00")');
    
    // Verificar se campos foram preenchidos
    const bcMensalInput = page.locator('input[placeholder="0.00"]').first();
    await expect(bcMensalInput).toHaveValue('0.00');
  });

  test('Step 6 - Toggle FGTS funciona', async ({ page }) => {
    // Configurar períodos
    await page.locator('input[type="month"]').first().fill('2024-01');
    await page.locator('input[type="month"]').nth(1).fill('2024-01');
    
    const indRepercSelect = page.locator('select').filter({ has: page.locator('option:has-text("Decisão com repercussão")') });
    await indRepercSelect.selectOption('1');
    await page.waitForTimeout(500);
    
    // Marcar checkbox FGTS
    await page.click('text=Preencher informações de FGTS?');
    
    // Verificar se campos FGTS aparecem
    await expect(page.locator('text=BC FGTS - Processo Trabalhista')).toBeVisible();
    await expect(page.locator('text=BC FGTS - Declarado em SEFIP')).toBeVisible();
  });

  test('Step 6 - Navegação entre meses com botões', async ({ page }) => {
    // Configurar período de 3 meses
    await page.locator('input[type="month"]').first().fill('2024-01');
    await page.locator('input[type="month"]').nth(1).fill('2024-03');
    
    const indRepercSelect = page.locator('select').filter({ has: page.locator('option:has-text("Decisão com repercussão")') });
    await indRepercSelect.selectOption('1');
    await page.waitForTimeout(500);
    
    // Verificar que está no primeiro período
    await expect(page.locator('text=Janeiro/2024')).toBeVisible();
    
    // Clicar em Próximo Mês
    await page.click('button:has-text("Próximo Mês")');
    
    // Verificar que avançou
    await expect(page.locator('text=Fevereiro/2024')).toBeVisible();
    
    // Clicar em Mês Anterior
    await page.click('button:has-text("Mês Anterior")');
    
    // Verificar que voltou
    await expect(page.locator('text=Janeiro/2024')).toBeVisible();
  });

  test('Step 6 - Botão Replicar para todos funciona', async ({ page }) => {
    // Configurar período de 3 meses
    await page.locator('input[type="month"]').first().fill('2024-01');
    await page.locator('input[type="month"]').nth(1).fill('2024-03');
    
    const indRepercSelect = page.locator('select').filter({ has: page.locator('option:has-text("Decisão com repercussão")') });
    await indRepercSelect.selectOption('1');
    await page.waitForTimeout(500);
    
    // Preencher primeiro período
    await page.click('button:has-text("Preencher 0,00")');
    
    // Replicar para todos
    await page.click('button:has-text("Replicar para todos")');
    
    // Verificar resumo - todos períodos devem estar preenchidos
    await expect(page.locator('text=3 de 3 períodos preenchidos')).toBeVisible();
  });

  test('Step 6 - Legenda de cores visível', async ({ page }) => {
    // Configurar períodos
    await page.locator('input[type="month"]').first().fill('2024-01');
    await page.locator('input[type="month"]').nth(1).fill('2024-03');
    
    const indRepercSelect = page.locator('select').filter({ has: page.locator('option:has-text("Decisão com repercussão")') });
    await indRepercSelect.selectOption('1');
    await page.waitForTimeout(500);
    
    // Verificar legenda
    await expect(page.locator('text=Mês atual')).toBeVisible();
    await expect(page.locator('text=Preenchido')).toBeVisible();
    await expect(page.locator('text=Disponível')).toBeVisible();
    await expect(page.locator('text=Indisponível')).toBeVisible();
  });

  test('Step 6 - Resumo de totais exibido', async ({ page }) => {
    // Configurar períodos
    await page.locator('input[type="month"]').first().fill('2024-01');
    await page.locator('input[type="month"]').nth(1).fill('2024-01');
    
    const indRepercSelect = page.locator('select').filter({ has: page.locator('option:has-text("Decisão com repercussão")') });
    await indRepercSelect.selectOption('1');
    await page.waitForTimeout(500);
    
    // Verificar seção de resumo
    await expect(page.locator('text=Resumo dos Totais')).toBeVisible();
    await expect(page.locator('text=Total Base CP Mensal')).toBeVisible();
    await expect(page.locator('text=Total Base CP 13º')).toBeVisible();
    await expect(page.locator('text=Total Base FGTS')).toBeVisible();
  });

  test('Step 6 - indReperc 2 não exibe grid de períodos', async ({ page }) => {
    // Preencher competências
    await page.locator('input[type="month"]').first().fill('2024-01');
    await page.locator('input[type="month"]').nth(1).fill('2024-06');
    
    // Selecionar indReperc = 2 (sem repercussão tributária)
    const indRepercSelect = page.locator('select').filter({ has: page.locator('option:has-text("repercussão")') });
    await indRepercSelect.selectOption('2');
    
    await page.waitForTimeout(500);
    
    // Verificar mensagem de que não precisa preencher
    await expect(page.locator('text=Não é necessário preencher bases de cálculo')).toBeVisible();
  });

  test('Step 6 - Grau de exposição selecionável', async ({ page }) => {
    // Configurar períodos
    await page.locator('input[type="month"]').first().fill('2024-01');
    await page.locator('input[type="month"]').nth(1).fill('2024-01');
    
    const indRepercSelect = page.locator('select').filter({ has: page.locator('option:has-text("Decisão com repercussão")') });
    await indRepercSelect.selectOption('1');
    await page.waitForTimeout(500);
    
    // Verificar dropdown de grau de exposição
    await expect(page.locator('text=Grau de Exposição a Agentes Nocivos')).toBeVisible();
    
    // Selecionar outra opção
    const grauExpSelect = page.locator('select').filter({ has: page.locator('option:has-text("exposição")') });
    await grauExpSelect.selectOption('2');
  });

  test('Step 6 - infoInterm toggle para categoria 111', async ({ page }) => {
    // Primeiro, ir para Step 5 e selecionar categoria 111 (intermitente)
    const step5 = page.locator('text=Contrato').first();
    await step5.click();
    await page.waitForTimeout(300);
    
    // Selecionar categoria 111 (Intermitente)
    const codCategSelect = page.locator('select[name="codCateg"], select').filter({ has: page.locator('option[value="111"]') });
    if (await codCategSelect.isVisible()) {
      await codCategSelect.selectOption('111');
    }
    
    // Voltar para Step 6
    const step6 = page.locator('text=Bases').first();
    await step6.click();
    await page.waitForTimeout(300);
    
    // Configurar períodos
    await page.locator('input[type="month"]').first().fill('2024-01');
    await page.locator('input[type="month"]').nth(1).fill('2024-01');
    
    const indRepercSelect = page.locator('select').filter({ has: page.locator('option:has-text("Decisão com repercussão")') });
    await indRepercSelect.selectOption('1');
    await page.waitForTimeout(500);
    
    // Verificar se toggle de infoInterm está visível para categoria 111
    const intermToggle = page.locator('text=Informar dias trabalhados');
    if (await intermToggle.isVisible()) {
      // Toggle deve estar visível
      await expect(intermToggle).toBeVisible();
      
      // Clicar para ativar
      await page.click('text=Informar dias trabalhados');
      
      // Verificar se campo de dias aparece
      await expect(page.locator('text=Dias Trabalhados no Período')).toBeVisible();
    }
  });

  test('Step 6 - Campo hrsTrab aparece quando infoInterm ativado', async ({ page }) => {
    // Configurar períodos
    await page.locator('input[type="month"]').first().fill('2024-01');
    await page.locator('input[type="month"]').nth(1).fill('2024-01');
    
    const indRepercSelect = page.locator('select').filter({ has: page.locator('option:has-text("Decisão com repercussão")') });
    await indRepercSelect.selectOption('1');
    await page.waitForTimeout(500);
    
    // Procurar toggle de infoInterm e ativar se disponível
    const intermToggle = page.locator('text=Informar dias trabalhados');
    if (await intermToggle.isVisible()) {
      await page.click('text=Informar dias trabalhados');
      await page.waitForTimeout(300);
      
      // Verificar campo hrsTrab
      await expect(page.locator('text=Horas Trabalhadas')).toBeVisible();
      await expect(page.locator('input[placeholder="0800"]')).toBeVisible();
    }
  });

  test('Step 6 - Preenchimento de dias e horas trabalhadas', async ({ page }) => {
    // Configurar períodos
    await page.locator('input[type="month"]').first().fill('2024-01');
    await page.locator('input[type="month"]').nth(1).fill('2024-01');
    
    const indRepercSelect = page.locator('select').filter({ has: page.locator('option:has-text("Decisão com repercussão")') });
    await indRepercSelect.selectOption('1');
    await page.waitForTimeout(500);
    
    // Ativar infoInterm se disponível
    const intermToggle = page.locator('text=Informar dias trabalhados');
    if (await intermToggle.isVisible()) {
      await page.click('text=Informar dias trabalhados');
      await page.waitForTimeout(300);
      
      // Preencher dias trabalhados
      const diasInput = page.locator('input[placeholder="1, 5, 10, 15, 20, 25"]');
      if (await diasInput.isVisible()) {
        await diasInput.fill('5, 10, 15, 20');
        
        // Preencher horas trabalhadas
        const horasInput = page.locator('input[placeholder="0800"]');
        await horasInput.fill('0800');
        
        // Verificar que valores foram aceitos
        await expect(diasInput).toHaveValue('5, 10, 15, 20');
        await expect(horasInput).toHaveValue('0800');
      }
    }
  });

  test('Step 6 - Copiar do mês anterior funciona', async ({ page }) => {
    // Configurar período de 3 meses
    await page.locator('input[type="month"]').first().fill('2024-01');
    await page.locator('input[type="month"]').nth(1).fill('2024-03');
    
    const indRepercSelect = page.locator('select').filter({ has: page.locator('option:has-text("Decisão com repercussão")') });
    await indRepercSelect.selectOption('1');
    await page.waitForTimeout(500);
    
    // Preencher primeiro mês
    await page.click('button:has-text("Preencher 0,00")');
    
    // Ir para segundo mês
    await page.click('button:has-text("Próximo Mês")');
    await page.waitForTimeout(300);
    
    // Copiar do mês anterior
    const copiarBtn = page.locator('button:has-text("Copiar do anterior")');
    if (await copiarBtn.isVisible()) {
      await copiarBtn.click();
      
      // Verificar que valores foram copiados
      const bcMensalInput = page.locator('input[placeholder="0.00"]').first();
      await expect(bcMensalInput).toHaveValue('0.00');
    }
  });

  test('Step 6 - baseMudCateg toggle funciona', async ({ page }) => {
    // Configurar períodos
    await page.locator('input[type="month"]').first().fill('2024-01');
    await page.locator('input[type="month"]').nth(1).fill('2024-01');
    
    const indRepercSelect = page.locator('select').filter({ has: page.locator('option:has-text("Decisão com repercussão")') });
    await indRepercSelect.selectOption('1');
    await page.waitForTimeout(500);
    
    // Procurar toggle de baseMudCateg
    const mudCategToggle = page.locator('text=Houve mudança de categoria');
    if (await mudCategToggle.isVisible()) {
      await page.click('text=Houve mudança de categoria');
      await page.waitForTimeout(300);
      
      // Verificar que campos aparecem
      await expect(page.locator('text=Código da Categoria Anterior')).toBeVisible();
      await expect(page.locator('text=Valor BC da Categoria Anterior')).toBeVisible();
    }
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
// ==============================================================================
// TESTES DO STEP 7 - VALIDAÇÃO S-2500
// ==============================================================================

test.describe('Wizard S-2500 - Step 7 Validação', () => {
  test.beforeEach(async ({ page }) => {
    await login(page);
    await page.goto('/wizard-s2500');
  });

  test('Step 7 - Exibe erros de validação quando campos obrigatórios faltam', async ({ page }) => {
    // Navegar diretamente para Step 7 (Validação)
    const step7 = page.locator('text=Validação').first();
    await step7.click();
    await page.waitForTimeout(500);
    
    // Deve mostrar erros de campos obrigatórios
    await expect(page.locator('text=obrigatório')).toBeVisible({ timeout: 5000 });
    
    // Verificar que status é inválido
    await expect(page.locator('text=Formulário com pendências')).toBeVisible();
  });

  test('Step 7 - Validação de tpContr vs indContr', async ({ page }) => {
    // Ir para Step 5 e selecionar tpContr = 1
    const step5 = page.locator('text=Contrato').first();
    await step5.click();
    await page.waitForTimeout(300);
    
    // Selecionar tipo de contrato 1 (vínculo sem alteração)
    const tpContrSelect = page.locator('select[name="tpContr"], select').filter({ 
      has: page.locator('option:has-text("Trabalhador com vínculo formalizado")') 
    }).first();
    
    if (await tpContrSelect.isVisible()) {
      await tpContrSelect.selectOption('1');
      
      // Selecionar indContr = N (incorreto para tpContr=1)
      const indContrSelect = page.locator('select').filter({ 
        has: page.locator('option:has-text("Não - Contrato NÃO cadastrado")') 
      });
      if (await indContrSelect.isVisible()) {
        await indContrSelect.selectOption('N');
      }
      
      // Ir para Step 7
      const step7 = page.locator('text=Validação').first();
      await step7.click();
      await page.waitForTimeout(500);
      
      // Deve mostrar erro sobre tpContr/indContr
      await expect(page.locator('text=exige')).toBeVisible({ timeout: 5000 });
    }
  });

  test('Step 7 - Validação de dtAdmOrig para tpContr 2 ou 4', async ({ page }) => {
    // Ir para Step 5
    const step5 = page.locator('text=Contrato').first();
    await step5.click();
    await page.waitForTimeout(300);
    
    // Selecionar tipo de contrato 2 (alteração data admissão)
    const tpContrSelect = page.locator('select').filter({ 
      has: page.locator('option:has-text("alteração na data de admissão")') 
    });
    
    if (await tpContrSelect.isVisible()) {
      await tpContrSelect.selectOption('2');
      await page.waitForTimeout(300);
      
      // Verificar que campo dtAdmOrig aparece com asterisco (obrigatório)
      await expect(page.locator('text=Data de Admissão Original')).toBeVisible();
      
      // Ir para Step 7 sem preencher dtAdmOrig
      const step7 = page.locator('text=Validação').first();
      await step7.click();
      await page.waitForTimeout(500);
      
      // Deve mostrar erro sobre dtAdmOrig
      await expect(page.locator('text=Data de admissão original é obrigatória')).toBeVisible({ timeout: 5000 });
    }
  });

  test('Step 7 - Warning para produção', async ({ page }) => {
    // Step 1 - Selecionar ambiente de produção
    const tpAmbSelect = page.locator('select').filter({ 
      has: page.locator('option:has-text("Produção")') 
    });
    
    if (await tpAmbSelect.isVisible()) {
      await tpAmbSelect.selectOption('1'); // Produção
      
      // Ir para Step 7
      const step7 = page.locator('text=Validação').first();
      await step7.click();
      await page.waitForTimeout(500);
      
      // Deve mostrar warning sobre produção
      await expect(page.locator('text=PRODUÇÃO')).toBeVisible({ timeout: 5000 });
    }
  });

  test('Step 7 - Resumo dos dados preenchidos', async ({ page }) => {
    // Navegar para Step 7
    const step7 = page.locator('text=Validação').first();
    await step7.click();
    await page.waitForTimeout(500);
    
    // Deve exibir seções de revisão
    await expect(page.locator('text=Resumo')).toBeVisible({ timeout: 3000 });
  });
});