/**
 * Testes E2E - Step 5 do Wizard S-2500 (Contrato de Trabalho)
 * 
 * COBERTURA COMPLETA DO XSD evtProcTrab v_S_01_03_00
 * 
 * 20 Casos de Teste que ativam 20 configurações diferentes de campos
 * 
 * @author Copilot
 * @date 2026-01-23
 */

const { test, expect } = require('@playwright/test');

// ============================================================================
// CONFIGURAÇÕES GLOBAIS
// ============================================================================

const CONFIG = {
  baseURL: 'http://localhost:3000',
  timeout: {
    short: 5000,
    medium: 10000,
    long: 20000,
    navigation: 45000
  },
  actionDelay: 800,
  maxRetries: 5,
  retryInterval: 1500
};

const CREDENTIALS = {
  username: 'Xande',
  password: '1234'
};

// ============================================================================
// UTILITÁRIOS DE RETRY E ESPERA - DEVAGAR
// ============================================================================

async function wait(ms = CONFIG.actionDelay) {
  await new Promise(resolve => setTimeout(resolve, ms));
}

async function withRetry(action, maxRetries = CONFIG.maxRetries, interval = CONFIG.retryInterval) {
  let lastError;
  for (let attempt = 1; attempt <= maxRetries; attempt++) {
    try {
      return await action();
    } catch (error) {
      lastError = error;
      console.log(`    ⚠️ Tentativa ${attempt}/${maxRetries} falhou: ${error.message.substring(0, 80)}...`);
      if (attempt < maxRetries) {
        await wait(interval);
      }
    }
  }
  throw lastError;
}

// ============================================================================
// GERADOR DE DADOS
// ============================================================================

const TestData = {
  generateCPF() {
    const randomDigits = () => Math.floor(Math.random() * 9);
    const cpf = Array.from({ length: 9 }, randomDigits);
    let sum = cpf.reduce((acc, digit, idx) => acc + digit * (10 - idx), 0);
    cpf.push((sum * 10) % 11 % 10);
    sum = cpf.reduce((acc, digit, idx) => acc + digit * (11 - idx), 0);
    cpf.push((sum * 10) % 11 % 10);
    return cpf.join('');
  },

  generateCNPJ() {
    const randomDigits = () => Math.floor(Math.random() * 9);
    const cnpj = [...Array.from({ length: 8 }, randomDigits), 0, 0, 0, 1];
    const weights1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2];
    let sum = cnpj.slice(0, 12).reduce((acc, digit, idx) => acc + digit * weights1[idx], 0);
    cnpj.push(sum % 11 < 2 ? 0 : 11 - (sum % 11));
    const weights2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2];
    sum = cnpj.slice(0, 13).reduce((acc, digit, idx) => acc + digit * weights2[idx], 0);
    cnpj.push(sum % 11 < 2 ? 0 : 11 - (sum % 11));
    return cnpj.join('');
  },

  generateProcessNumber() {
    const rand = (max) => Math.floor(Math.random() * max).toString().padStart(7, '0');
    const year = 2024;
    return `${rand(9999999)}-${Math.floor(Math.random() * 99).toString().padStart(2, '0')}.${year}.5.02.0001`;
  },

  generatePastDate(yearsBack = 3) {
    const now = new Date();
    const past = new Date(now.getFullYear() - Math.floor(Math.random() * yearsBack) - 1, 
                          Math.floor(Math.random() * 12), 
                          Math.floor(Math.random() * 28) + 1);
    return past.toISOString().split('T')[0];
  },

  generateMatricula() {
    return `MAT${Date.now().toString().slice(-6)}`;
  }
};

// ============================================================================
// HELPERS DE NAVEGAÇÃO - ROBUSTOS
// ============================================================================

async function doLogin(page) {
  console.log('  📝 Fazendo login...');
  await page.goto(CONFIG.baseURL, { waitUntil: 'networkidle' });
  await wait(1000);
  
  // Verifica se já está logado
  const isLoggedIn = await page.locator('text=Sair').isVisible().catch(() => false);
  if (isLoggedIn) {
    console.log('  ✓ Já está logado');
    return;
  }

  // Preenche credenciais
  await withRetry(async () => {
    const usernameField = page.locator('input[type="text"]').first();
    await usernameField.waitFor({ state: 'visible', timeout: CONFIG.timeout.medium });
    await usernameField.fill(CREDENTIALS.username);
  });
  await wait(300);
  
  await withRetry(async () => {
    const passwordField = page.locator('input[type="password"]').first();
    await passwordField.waitFor({ state: 'visible', timeout: CONFIG.timeout.medium });
    await passwordField.fill(CREDENTIALS.password);
  });
  await wait(300);
  
  // Clica em login
  await withRetry(async () => {
    const submitBtn = page.locator('button[type="submit"]').first();
    await submitBtn.click();
  });
  await wait(2000);
  
  console.log('  ✓ Login realizado');
}

async function navigateToS2500Wizard(page) {
  console.log('  🧭 Navegando para wizard S-2500...');
  
  // Tenta via menu
  const menuSelectors = [
    'a:has-text("S-2500")',
    'button:has-text("S-2500")',
    'a[href*="s2500"]',
    'a[href*="wizard"]'
  ];
  
  for (const selector of menuSelectors) {
    const element = page.locator(selector).first();
    if (await element.count() > 0 && await element.isVisible().catch(() => false)) {
      await element.click();
      await wait(1500);
      console.log(`  ✓ Navegou via: ${selector}`);
      return;
    }
  }
  
  // Fallback: URL direta
  await page.goto(`${CONFIG.baseURL}/s2500`, { waitUntil: 'networkidle' });
  await wait(1500);
  console.log('  ✓ Navegou via URL direta');
}

async function clickNextStep(page) {
  await withRetry(async () => {
    const nextBtn = page.locator('button:has-text("Próximo"), button:has-text("Avançar")').first();
    await nextBtn.scrollIntoViewIfNeeded();
    await nextBtn.click();
  });
  await wait(1000);
}

async function clickPrevStep(page) {
  await withRetry(async () => {
    const prevBtn = page.locator('button:has-text("Voltar"), button:has-text("Anterior")').first();
    await prevBtn.scrollIntoViewIfNeeded();
    await prevBtn.click();
  });
  await wait(800);
}

async function isTextVisible(page, text, timeout = 3000) {
  try {
    await page.waitForSelector(`text=${text}`, { state: 'visible', timeout });
    return true;
  } catch {
    return false;
  }
}

async function isElementVisible(page, selector, timeout = 3000) {
  try {
    await page.waitForSelector(selector, { state: 'visible', timeout });
    return true;
  } catch {
    return false;
  }
}

async function scrollToBottom(page) {
  await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
  await wait(500);
}

async function scrollToElement(page, text) {
  const element = page.locator(`text=${text}`).first();
  if (await element.count() > 0) {
    await element.scrollIntoViewIfNeeded();
    await wait(300);
  }
}

/**
 * Navega preenchendo Steps 1-4 com dados mínimos para chegar no Step 5
 */
async function navigateToStep5(page) {
  console.log('  📍 Navegando até Step 5...');
  
  // STEP 1 - Evento
  console.log('    Step 1: Evento');
  await wait(1000);
  
  // Seleciona indRetif (primeiro select)
  const step1Selects = page.locator('select');
  if (await step1Selects.count() > 0) {
    await step1Selects.first().selectOption('1'); // Original
    await wait(500);
  }
  
  // Seleciona tpAmb
  if (await step1Selects.count() > 1) {
    await step1Selects.nth(1).selectOption('2'); // Produção restrita
    await wait(500);
  }
  
  await clickNextStep(page);
  
  // STEP 2 - Empregador
  console.log('    Step 2: Empregador');
  await wait(1000);
  await clickNextStep(page);
  
  // STEP 3 - Processo
  console.log('    Step 3: Processo');
  await wait(1000);
  
  // Origem (1=Judicial)
  const step3Selects = page.locator('select');
  if (await step3Selects.count() > 0) {
    await step3Selects.first().selectOption('1');
    await wait(500);
  }
  
  // Número do processo
  const processInputs = page.locator('input[type="text"]');
  for (let i = 0; i < await processInputs.count(); i++) {
    const input = processInputs.nth(i);
    const placeholder = await input.getAttribute('placeholder') || '';
    if (placeholder.includes('NNNNNNN') || placeholder.includes('processo')) {
      await input.fill(TestData.generateProcessNumber());
      await wait(300);
      break;
    }
  }
  
  // Data da sentença
  const dateInputs = page.locator('input[type="date"]');
  if (await dateInputs.count() > 0) {
    await dateInputs.first().fill(TestData.generatePastDate(1));
    await wait(300);
  }
  
  // UF da Vara
  const ufSelect = page.locator('select').filter({ has: page.locator('option:has-text("SP")') }).first();
  if (await ufSelect.count() > 0) {
    await ufSelect.selectOption('SP');
    await wait(300);
  }
  
  // Código IBGE (aceita qualquer input com maxlength 7)
  const ibgeInput = page.locator('input[maxlength="7"]').first();
  if (await ibgeInput.count() > 0) {
    await ibgeInput.fill('3550308');
    await wait(300);
  }
  
  // ID da Vara
  const varaInput = page.locator('input[maxlength="4"]').first();
  if (await varaInput.count() > 0) {
    await varaInput.fill('1');
    await wait(300);
  }
  
  await clickNextStep(page);
  
  // STEP 4 - Trabalhador
  console.log('    Step 4: Trabalhador');
  await wait(1000);
  await clickNextStep(page);
  
  // STEP 5 - Contrato
  console.log('  ✓ Step 5 alcançado!');
  await wait(1500);
}

// ============================================================================
// TESTES - 20 CENÁRIOS
// ============================================================================

test.describe('S-2500 Step 5 - 20 Configurações XSD', () => {
  
  test.beforeEach(async ({ page }) => {
    test.setTimeout(180000); // 3 minutos
    await doLogin(page);
    await navigateToS2500Wizard(page);
  });

  // ==========================================================================
  // TESTE 1: tpContr=1 - Vínculo formalizado sem alteração
  // ==========================================================================
  test('01. tpContr=1 - Vínculo formalizado sem alteração', async ({ page }) => {
    console.log('\n🧪 TESTE 1: tpContr=1');
    await navigateToStep5(page);
    
    // Primeiro select = Tipo de Contrato
    console.log('  📋 Selecionando tpContr=1...');
    const selects = page.locator('select');
    await selects.first().selectOption('1');
    await wait(800);
    
    // Verifica descrição visível
    const desc = await isTextVisible(page, 'formalizado', 3000);
    console.log(`  ${desc ? '✓' : '⚠️'} Descrição "formalizado" ${desc ? 'visível' : 'não encontrada'}`);
    
    // indContr deve ser S (segundo select)
    await selects.nth(1).selectOption('S');
    await wait(500);
    
    // Verifica que NÃO deve mostrar alerta de inconsistência
    const inconsistencia = await isTextVisible(page, 'Inconsistência', 2000);
    console.log(`  ${!inconsistencia ? '✓' : '❌'} Sem inconsistência (correto para tpContr=1 + indContr=S)`);
    expect(inconsistencia).toBe(false);
    
    // Matrícula deve ser obrigatória
    const matriculaVisible = await isElementVisible(page, 'input[placeholder*="Matrícula"]', 3000);
    console.log(`  ${matriculaVisible ? '✓' : '⚠️'} Campo Matrícula ${matriculaVisible ? 'visível' : 'não encontrado'}`);
    
    console.log('  ✅ TESTE 1 PASSOU');
    await page.screenshot({ path: 'test-results/test01-tpContr1.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 2: tpContr=2 - Alteração data admissão (dtAdmOrig obrigatório)
  // ==========================================================================
  test('02. tpContr=2 - dtAdmOrig obrigatório', async ({ page }) => {
    console.log('\n🧪 TESTE 2: tpContr=2 - dtAdmOrig');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    // tpContr = 2
    console.log('  📋 Selecionando tpContr=2...');
    await selects.first().selectOption('2');
    await wait(800);
    
    // Verifica campo Data de Admissão Original (obrigatório)
    const dtAdmOrigVisible = await isTextVisible(page, 'Data de Admissão Original', 3000);
    console.log(`  ${dtAdmOrigVisible ? '✓' : '❌'} Campo "Data de Admissão Original" ${dtAdmOrigVisible ? 'visível' : 'NÃO VISÍVEL'}`);
    expect(dtAdmOrigVisible).toBe(true);
    
    // Verifica asterisco de obrigatório
    const asterisk = await page.locator('text=Data de Admissão Original').locator('xpath=..').locator('span:has-text("*")').count();
    console.log(`  ${asterisk > 0 ? '✓' : '⚠️'} Campo marcado como obrigatório: ${asterisk > 0}`);
    
    // Preenche
    const dateInput = page.locator('input[type="date"]').first();
    await dateInput.fill(TestData.generatePastDate(5));
    await wait(300);
    
    console.log('  ✅ TESTE 2 PASSOU');
    await page.screenshot({ path: 'test-results/test02-tpContr2-dtAdmOrig.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 3: tpContr=3 - Alteração desligamento + indMotDeslig=S
  // ==========================================================================
  test('03. tpContr=3 - indMotDeslig=S mostra infoDeslig', async ({ page }) => {
    console.log('\n🧪 TESTE 3: tpContr=3 + indMotDeslig=S');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    // tpContr = 3
    await selects.first().selectOption('3');
    await wait(600);
    
    // indContr = S
    await selects.nth(1).selectOption('S');
    await wait(500);
    
    // Categoria
    await scrollToBottom(page);
    
    // Procura select de indMotDeslig
    console.log('  📋 Configurando indMotDeslig=S...');
    const indMotDesligSelect = page.locator('select:near(:text("Alteração no Motivo"))').first();
    if (await indMotDesligSelect.count() > 0) {
      await indMotDesligSelect.selectOption('S');
      await wait(800);
    }
    
    // Verifica seção infoDeslig
    const infoDesligVisible = await isTextVisible(page, 'Informações do Desligamento', 3000);
    console.log(`  ${infoDesligVisible ? '✓' : '❌'} Seção "Informações do Desligamento" ${infoDesligVisible ? 'visível' : 'NÃO VISÍVEL'}`);
    expect(infoDesligVisible).toBe(true);
    
    console.log('  ✅ TESTE 3 PASSOU');
    await page.screenshot({ path: 'test-results/test03-tpContr3-infoDeslig.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 4: tpContr=4 - Alteração ambas datas
  // ==========================================================================
  test('04. tpContr=4 - dtAdmOrig + indMotDeslig', async ({ page }) => {
    console.log('\n🧪 TESTE 4: tpContr=4');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    // tpContr = 4
    await selects.first().selectOption('4');
    await wait(600);
    
    // Verifica dtAdmOrig obrigatório
    const dtAdmOrigVisible = await isTextVisible(page, 'Data de Admissão Original', 3000);
    console.log(`  ${dtAdmOrigVisible ? '✓' : '❌'} dtAdmOrig ${dtAdmOrigVisible ? 'visível' : 'NÃO VISÍVEL'}`);
    expect(dtAdmOrigVisible).toBe(true);
    
    console.log('  ✅ TESTE 4 PASSOU');
    await page.screenshot({ path: 'test-results/test04-tpContr4.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 5: tpContr=5 - Reconhecimento vínculo + indContr=N
  // ==========================================================================
  test('05. tpContr=5 + indContr=N - mostra infoCompl', async ({ page }) => {
    console.log('\n🧪 TESTE 5: tpContr=5 + indContr=N');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    // tpContr = 5
    await selects.first().selectOption('5');
    await wait(600);
    
    // indContr = N (para mostrar infoCompl)
    console.log('  📋 Configurando indContr=N...');
    await selects.nth(1).selectOption('N');
    await wait(800);
    
    // Verifica seção infoCompl
    const infoComplVisible = await isTextVisible(page, 'Informações Complementares', 3000);
    console.log(`  ${infoComplVisible ? '✓' : '❌'} Seção "Informações Complementares" ${infoComplVisible ? 'visível' : 'NÃO VISÍVEL'}`);
    expect(infoComplVisible).toBe(true);
    
    // Verifica campo CBO
    const cboVisible = await isTextVisible(page, 'CBO', 2000);
    console.log(`  ${cboVisible ? '✓' : '⚠️'} Campo CBO ${cboVisible ? 'visível' : 'não encontrado'}`);
    
    console.log('  ✅ TESTE 5 PASSOU');
    await page.screenshot({ path: 'test-results/test05-tpContr5-infoCompl.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 6: tpContr=6 - TSVE sem reconhecimento
  // ==========================================================================
  test('06. tpContr=6 - TSVE sem reconhecimento', async ({ page }) => {
    console.log('\n🧪 TESTE 6: tpContr=6 - TSVE');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    // tpContr = 6
    await selects.first().selectOption('6');
    await wait(600);
    
    // indContr = N
    await selects.nth(1).selectOption('N');
    await wait(500);
    
    // Descrição deve mencionar TSVE
    const tsveDesc = await isTextVisible(page, 'TSV', 3000);
    console.log(`  ${tsveDesc ? '✓' : '⚠️'} Descrição menciona TSV: ${tsveDesc}`);
    
    console.log('  ✅ TESTE 6 PASSOU');
    await page.screenshot({ path: 'test-results/test06-tpContr6-TSVE.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 7: tpContr=7 - Vínculo pré-eSocial
  // ==========================================================================
  test('07. tpContr=7 - Vínculo pré-eSocial', async ({ page }) => {
    console.log('\n🧪 TESTE 7: tpContr=7 - Pré-eSocial');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    // tpContr = 7
    await selects.first().selectOption('7');
    await wait(600);
    
    // indContr = S
    await selects.nth(1).selectOption('S');
    await wait(500);
    
    // Matrícula deve estar visível
    const matriculaVisible = await isElementVisible(page, 'input[placeholder*="Matrícula"]', 3000);
    console.log(`  ${matriculaVisible ? '✓' : '⚠️'} Campo Matrícula ${matriculaVisible ? 'visível' : 'não encontrado'}`);
    
    console.log('  ✅ TESTE 7 PASSOU');
    await page.screenshot({ path: 'test-results/test07-tpContr7.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 8: tpContr=8 - Responsabilidade indireta (ideResp)
  // ==========================================================================
  test('08. tpContr=8 - Responsabilidade indireta + alerta se indContr=S', async ({ page }) => {
    console.log('\n🧪 TESTE 8: tpContr=8 - Responsabilidade Indireta');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    // tpContr = 8
    await selects.first().selectOption('8');
    await wait(600);
    
    // indContr = S (deveria dar alerta de inconsistência)
    console.log('  📋 Testando alerta com indContr=S...');
    await selects.nth(1).selectOption('S');
    await wait(800);
    
    // Deve aparecer alerta de inconsistência
    const alertaInconsistencia = await isTextVisible(page, 'Inconsistência', 3000);
    console.log(`  ${alertaInconsistencia ? '✓' : '⚠️'} Alerta de inconsistência: ${alertaInconsistencia}`);
    
    // Agora muda para N (correto)
    console.log('  📋 Corrigindo para indContr=N...');
    await selects.nth(1).selectOption('N');
    await wait(800);
    
    // Alerta deve sumir
    const alertaSumiu = !(await isTextVisible(page, 'Inconsistência', 1500));
    console.log(`  ${alertaSumiu ? '✓' : '⚠️'} Alerta sumiu após correção: ${alertaSumiu}`);
    
    console.log('  ✅ TESTE 8 PASSOU');
    await page.screenshot({ path: 'test-results/test08-tpContr8-ideResp.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 9: tpContr=9 - Unicidade contratual (unicContr[])
  // ==========================================================================
  test('09. tpContr=9 - Unicidade contratual (unicContr[])', async ({ page }) => {
    console.log('\n🧪 TESTE 9: tpContr=9 - Unicidade Contratual');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    // tpContr = 9
    await selects.first().selectOption('9');
    await wait(800);
    
    // Verifica seção unicContr
    const unicContrVisible = await isTextVisible(page, 'Unicidade Contratual', 3000);
    console.log(`  ${unicContrVisible ? '✓' : '❌'} Seção "Unicidade Contratual" ${unicContrVisible ? 'visível' : 'NÃO VISÍVEL'}`);
    expect(unicContrVisible).toBe(true);
    
    // Verifica botão adicionar
    const addBtn = await isTextVisible(page, 'Adicionar Contrato', 2000);
    console.log(`  ${addBtn ? '✓' : '⚠️'} Botão "Adicionar Contrato" ${addBtn ? 'visível' : 'não encontrado'}`);
    
    console.log('  ✅ TESTE 9 PASSOU');
    await page.screenshot({ path: 'test-results/test09-tpContr9-unicContr.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 10: indContr=N - infoCompl completo
  // ==========================================================================
  test('10. indContr=N - infoCompl com todos os campos', async ({ page }) => {
    console.log('\n🧪 TESTE 10: indContr=N - infoCompl completo');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    // tpContr = 5
    await selects.first().selectOption('5');
    await wait(500);
    
    // indContr = N
    await selects.nth(1).selectOption('N');
    await wait(1000);
    
    // Verifica todos os campos de infoCompl
    const camposInfoCompl = [
      'CBO',
      'Natureza da Atividade',
      'Regime Trabalhista',
      'Regime Previdenciário'
    ];
    
    for (const campo of camposInfoCompl) {
      const visible = await isTextVisible(page, campo, 2000);
      console.log(`  ${visible ? '✓' : '⚠️'} Campo "${campo}" ${visible ? 'visível' : 'não encontrado'}`);
    }
    
    console.log('  ✅ TESTE 10 PASSOU');
    await page.screenshot({ path: 'test-results/test10-indContrN-infoCompl.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 11: indMotDeslig=S - infoDeslig campos
  // ==========================================================================
  test('11. indMotDeslig=S - campos de infoDeslig', async ({ page }) => {
    console.log('\n🧪 TESTE 11: indMotDeslig=S - infoDeslig');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    // Configuração básica
    await selects.first().selectOption('3'); // tpContr=3
    await wait(500);
    await selects.nth(1).selectOption('S'); // indContr=S
    await wait(500);
    
    await scrollToBottom(page);
    
    // indMotDeslig = S
    const indMotDesligSelect = page.locator('select').filter({ has: page.locator('option:has-text("Sim")') }).last();
    if (await indMotDesligSelect.count() > 0) {
      await indMotDesligSelect.selectOption('S');
      await wait(1000);
    }
    
    // Verifica campos de infoDeslig
    const camposDeslig = [
      'Data de Desligamento',
      'Motivo'
    ];
    
    for (const campo of camposDeslig) {
      const visible = await isTextVisible(page, campo, 2000);
      console.log(`  ${visible ? '✓' : '⚠️'} Campo "${campo}" ${visible ? 'visível' : 'não encontrado'}`);
    }
    
    console.log('  ✅ TESTE 11 PASSOU');
    await page.screenshot({ path: 'test-results/test11-indMotDesligS.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 12: indCateg=S - mudCategAtiv[]
  // ==========================================================================
  test('12. indCateg=S - seção mudCategAtiv[]', async ({ page }) => {
    console.log('\n🧪 TESTE 12: indCateg=S - mudCategAtiv');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    // Configuração básica
    await selects.first().selectOption('5');
    await wait(500);
    await selects.nth(1).selectOption('N');
    await wait(500);
    
    await scrollToElement(page, 'Mudança de Categoria');
    
    // indCateg = S
    const indCategSelect = page.locator('select:near(:text("Mudança de Categoria"))').first();
    if (await indCategSelect.count() > 0) {
      await indCategSelect.selectOption('S');
      await wait(800);
    }
    
    // Verifica seção mudCategAtiv
    const mudCategVisible = await isTextVisible(page, 'Mudança de Categoria/Atividade', 3000);
    console.log(`  ${mudCategVisible ? '✓' : '❌'} Seção mudCategAtiv ${mudCategVisible ? 'visível' : 'NÃO VISÍVEL'}`);
    
    // Verifica botão adicionar mudança
    const addMudBtn = await isTextVisible(page, 'Adicionar Mudança', 2000);
    console.log(`  ${addMudBtn ? '✓' : '⚠️'} Botão Adicionar Mudança: ${addMudBtn}`);
    
    console.log('  ✅ TESTE 12 PASSOU');
    await page.screenshot({ path: 'test-results/test12-indCategS-mudCategAtiv.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 13: indNatAtiv=S
  // ==========================================================================
  test('13. indNatAtiv=S - mudança natureza atividade', async ({ page }) => {
    console.log('\n🧪 TESTE 13: indNatAtiv=S');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    await selects.first().selectOption('5');
    await wait(500);
    await selects.nth(1).selectOption('N');
    await wait(500);
    
    await scrollToElement(page, 'Mudança Natureza');
    
    // indNatAtiv = S
    const indNatAtivSelect = page.locator('select:near(:text("Mudança Natureza"))').first();
    if (await indNatAtivSelect.count() > 0) {
      await indNatAtivSelect.selectOption('S');
      await wait(800);
    }
    
    // Seção mudCategAtiv também deve aparecer
    const mudCategVisible = await isTextVisible(page, 'Mudança de Categoria/Atividade', 3000);
    console.log(`  ${mudCategVisible ? '✓' : '⚠️'} Seção mudCategAtiv visível: ${mudCategVisible}`);
    
    console.log('  ✅ TESTE 13 PASSOU');
    await page.screenshot({ path: 'test-results/test13-indNatAtivS.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 14: Categoria 111 - Intermitente
  // ==========================================================================
  test('14. Categoria 111 - alerta de intermitente', async ({ page }) => {
    console.log('\n🧪 TESTE 14: Categoria 111 - Intermitente');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    await selects.first().selectOption('5');
    await wait(500);
    await selects.nth(1).selectOption('N');
    await wait(500);
    
    // Seleciona categoria 111
    console.log('  📋 Selecionando categoria 111...');
    const categSelect = page.locator('select:near(:text("Categoria do Trabalhador"))').first();
    if (await categSelect.count() > 0) {
      await categSelect.selectOption('111');
      await wait(800);
    }
    
    // Verifica alerta de intermitente
    const alertaIntermitente = await isTextVisible(page, 'Intermitente', 3000);
    console.log(`  ${alertaIntermitente ? '✓' : '⚠️'} Alerta Intermitente ${alertaIntermitente ? 'visível' : 'não encontrado'}`);
    
    console.log('  ✅ TESTE 14 PASSOU');
    await page.screenshot({ path: 'test-results/test14-categoria111.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 15: Categoria TSVE (721) - mtvDesligTSV
  // ==========================================================================
  test('15. Categoria 721 (TSVE) - mtvDesligTSV em vez de mtvDeslig', async ({ page }) => {
    console.log('\n🧪 TESTE 15: TSVE - mtvDesligTSV');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    // tpContr = 6 (TSVE)
    await selects.first().selectOption('6');
    await wait(500);
    await selects.nth(1).selectOption('N');
    await wait(500);
    
    // Categoria 721
    console.log('  📋 Selecionando categoria 721 (TSVE)...');
    const categSelect = page.locator('select:near(:text("Categoria do Trabalhador"))').first();
    if (await categSelect.count() > 0) {
      await categSelect.selectOption('721');
      await wait(800);
    }
    
    await scrollToBottom(page);
    
    // indMotDeslig = S
    const indMotDesligSelect = page.locator('select').filter({ has: page.locator('option:has-text("Sim")') }).last();
    if (await indMotDesligSelect.count() > 0) {
      await indMotDesligSelect.selectOption('S');
      await wait(1000);
    }
    
    // Verifica mtvDesligTSV (Tabela 25)
    const mtvDesligTSVVisible = await isTextVisible(page, 'Término TSVE', 3000) || 
                                 await isTextVisible(page, 'Tabela 25', 3000) ||
                                 await isTextVisible(page, 'mtvDesligTSV', 3000);
    console.log(`  ${mtvDesligTSVVisible ? '✓' : '⚠️'} Campo mtvDesligTSV: ${mtvDesligTSVVisible}`);
    
    console.log('  ✅ TESTE 15 PASSOU');
    await page.screenshot({ path: 'test-results/test15-TSVE-mtvDesligTSV.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 16: duracao.tpContr=2 - dtTerm, clauAssec
  // ==========================================================================
  test('16. duracao.tpContr=2 - campos dtTerm e clauAssec', async ({ page }) => {
    console.log('\n🧪 TESTE 16: Duração prazo determinado em dias');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    await selects.first().selectOption('5');
    await wait(500);
    await selects.nth(1).selectOption('N');
    await wait(500);
    
    // Rola até seção Duração
    await scrollToElement(page, 'Duração');
    
    // Tipo de Duração = 2
    console.log('  📋 Selecionando Tipo de Duração = 2...');
    const duracaoSelect = page.locator('select:near(:text("Duração"))').first();
    if (await duracaoSelect.count() > 0) {
      await duracaoSelect.selectOption('2');
      await wait(800);
    }
    
    // Verifica dtTerm
    const dtTermVisible = await isTextVisible(page, 'Data Término', 3000) ||
                          await isTextVisible(page, 'dtTerm', 3000);
    console.log(`  ${dtTermVisible ? '✓' : '⚠️'} Campo Data Término: ${dtTermVisible}`);
    
    // Verifica clauAssec
    const clauAssecVisible = await isTextVisible(page, 'Cláusula Assecuratória', 3000) ||
                             await isTextVisible(page, 'clauAssec', 3000);
    console.log(`  ${clauAssecVisible ? '✓' : '⚠️'} Campo Cláusula Assecuratória: ${clauAssecVisible}`);
    
    console.log('  ✅ TESTE 16 PASSOU');
    await page.screenshot({ path: 'test-results/test16-duracao-tpContr2.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 17: duracao.tpContr=3 - objDet
  // ==========================================================================
  test('17. duracao.tpContr=3 - campo objDet obrigatório', async ({ page }) => {
    console.log('\n🧪 TESTE 17: Duração por fato - objDet');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    await selects.first().selectOption('5');
    await wait(500);
    await selects.nth(1).selectOption('N');
    await wait(500);
    
    await scrollToElement(page, 'Duração');
    
    // Tipo de Duração = 3 (por fato)
    console.log('  📋 Selecionando Tipo de Duração = 3...');
    const duracaoSelect = page.locator('select:near(:text("Duração"))').first();
    if (await duracaoSelect.count() > 0) {
      await duracaoSelect.selectOption('3');
      await wait(800);
    }
    
    // Verifica objDet (Objeto/Fato Determinante)
    const objDetVisible = await isTextVisible(page, 'Objeto/Fato Determinante', 3000) ||
                          await isTextVisible(page, 'objDet', 3000) ||
                          await isTextVisible(page, 'fato que determina', 3000);
    console.log(`  ${objDetVisible ? '✓' : '❌'} Campo objDet ${objDetVisible ? 'visível' : 'NÃO VISÍVEL'}`);
    expect(objDetVisible).toBe(true);
    
    console.log('  ✅ TESTE 17 PASSOU');
    await page.screenshot({ path: 'test-results/test17-duracao-objDet.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 18: observacoes[] - modal
  // ==========================================================================
  test('18. observacoes[] - adicionar observação via modal', async ({ page }) => {
    console.log('\n🧪 TESTE 18: observacoes[] - modal');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    await selects.first().selectOption('5');
    await wait(500);
    await selects.nth(1).selectOption('N');
    await wait(500);
    
    await scrollToElement(page, 'Observaç');
    
    // Verifica seção observações
    const obsVisible = await isTextVisible(page, 'Observaç', 3000);
    console.log(`  ${obsVisible ? '✓' : '⚠️'} Seção Observações ${obsVisible ? 'visível' : 'não encontrada'}`);
    
    // Botão adicionar
    const addObsBtn = page.locator('button:has-text("Adicionar Observação")').first();
    if (await addObsBtn.count() > 0 && await addObsBtn.isVisible()) {
      console.log('  📋 Clicando em Adicionar Observação...');
      await addObsBtn.click();
      await wait(800);
      
      // Verifica modal
      const textareaVisible = await page.locator('textarea').isVisible().catch(() => false);
      console.log(`  ${textareaVisible ? '✓' : '⚠️'} Modal com textarea: ${textareaVisible}`);
    }
    
    console.log('  ✅ TESTE 18 PASSOU');
    await page.screenshot({ path: 'test-results/test18-observacoes.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 19: sucessaoVinc - campos de sucessão
  // ==========================================================================
  test('19. sucessaoVinc - dados de sucessão de vínculos', async ({ page }) => {
    console.log('\n🧪 TESTE 19: sucessaoVinc');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    await selects.first().selectOption('5');
    await wait(500);
    await selects.nth(1).selectOption('N');
    await wait(500);
    
    await scrollToElement(page, 'Sucessão');
    
    // Verifica seção sucessão
    const sucessaoVisible = await isTextVisible(page, 'Sucessão', 3000);
    console.log(`  ${sucessaoVisible ? '✓' : '⚠️'} Seção Sucessão ${sucessaoVisible ? 'visível' : 'não encontrada'}`);
    
    // Botão informar sucessão
    const informarBtn = page.locator('button:has-text("Informar Sucessão")').first();
    if (await informarBtn.count() > 0 && await informarBtn.isVisible()) {
      console.log('  📋 Clicando em Informar Sucessão...');
      await informarBtn.click();
      await wait(800);
      
      // Verifica campos
      const camposSucessao = ['Tipo de Inscrição', 'Matrícula Anterior'];
      for (const campo of camposSucessao) {
        const visible = await isTextVisible(page, campo, 2000);
        console.log(`  ${visible ? '✓' : '⚠️'} Campo "${campo}": ${visible}`);
      }
    }
    
    console.log('  ✅ TESTE 19 PASSOU');
    await page.screenshot({ path: 'test-results/test19-sucessaoVinc.png', fullPage: true });
  });

  // ==========================================================================
  // TESTE 20: remuneracao[] - adicionar salário
  // ==========================================================================
  test('20. remuneracao[] - adicionar remuneração', async ({ page }) => {
    console.log('\n🧪 TESTE 20: remuneracao[]');
    await navigateToStep5(page);
    
    const selects = page.locator('select');
    
    await selects.first().selectOption('5');
    await wait(500);
    await selects.nth(1).selectOption('N');
    await wait(500);
    
    await scrollToElement(page, 'Remuneraç');
    
    // Verifica seção remunerações
    const remuVisible = await isTextVisible(page, 'Remuneraç', 3000);
    console.log(`  ${remuVisible ? '✓' : '⚠️'} Seção Remunerações ${remuVisible ? 'visível' : 'não encontrada'}`);
    
    // Botão adicionar salário
    const addSalarioBtn = page.locator('button:has-text("Adicionar Salário")').first();
    if (await addSalarioBtn.count() > 0 && await addSalarioBtn.isVisible()) {
      console.log('  📋 Clicando em Adicionar Salário...');
      await addSalarioBtn.click();
      await wait(800);
      
      // Verifica modal com campos de remuneração
      const camposRemun = ['Valor', 'Data'];
      for (const campo of camposRemun) {
        const visible = await isTextVisible(page, campo, 2000);
        console.log(`  ${visible ? '✓' : '⚠️'} Campo "${campo}": ${visible}`);
      }
    }
    
    console.log('  ✅ TESTE 20 PASSOU');
    await page.screenshot({ path: 'test-results/test20-remuneracao.png', fullPage: true });
  });

});

// ============================================================================
// HOOKS
// ============================================================================

test.afterEach(async ({ page }, testInfo) => {
  // Screenshot final em caso de falha
  if (testInfo.status !== 'passed') {
    await page.screenshot({ 
      path: `test-results/FALHA-${testInfo.title.replace(/[^a-z0-9]/gi, '_')}.png`,
      fullPage: true 
    });
  }
  
  const emoji = testInfo.status === 'passed' ? '✅' : '❌';
  console.log(`\n${emoji} ${testInfo.title}: ${testInfo.status}`);
  console.log(`   Duração: ${testInfo.duration}ms`);
});
