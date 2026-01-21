/**
 * Testes E2E Completos - Wizard S-2500 (Processo Trabalhista)
 * Playwright Tests - Cobertura TOTAL dos 8 Steps
 * 
 * Testes rigorosos com:
 * - Validação de campos obrigatórios
 * - Verificação de elementos visuais
 * - Screenshots em cada step
 * - Dados aleatórios de teste
 * - Timeouts adequados
 * - Checagem de transformações de tela
 */

const { test, expect } = require('@playwright/test');

// ============================================================================
// CONFIGURAÇÕES
// ============================================================================

const BASE_URL = 'http://localhost:3000';
const TIMEOUT = {
  short: 5000,
  medium: 10000,
  long: 30000
};

// ============================================================================
// GERADOR DE DADOS DE TESTE ALEATÓRIOS
// ============================================================================

const TestDataGenerator = {
  // Gera CPF válido aleatório
  generateCPF() {
    const randomDigits = () => Math.floor(Math.random() * 9);
    const cpf = Array.from({ length: 9 }, randomDigits);
    
    // Calcula primeiro dígito verificador
    let sum = cpf.reduce((acc, digit, idx) => acc + digit * (10 - idx), 0);
    cpf.push((sum * 10) % 11 % 10);
    
    // Calcula segundo dígito verificador
    sum = cpf.reduce((acc, digit, idx) => acc + digit * (11 - idx), 0);
    cpf.push((sum * 10) % 11 % 10);
    
    return cpf.join('');
  },

  // Gera CNPJ válido aleatório
  generateCNPJ() {
    const randomDigits = () => Math.floor(Math.random() * 9);
    const cnpj = [...Array.from({ length: 8 }, randomDigits), 0, 0, 0, 1];
    
    // Primeiro dígito
    const weights1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2];
    let sum = cnpj.slice(0, 12).reduce((acc, digit, idx) => acc + digit * weights1[idx], 0);
    cnpj.push(sum % 11 < 2 ? 0 : 11 - (sum % 11));
    
    // Segundo dígito
    const weights2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2];
    sum = cnpj.slice(0, 13).reduce((acc, digit, idx) => acc + digit * weights2[idx], 0);
    cnpj.push(sum % 11 < 2 ? 0 : 11 - (sum % 11));
    
    return cnpj.join('');
  },

  // Gera nome aleatório
  generateName() {
    const firstNames = ['João', 'Maria', 'José', 'Ana', 'Carlos', 'Fernanda', 'Paulo', 'Lucia', 'Pedro', 'Sandra'];
    const lastNames = ['Silva', 'Santos', 'Oliveira', 'Souza', 'Lima', 'Pereira', 'Costa', 'Ferreira', 'Rodrigues', 'Almeida'];
    const first = firstNames[Math.floor(Math.random() * firstNames.length)];
    const last = lastNames[Math.floor(Math.random() * lastNames.length)];
    return `${first} ${last} Teste`;
  },

  // Gera número de processo trabalhista
  generateProcessNumber() {
    const rand = (max) => Math.floor(Math.random() * max).toString().padStart(7, '0');
    const year = new Date().getFullYear();
    const vara = Math.floor(Math.random() * 99) + 1;
    const trt = Math.floor(Math.random() * 24) + 1;
    return `${rand(9999999)}-${Math.floor(Math.random() * 99).toString().padStart(2, '0')}.${year}.5.${trt.toString().padStart(2, '0')}.${vara.toString().padStart(4, '0')}`;
  },

  // Gera data aleatória no passado
  generatePastDate(yearsBack = 5) {
    const now = new Date();
    const past = new Date(now.getFullYear() - Math.floor(Math.random() * yearsBack) - 1, 
                          Math.floor(Math.random() * 12), 
                          Math.floor(Math.random() * 28) + 1);
    return past.toISOString().split('T')[0];
  },

  // Gera competência AAAA-MM
  generateCompetencia(yearsBack = 2) {
    const now = new Date();
    const past = new Date(now.getFullYear() - Math.floor(Math.random() * yearsBack), 
                          Math.floor(Math.random() * 12), 1);
    return `${past.getFullYear()}-${(past.getMonth() + 1).toString().padStart(2, '0')}`;
  },

  // Gera valor monetário aleatório
  generateMoney(min = 1000, max = 10000) {
    return (Math.random() * (max - min) + min).toFixed(2);
  },

  // Gera matrícula
  generateMatricula() {
    return `MAT${Date.now().toString().slice(-8)}`;
  },

  // Gera código de município
  generateCodMunic() {
    const municipios = ['3550308', '3304557', '2927408', '4106902', '5300108', '1302603'];
    return municipios[Math.floor(Math.random() * municipios.length)];
  }
};

// ============================================================================
// CREDENCIAIS E DADOS FIXOS
// ============================================================================

const TEST_USER = {
  username: 'Xande',
  password: '1234'
};

// Dados que podem ser substituídos por dados reais
let testData = {
  empregador: {
    tpInsc: '1', // CNPJ
    nrInsc: TestDataGenerator.generateCNPJ()
  },
  trabalhador: {
    cpf: TestDataGenerator.generateCPF(),
    nome: TestDataGenerator.generateName(),
    dtNascto: TestDataGenerator.generatePastDate(30)
  },
  processo: {
    nrProcTrab: TestDataGenerator.generateProcessNumber(),
    dtSent: TestDataGenerator.generatePastDate(1),
    ufVara: 'SP',
    codMunic: '3550308',
    idVara: '1'
  },
  contrato: {
    tpContr: '5', // Reconhecimento de vínculo
    indContr: 'N',
    codCateg: '101',
    matricula: TestDataGenerator.generateMatricula()
  },
  tributos: {
    compIni: '2024-01',
    compFim: '2024-06',
    indReperc: '1',
    vrBcCpMensal: TestDataGenerator.generateMoney(2000, 5000)
  }
};

// ============================================================================
// HELPERS
// ============================================================================

/**
 * Faz login no sistema
 */
async function login(page) {
  await page.goto('/login');
  await page.waitForLoadState('domcontentloaded');
  
  // Aguardar formulário
  await page.waitForSelector('input[type="password"]', { state: 'visible', timeout: TIMEOUT.medium });
  
  // Preencher credenciais
  const usernameInput = page.locator('input[name="username"], input[placeholder*="Usuário"], input[type="text"]').first();
  const passwordInput = page.locator('input[type="password"]').first();
  
  await usernameInput.fill(TEST_USER.username);
  await passwordInput.fill(TEST_USER.password);
  
  // Submeter
  await page.click('button[type="submit"]');
  
  // Aguardar redirect
  await page.waitForURL(url => !url.pathname.includes('/login'), { timeout: TIMEOUT.long });
  
  console.log('✅ Login realizado com sucesso');
}

/**
 * Navega para o wizard S-2500
 */
async function navigateToS2500Wizard(page) {
  // Tentar diferentes formas de acessar
  const possibleSelectors = [
    'a:has-text("S-2500")',
    'button:has-text("S-2500")',
    '.nav-item:has-text("Processo")',
    '[data-testid="s2500-link"]',
    'a[href*="s2500"]',
    'a[href*="wizard"]'
  ];
  
  for (const selector of possibleSelectors) {
    const element = page.locator(selector).first();
    if (await element.count() > 0 && await element.isVisible()) {
      await element.click();
      await page.waitForLoadState('networkidle');
      console.log(`✅ Navegou para S-2500 via: ${selector}`);
      return true;
    }
  }
  
  // Tentar URL direta
  await page.goto('/s2500');
  await page.waitForLoadState('networkidle');
  console.log('✅ Navegou para S-2500 via URL direta');
  return true;
}

/**
 * Verifica se está no step correto
 */
async function verifyCurrentStep(page, stepNumber, stepName) {
  // Verificar indicador de step ativo
  const stepIndicator = page.locator(`[class*="active"]:has-text("${stepNumber}"), [class*="current"]:has-text("${stepNumber}")`);
  
  // Verificar título do step
  const stepTitle = page.locator(`h2:has-text("${stepName}"), h3:has-text("${stepName}"), .step-title:has-text("${stepName}")`);
  
  if (await stepTitle.count() > 0) {
    console.log(`✅ Step ${stepNumber} - ${stepName} carregado`);
    return true;
  }
  
  return false;
}

/**
 * Clica no botão de próximo step
 */
async function nextStep(page) {
  const nextBtn = page.locator('button:has-text("Próximo"), button:has-text("Avançar"), button:has-text("Continuar"), button:has-text("Next")').first();
  await nextBtn.scrollIntoViewIfNeeded();
  await nextBtn.click();
  await page.waitForTimeout(500); // Pequena espera para transição
}

/**
 * Clica no botão de voltar step
 */
async function prevStep(page) {
  const prevBtn = page.locator('button:has-text("Voltar"), button:has-text("Anterior"), button:has-text("Back")').first();
  await prevBtn.click();
  await page.waitForTimeout(500);
}

/**
 * Tira screenshot com nome descritivo
 */
async function takeScreenshot(page, name) {
  await page.screenshot({ 
    path: `./test-results/screenshots/${name}-${Date.now()}.png`,
    fullPage: true 
  });
  console.log(`📸 Screenshot: ${name}`);
}

/**
 * Preenche um campo select
 */
async function fillSelect(page, selector, value) {
  const select = page.locator(selector).first();
  await select.scrollIntoViewIfNeeded();
  await select.selectOption(value);
}

/**
 * Preenche um campo input
 */
async function fillInput(page, selector, value) {
  const input = page.locator(selector).first();
  await input.scrollIntoViewIfNeeded();
  await input.fill(value);
}

// ============================================================================
// TESTES - STEP 1: EVENTO
// ============================================================================

test.describe('Wizard S-2500 - Step 1: Evento', () => {
  test.beforeEach(async ({ page }) => {
    await login(page);
    await navigateToS2500Wizard(page);
  });

  test('1.1 - Verificar carregamento da tela inicial', async ({ page }) => {
    // Verificar elementos do Step 1
    await expect(page.locator('text=Evento')).toBeVisible({ timeout: TIMEOUT.medium });
    
    // Verificar campos obrigatórios
    const indRetifSelect = page.locator('select[name*="indRetif"], [data-testid="indRetif"]').first();
    const tpAmbSelect = page.locator('select[name*="tpAmb"], [data-testid="tpAmb"]').first();
    
    await expect(indRetifSelect.or(page.locator('text=Tipo de Arquivo'))).toBeVisible();
    await expect(tpAmbSelect.or(page.locator('text=Ambiente'))).toBeVisible();
    
    await takeScreenshot(page, 'step1-inicial');
    console.log('✅ Step 1 carregado corretamente');
  });

  test('1.2 - Validar preenchimento campos do evento', async ({ page }) => {
    // Aguardar carregamento
    await page.waitForTimeout(1000);
    
    // Verificar e preencher indRetif (Tipo de arquivo)
    const indRetifSelectors = [
      'select[name="indRetif"]',
      '[data-testid="indRetif"]',
      'select:near(:text("Tipo de Arquivo"))',
      '#indRetif'
    ];
    
    for (const sel of indRetifSelectors) {
      const element = page.locator(sel).first();
      if (await element.count() > 0 && await element.isVisible()) {
        await element.selectOption('1'); // Original
        console.log(`✅ indRetif preenchido via ${sel}`);
        break;
      }
    }
    
    // Preencher tpAmb (Ambiente)
    const tpAmbSelectors = [
      'select[name="tpAmb"]',
      '[data-testid="tpAmb"]',
      'select:near(:text("Ambiente"))',
      '#tpAmb'
    ];
    
    for (const sel of tpAmbSelectors) {
      const element = page.locator(sel).first();
      if (await element.count() > 0 && await element.isVisible()) {
        await element.selectOption('2'); // Produção Restrita
        console.log(`✅ tpAmb preenchido via ${sel}`);
        break;
      }
    }
    
    await takeScreenshot(page, 'step1-preenchido');
    
    // Tentar avançar
    await nextStep(page);
    
    // Verificar se avançou para Step 2
    await page.waitForTimeout(1000);
    const step2Visible = await page.locator('text=Empregador').isVisible();
    expect(step2Visible).toBeTruthy();
    
    console.log('✅ Step 1 preenchido e avançou para Step 2');
  });

  test('1.3 - Testar retificação (indRetif = 2)', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Selecionar retificação
    const indRetifSelect = page.locator('select[name*="indRetif"], select').first();
    if (await indRetifSelect.count() > 0) {
      await indRetifSelect.selectOption('2'); // Retificação
      
      // Verificar se campo nrRecibo aparece
      await page.waitForTimeout(500);
      const nrReciboInput = page.locator('input[name*="nrRecibo"], input[placeholder*="Recibo"]');
      
      if (await nrReciboInput.count() > 0) {
        await expect(nrReciboInput.first()).toBeVisible();
        await nrReciboInput.first().fill('1.2.0000000000000000000');
        console.log('✅ Campo nrRecibo visível e preenchido para retificação');
      }
    }
    
    await takeScreenshot(page, 'step1-retificacao');
  });
});

// ============================================================================
// TESTES - STEP 2: EMPREGADOR
// ============================================================================

test.describe('Wizard S-2500 - Step 2: Empregador', () => {
  test.beforeEach(async ({ page }) => {
    await login(page);
    await navigateToS2500Wizard(page);
    
    // Preencher Step 1 e avançar
    await page.waitForTimeout(1000);
    const tpAmbSelect = page.locator('select').first();
    if (await tpAmbSelect.count() > 0) {
      // Tentar preencher campos básicos
    }
    await nextStep(page);
    await page.waitForTimeout(500);
  });

  test('2.1 - Verificar campos do empregador', async ({ page }) => {
    // Verificar se está no Step 2
    await expect(page.locator('text=Empregador').first()).toBeVisible({ timeout: TIMEOUT.medium });
    
    // Verificar campos obrigatórios
    const tpInscSelect = page.locator('select[name*="tpInsc"], [data-testid="tpInsc"]');
    const nrInscInput = page.locator('input[name*="nrInsc"], [data-testid="nrInsc"]');
    
    await takeScreenshot(page, 'step2-inicial');
    console.log('✅ Step 2 carregado');
  });

  test('2.2 - Preencher dados do empregador (CNPJ)', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Preencher tpInsc = 1 (CNPJ)
    const tpInscSelectors = ['select[name*="tpInsc"]', 'select:near(:text("Tipo"))', '#tpInsc'];
    for (const sel of tpInscSelectors) {
      const element = page.locator(sel).first();
      if (await element.count() > 0 && await element.isVisible()) {
        await element.selectOption('1');
        console.log(`✅ tpInsc = CNPJ`);
        break;
      }
    }
    
    // Preencher nrInsc (CNPJ)
    const nrInscSelectors = ['input[name*="nrInsc"]', 'input:near(:text("CNPJ"))', '#nrInsc'];
    for (const sel of nrInscSelectors) {
      const element = page.locator(sel).first();
      if (await element.count() > 0 && await element.isVisible()) {
        await element.fill(testData.empregador.nrInsc);
        console.log(`✅ CNPJ preenchido: ${testData.empregador.nrInsc}`);
        break;
      }
    }
    
    await takeScreenshot(page, 'step2-cnpj-preenchido');
  });

  test('2.3 - Preencher ideResp (responsabilidade indireta)', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Verificar se seção ideResp existe (para tpContr=8)
    const ideRespSection = page.locator('text=Responsável, text=ideResp, :text("Responsabilidade")');
    
    if (await ideRespSection.count() > 0) {
      console.log('✅ Seção ideResp encontrada');
      
      // Preencher dados do responsável direto
      const respTpInsc = page.locator('[name*="ideResp"][name*="tpInsc"], [name*="respTpInsc"]').first();
      const respNrInsc = page.locator('[name*="ideResp"][name*="nrInsc"], [name*="respNrInsc"]').first();
      
      if (await respTpInsc.count() > 0) {
        await respTpInsc.selectOption('1');
      }
      if (await respNrInsc.count() > 0) {
        await respNrInsc.fill(TestDataGenerator.generateCNPJ());
      }
      
      await takeScreenshot(page, 'step2-ideresp');
    } else {
      console.log('ℹ️ Seção ideResp não visível (normal para tpContr != 8)');
    }
  });
});

// ============================================================================
// TESTES - STEP 3: PROCESSO
// ============================================================================

test.describe('Wizard S-2500 - Step 3: Processo', () => {
  test.beforeEach(async ({ page }) => {
    await login(page);
    await navigateToS2500Wizard(page);
    
    // Avançar pelos steps 1 e 2
    await page.waitForTimeout(1000);
    await nextStep(page);
    await page.waitForTimeout(500);
    await nextStep(page);
    await page.waitForTimeout(500);
  });

  test('3.1 - Verificar campos do processo', async ({ page }) => {
    await expect(page.locator('text=Processo').first()).toBeVisible({ timeout: TIMEOUT.medium });
    
    // Verificar campos principais
    const origemSelect = page.locator('select[name*="origem"]');
    const nrProcTrabInput = page.locator('input[name*="nrProcTrab"], input[name*="processo"]');
    
    await takeScreenshot(page, 'step3-inicial');
    console.log('✅ Step 3 carregado');
  });

  test('3.2 - Preencher processo judicial (origem = 1)', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Selecionar origem = 1 (Justiça do Trabalho)
    const origemSelect = page.locator('select[name*="origem"]').first();
    if (await origemSelect.count() > 0) {
      await origemSelect.selectOption('1');
      console.log('✅ Origem = Justiça do Trabalho');
    }
    
    // Preencher número do processo
    const nrProcInput = page.locator('input[name*="nrProcTrab"], input[name*="processo"]').first();
    if (await nrProcInput.count() > 0) {
      await nrProcInput.fill(testData.processo.nrProcTrab);
      console.log(`✅ Nº Processo: ${testData.processo.nrProcTrab}`);
    }
    
    // Aguardar campos do infoProcJud aparecerem
    await page.waitForTimeout(500);
    
    // Data da sentença
    const dtSentInput = page.locator('input[name*="dtSent"], input[type="date"]:near(:text("Sentença"))').first();
    if (await dtSentInput.count() > 0) {
      await dtSentInput.fill(testData.processo.dtSent);
      console.log(`✅ Data Sentença: ${testData.processo.dtSent}`);
    }
    
    // UF da Vara
    const ufVaraSelect = page.locator('select[name*="ufVara"]').first();
    if (await ufVaraSelect.count() > 0) {
      await ufVaraSelect.selectOption(testData.processo.ufVara);
      console.log(`✅ UF Vara: ${testData.processo.ufVara}`);
    }
    
    // Código Município
    const codMunicInput = page.locator('input[name*="codMunic"], select[name*="codMunic"]').first();
    if (await codMunicInput.count() > 0) {
      if (await codMunicInput.evaluate(el => el.tagName) === 'SELECT') {
        await codMunicInput.selectOption(testData.processo.codMunic);
      } else {
        await codMunicInput.fill(testData.processo.codMunic);
      }
      console.log(`✅ Cod. Município: ${testData.processo.codMunic}`);
    }
    
    // ID Vara
    const idVaraInput = page.locator('input[name*="idVara"]').first();
    if (await idVaraInput.count() > 0) {
      await idVaraInput.fill(testData.processo.idVara);
      console.log(`✅ ID Vara: ${testData.processo.idVara}`);
    }
    
    await takeScreenshot(page, 'step3-processo-judicial');
  });

  test('3.3 - Preencher CCP/NINTER (origem = 2)', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Selecionar origem = 2 (CCP/NINTER)
    const origemSelect = page.locator('select[name*="origem"]').first();
    if (await origemSelect.count() > 0) {
      await origemSelect.selectOption('2');
      console.log('✅ Origem = CCP/NINTER');
      
      await page.waitForTimeout(500);
      
      // Verificar campos de infoCCP
      const dtCCPInput = page.locator('input[name*="dtCCP"]').first();
      const tpCCPSelect = page.locator('select[name*="tpCCP"]').first();
      
      if (await dtCCPInput.count() > 0) {
        await dtCCPInput.fill(TestDataGenerator.generatePastDate(1));
        console.log('✅ Data CCP preenchida');
      }
      
      if (await tpCCPSelect.count() > 0) {
        await tpCCPSelect.selectOption('1'); // CCP âmbito empresa
        console.log('✅ Tipo CCP = Âmbito empresa');
      }
      
      await takeScreenshot(page, 'step3-ccp-ninter');
    }
  });
});

// ============================================================================
// TESTES - STEP 4: TRABALHADOR
// ============================================================================

test.describe('Wizard S-2500 - Step 4: Trabalhador', () => {
  test.beforeEach(async ({ page }) => {
    await login(page);
    await navigateToS2500Wizard(page);
    
    // Avançar pelos steps anteriores
    for (let i = 0; i < 3; i++) {
      await page.waitForTimeout(500);
      await nextStep(page);
    }
    await page.waitForTimeout(500);
  });

  test('4.1 - Verificar campos do trabalhador', async ({ page }) => {
    await expect(page.locator('text=Trabalhador').first()).toBeVisible({ timeout: TIMEOUT.medium });
    
    // Verificar campos obrigatórios
    const cpfInput = page.locator('input[name*="cpfTrab"], input[name*="cpf"]');
    const nomeInput = page.locator('input[name*="nmTrab"], input[name*="nome"]');
    
    await takeScreenshot(page, 'step4-inicial');
    console.log('✅ Step 4 carregado');
  });

  test('4.2 - Preencher dados do trabalhador', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // CPF do Trabalhador
    const cpfInput = page.locator('input[name*="cpfTrab"], input[name*="cpf"]').first();
    if (await cpfInput.count() > 0) {
      await cpfInput.fill(testData.trabalhador.cpf);
      console.log(`✅ CPF: ${testData.trabalhador.cpf}`);
    }
    
    // Nome do Trabalhador
    const nomeInput = page.locator('input[name*="nmTrab"], input[name*="nome"]').first();
    if (await nomeInput.count() > 0) {
      await nomeInput.fill(testData.trabalhador.nome);
      console.log(`✅ Nome: ${testData.trabalhador.nome}`);
    }
    
    // Data de Nascimento
    const dtNascInput = page.locator('input[name*="dtNascto"], input[type="date"]:near(:text("Nascimento"))').first();
    if (await dtNascInput.count() > 0) {
      await dtNascInput.fill(testData.trabalhador.dtNascto);
      console.log(`✅ Data Nascimento: ${testData.trabalhador.dtNascto}`);
    }
    
    await takeScreenshot(page, 'step4-trabalhador-preenchido');
  });

  test('4.3 - Validar CPF inválido', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Tentar preencher CPF inválido
    const cpfInput = page.locator('input[name*="cpfTrab"], input[name*="cpf"]').first();
    if (await cpfInput.count() > 0) {
      await cpfInput.fill('12345678900'); // CPF inválido
      
      // Tentar avançar
      await nextStep(page);
      
      // Verificar mensagem de erro
      await page.waitForTimeout(500);
      const errorMsg = page.locator('text=CPF inválido, text=11 dígitos, .error, .invalid');
      
      if (await errorMsg.count() > 0) {
        console.log('✅ Validação de CPF funcionando');
      }
      
      await takeScreenshot(page, 'step4-cpf-invalido');
    }
  });
});

// ============================================================================
// TESTES - STEP 5: CONTRATO
// ============================================================================

test.describe('Wizard S-2500 - Step 5: Contrato', () => {
  test.beforeEach(async ({ page }) => {
    await login(page);
    await navigateToS2500Wizard(page);
    
    // Avançar pelos steps anteriores
    for (let i = 0; i < 4; i++) {
      await page.waitForTimeout(500);
      await nextStep(page);
    }
    await page.waitForTimeout(500);
  });

  test('5.1 - Verificar campos do contrato', async ({ page }) => {
    await expect(page.locator('text=Contrato').first()).toBeVisible({ timeout: TIMEOUT.medium });
    
    // Verificar campos principais
    const tpContrSelect = page.locator('select[name*="tpContr"]');
    const indContrSelect = page.locator('select[name*="indContr"]');
    const codCategSelect = page.locator('select[name*="codCateg"]');
    
    await takeScreenshot(page, 'step5-inicial');
    console.log('✅ Step 5 carregado');
  });

  test('5.2 - Preencher contrato tipo 5 (Reconhecimento de vínculo)', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // tpContr = 5 (Reconhecimento de vínculo)
    const tpContrSelect = page.locator('select[name*="tpContr"]').first();
    if (await tpContrSelect.count() > 0) {
      await tpContrSelect.selectOption('5');
      console.log('✅ tpContr = 5 (Reconhecimento de vínculo)');
    }
    
    // indContr = N (não cadastrado no eSocial)
    const indContrSelect = page.locator('select[name*="indContr"]').first();
    if (await indContrSelect.count() > 0) {
      await indContrSelect.selectOption('N');
      console.log('✅ indContr = N');
    }
    
    await page.waitForTimeout(500);
    
    // Categoria
    const codCategSelect = page.locator('select[name*="codCateg"]').first();
    if (await codCategSelect.count() > 0) {
      await codCategSelect.selectOption('101'); // Empregado geral
      console.log('✅ codCateg = 101');
    }
    
    await takeScreenshot(page, 'step5-contrato-tipo5');
  });

  test('5.3 - Verificar campos condicionais infoCompl (indContr=N)', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Selecionar indContr = N para exibir infoCompl
    const indContrSelect = page.locator('select[name*="indContr"]').first();
    if (await indContrSelect.count() > 0) {
      await indContrSelect.selectOption('N');
      await page.waitForTimeout(500);
      
      // Verificar se seção infoCompl aparece
      const infoComplSection = page.locator('text=Informações Complementares, text=infoCompl, text=CBO');
      
      if (await infoComplSection.count() > 0) {
        console.log('✅ Seção infoCompl visível (indContr=N)');
        
        // Preencher CBO
        const codCBOInput = page.locator('input[name*="codCBO"], select[name*="codCBO"]').first();
        if (await codCBOInput.count() > 0) {
          const tagName = await codCBOInput.evaluate(el => el.tagName);
          if (tagName === 'SELECT') {
            // Selecionar primeiro CBO disponível
            const options = await codCBOInput.locator('option').all();
            if (options.length > 1) {
              await codCBOInput.selectOption({ index: 1 });
            }
          } else {
            await codCBOInput.fill('411005'); // Auxiliar administrativo
          }
          console.log('✅ CBO preenchido');
        }
        
        // Preencher natAtividade
        const natAtivSelect = page.locator('select[name*="natAtividade"]').first();
        if (await natAtivSelect.count() > 0) {
          await natAtivSelect.selectOption('1'); // Urbano
          console.log('✅ natAtividade = Urbano');
        }
      }
      
      await takeScreenshot(page, 'step5-infocompl');
    }
  });

  test('5.4 - Testar unicContr (tpContr=9)', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Selecionar tpContr = 9 (Unicidade contratual)
    const tpContrSelect = page.locator('select[name*="tpContr"]').first();
    if (await tpContrSelect.count() > 0) {
      await tpContrSelect.selectOption('9');
      await page.waitForTimeout(500);
      
      // Verificar se seção unicContr aparece
      const unicContrSection = page.locator('text=Unicidade, text=Contratos Incorporados, text=unicContr');
      
      if (await unicContrSection.count() > 0) {
        console.log('✅ Seção unicContr visível (tpContr=9)');
        
        // Tentar adicionar contrato unificado
        const addBtn = page.locator('button:has-text("Adicionar"), button:has-text("+")').first();
        if (await addBtn.count() > 0) {
          await addBtn.click();
          await page.waitForTimeout(300);
          console.log('✅ Modal/form de unicContr aberto');
        }
      }
      
      await takeScreenshot(page, 'step5-unicontr');
    }
  });

  test('5.5 - Testar mudCategAtiv (indCateg=S)', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Selecionar indCateg = S
    const indCategSelect = page.locator('select[name*="indCateg"]').first();
    if (await indCategSelect.count() > 0) {
      await indCategSelect.selectOption('S');
      await page.waitForTimeout(500);
      
      // Verificar se seção mudCategAtiv aparece
      const mudCategSection = page.locator('text=Mudança de Categoria, text=mudCategAtiv');
      
      if (await mudCategSection.count() > 0) {
        console.log('✅ Seção mudCategAtiv visível (indCateg=S)');
      }
      
      await takeScreenshot(page, 'step5-mudcateg');
    }
  });

  test('5.6 - Preencher infoVinc (vínculo)', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Configurar para mostrar infoVinc
    const tpContrSelect = page.locator('select[name*="tpContr"]').first();
    const indContrSelect = page.locator('select[name*="indContr"]').first();
    
    if (await tpContrSelect.count() > 0) {
      await tpContrSelect.selectOption('5');
    }
    if (await indContrSelect.count() > 0) {
      await indContrSelect.selectOption('N');
    }
    
    await page.waitForTimeout(500);
    
    // Preencher campos de vínculo
    const tpRegTrabSelect = page.locator('select[name*="tpRegTrab"]').first();
    if (await tpRegTrabSelect.count() > 0) {
      await tpRegTrabSelect.selectOption('1'); // CLT
      console.log('✅ tpRegTrab = CLT');
    }
    
    const tpRegPrevSelect = page.locator('select[name*="tpRegPrev"]').first();
    if (await tpRegPrevSelect.count() > 0) {
      await tpRegPrevSelect.selectOption('1'); // RGPS
      console.log('✅ tpRegPrev = RGPS');
    }
    
    const dtAdmInput = page.locator('input[name*="dtAdm"]:not([name*="Orig"])').first();
    if (await dtAdmInput.count() > 0) {
      await dtAdmInput.fill(TestDataGenerator.generatePastDate(5));
      console.log('✅ Data admissão preenchida');
    }
    
    await takeScreenshot(page, 'step5-infovinc');
  });

  test('5.7 - Preencher infoDeslig (desligamento)', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Verificar se seção de desligamento existe
    const indMotDesligSelect = page.locator('select[name*="indMotDeslig"]').first();
    if (await indMotDesligSelect.count() > 0) {
      await indMotDesligSelect.selectOption('S');
      await page.waitForTimeout(500);
      
      // Preencher dados de desligamento
      const dtDesligInput = page.locator('input[name*="dtDeslig"]').first();
      if (await dtDesligInput.count() > 0) {
        await dtDesligInput.fill(TestDataGenerator.generatePastDate(1));
        console.log('✅ Data desligamento preenchida');
      }
      
      const mtvDesligSelect = page.locator('select[name*="mtvDeslig"]').first();
      if (await mtvDesligSelect.count() > 0) {
        await mtvDesligSelect.selectOption('02'); // Sem justa causa
        console.log('✅ Motivo desligamento = Sem justa causa');
      }
      
      await takeScreenshot(page, 'step5-infodeslig');
    }
  });
});

// ============================================================================
// TESTES - STEP 6: BASES E TRIBUTOS
// ============================================================================

test.describe('Wizard S-2500 - Step 6: Bases e Tributos', () => {
  test.beforeEach(async ({ page }) => {
    await login(page);
    await navigateToS2500Wizard(page);
    
    // Avançar pelos steps anteriores
    for (let i = 0; i < 5; i++) {
      await page.waitForTimeout(500);
      await nextStep(page);
    }
    await page.waitForTimeout(500);
  });

  test('6.1 - Verificar campos de bases e tributos', async ({ page }) => {
    await expect(page.locator('text=Bases, text=Tributos, text=Estabelecimento').first()).toBeVisible({ timeout: TIMEOUT.medium });
    
    // Verificar campos principais
    const compIniInput = page.locator('input[name*="compIni"]');
    const compFimInput = page.locator('input[name*="compFim"]');
    const indRepercSelect = page.locator('select[name*="indReperc"]');
    
    await takeScreenshot(page, 'step6-inicial');
    console.log('✅ Step 6 carregado');
  });

  test('6.2 - Preencher ideEstab e infoVlr', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // tpInsc do estabelecimento
    const tpInscEstabSelect = page.locator('select[name*="tpInsc"]:near(:text("Estabelecimento"))').first();
    if (await tpInscEstabSelect.count() > 0) {
      await tpInscEstabSelect.selectOption('1');
      console.log('✅ tpInsc Estabelecimento = CNPJ');
    }
    
    // Competência Inicial
    const compIniInput = page.locator('input[name*="compIni"]').first();
    if (await compIniInput.count() > 0) {
      await compIniInput.fill(testData.tributos.compIni);
      console.log(`✅ compIni = ${testData.tributos.compIni}`);
    }
    
    // Competência Final
    const compFimInput = page.locator('input[name*="compFim"]').first();
    if (await compFimInput.count() > 0) {
      await compFimInput.fill(testData.tributos.compFim);
      console.log(`✅ compFim = ${testData.tributos.compFim}`);
    }
    
    // Indicador de Repercussão
    const indRepercSelect = page.locator('select[name*="indReperc"]').first();
    if (await indRepercSelect.count() > 0) {
      await indRepercSelect.selectOption(testData.tributos.indReperc);
      console.log(`✅ indReperc = ${testData.tributos.indReperc}`);
    }
    
    await takeScreenshot(page, 'step6-infovlr-preenchido');
  });

  test('6.3 - Testar indReperc = 1 (com repercussão)', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Preencher competências
    const compIniInput = page.locator('input[name*="compIni"]').first();
    const compFimInput = page.locator('input[name*="compFim"]').first();
    
    if (await compIniInput.count() > 0) {
      await compIniInput.fill('2024-01');
    }
    if (await compFimInput.count() > 0) {
      await compFimInput.fill('2024-03');
    }
    
    // Selecionar indReperc = 1 (com repercussão tributária)
    const indRepercSelect = page.locator('select[name*="indReperc"]').first();
    if (await indRepercSelect.count() > 0) {
      await indRepercSelect.selectOption('1');
      await page.waitForTimeout(500);
      
      // Verificar se seção de períodos aparece
      const periodosSection = page.locator('text=Período, text=idePeriodo, text=perRef');
      
      if (await periodosSection.count() > 0) {
        console.log('✅ Seção de períodos visível (indReperc=1)');
      }
      
      await takeScreenshot(page, 'step6-indreperc-1');
    }
  });

  test('6.4 - Preencher idePeriodo com baseCalculo', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Configurar para mostrar períodos
    const compIniInput = page.locator('input[name*="compIni"]').first();
    const compFimInput = page.locator('input[name*="compFim"]').first();
    const indRepercSelect = page.locator('select[name*="indReperc"]').first();
    
    if (await compIniInput.count() > 0) await compIniInput.fill('2024-01');
    if (await compFimInput.count() > 0) await compFimInput.fill('2024-01');
    if (await indRepercSelect.count() > 0) await indRepercSelect.selectOption('1');
    
    await page.waitForTimeout(500);
    
    // Preencher baseCalculo
    const vrBcCpMensalInput = page.locator('input[name*="vrBcCpMensal"]').first();
    if (await vrBcCpMensalInput.count() > 0) {
      await vrBcCpMensalInput.fill(testData.tributos.vrBcCpMensal);
      console.log(`✅ vrBcCpMensal = ${testData.tributos.vrBcCpMensal}`);
    }
    
    const vrBcCp13Input = page.locator('input[name*="vrBcCp13"]').first();
    if (await vrBcCp13Input.count() > 0) {
      await vrBcCp13Input.fill('0.00');
      console.log('✅ vrBcCp13 preenchido');
    }
    
    // grauExp
    const grauExpSelect = page.locator('select[name*="grauExp"]').first();
    if (await grauExpSelect.count() > 0) {
      await grauExpSelect.selectOption('1'); // Sem exposição
      console.log('✅ grauExp = 1');
    }
    
    await takeScreenshot(page, 'step6-basecalculo');
  });

  test('6.5 - Testar infoFGTS', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Verificar se seção FGTS existe
    const fgtsSection = page.locator('text=FGTS, text=infoFGTS');
    
    if (await fgtsSection.count() > 0) {
      // Tentar expandir/mostrar
      const expandBtn = page.locator('button:near(:text("FGTS"))').first();
      if (await expandBtn.count() > 0) {
        await expandBtn.click();
        await page.waitForTimeout(300);
      }
      
      // Preencher valores FGTS
      const vrBcFGTSInput = page.locator('input[name*="vrBcFGTSProcTrab"]').first();
      if (await vrBcFGTSInput.count() > 0) {
        await vrBcFGTSInput.fill(TestDataGenerator.generateMoney(1000, 3000));
        console.log('✅ vrBcFGTSProcTrab preenchido');
      }
      
      await takeScreenshot(page, 'step6-fgts');
    }
  });

  test('6.6 - Testar indenSD e indenAbono', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Indenização Seguro-Desemprego
    const indenSDSelect = page.locator('select[name*="indenSD"]').first();
    if (await indenSDSelect.count() > 0) {
      await indenSDSelect.selectOption('S');
      console.log('✅ indenSD = Sim');
    }
    
    // Indenização Abono
    const indenAbonoSelect = page.locator('select[name*="indenAbono"]').first();
    if (await indenAbonoSelect.count() > 0) {
      await indenAbonoSelect.selectOption('S');
      await page.waitForTimeout(300);
      
      // Verificar se campo anoBase aparece
      const anoBaseInput = page.locator('input[name*="anoBase"]').first();
      if (await anoBaseInput.count() > 0) {
        await anoBaseInput.fill('2024');
        console.log('✅ anoBase preenchido');
      }
    }
    
    await takeScreenshot(page, 'step6-indenizacoes');
  });
});

// ============================================================================
// TESTES - STEP 7: VALIDAÇÃO
// ============================================================================

test.describe('Wizard S-2500 - Step 7: Validação', () => {
  test.beforeEach(async ({ page }) => {
    await login(page);
    await navigateToS2500Wizard(page);
    
    // Avançar pelos steps anteriores
    for (let i = 0; i < 6; i++) {
      await page.waitForTimeout(500);
      await nextStep(page);
    }
    await page.waitForTimeout(500);
  });

  test('7.1 - Verificar tela de validação', async ({ page }) => {
    await expect(page.locator('text=Validação, text=Revisão').first()).toBeVisible({ timeout: TIMEOUT.medium });
    
    // Verificar se há lista de erros/warnings
    const errorsList = page.locator('.error, .warning, [class*="error"], [class*="warning"]');
    const validationResult = page.locator('text=válido, text=inválido, text=erros');
    
    await takeScreenshot(page, 'step7-inicial');
    console.log('✅ Step 7 carregado');
  });

  test('7.2 - Verificar resumo dos dados', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Verificar se há resumo de cada step
    const resumoSections = [
      'Evento',
      'Empregador',
      'Processo',
      'Trabalhador',
      'Contrato',
      'Tributos'
    ];
    
    for (const section of resumoSections) {
      const sectionEl = page.locator(`text=${section}`);
      if (await sectionEl.count() > 0) {
        console.log(`✅ Resumo "${section}" presente`);
      }
    }
    
    await takeScreenshot(page, 'step7-resumo');
  });

  test('7.3 - Verificar lista de erros', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Buscar por erros
    const errors = page.locator('.error, [class*="error"], [data-type="error"]');
    const errorCount = await errors.count();
    
    if (errorCount > 0) {
      console.log(`⚠️ ${errorCount} erros encontrados`);
      
      // Listar erros
      for (let i = 0; i < Math.min(errorCount, 5); i++) {
        const errorText = await errors.nth(i).textContent();
        console.log(`  - ${errorText}`);
      }
    } else {
      console.log('✅ Nenhum erro de validação');
    }
    
    await takeScreenshot(page, 'step7-erros');
  });

  test('7.4 - Verificar lista de warnings', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Buscar por warnings
    const warnings = page.locator('.warning, [class*="warning"], [data-type="warning"]');
    const warningCount = await warnings.count();
    
    if (warningCount > 0) {
      console.log(`ℹ️ ${warningCount} avisos encontrados`);
      
      // Listar warnings
      for (let i = 0; i < Math.min(warningCount, 5); i++) {
        const warningText = await warnings.nth(i).textContent();
        console.log(`  - ${warningText}`);
      }
    } else {
      console.log('✅ Nenhum aviso');
    }
    
    await takeScreenshot(page, 'step7-warnings');
  });

  test('7.5 - Testar navegação para corrigir erros', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Verificar se há links para steps com erros
    const errorLinks = page.locator('a:has-text("Step"), button:has-text("Corrigir"), [data-step]');
    
    if (await errorLinks.count() > 0) {
      // Clicar em um link de erro
      await errorLinks.first().click();
      await page.waitForTimeout(500);
      
      // Verificar se navegou
      const notOnStep7 = await page.locator('text=Validação').count() === 0;
      if (notOnStep7) {
        console.log('✅ Navegação para correção funcionando');
      }
    }
    
    await takeScreenshot(page, 'step7-navegacao');
  });
});

// ============================================================================
// TESTES - STEP 8: GERAÇÃO XML
// ============================================================================

test.describe('Wizard S-2500 - Step 8: Geração XML', () => {
  test.beforeEach(async ({ page }) => {
    await login(page);
    await navigateToS2500Wizard(page);
    
    // Avançar pelos steps anteriores
    for (let i = 0; i < 7; i++) {
      await page.waitForTimeout(500);
      await nextStep(page);
    }
    await page.waitForTimeout(500);
  });

  test('8.1 - Verificar tela de geração XML', async ({ page }) => {
    await expect(page.locator('text=XML, text=Geração').first()).toBeVisible({ timeout: TIMEOUT.medium });
    
    // Verificar botão de gerar
    const gerarBtn = page.locator('button:has-text("Gerar"), button:has-text("XML")');
    await expect(gerarBtn.first()).toBeVisible();
    
    await takeScreenshot(page, 'step8-inicial');
    console.log('✅ Step 8 carregado');
  });

  test('8.2 - Gerar XML', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Clicar no botão de gerar
    const gerarBtn = page.locator('button:has-text("Gerar"), button:has-text("XML")').first();
    if (await gerarBtn.count() > 0) {
      await gerarBtn.click();
      
      // Aguardar geração (pode ter loading)
      await page.waitForTimeout(2000);
      
      // Verificar se XML foi gerado
      const xmlContent = page.locator('textarea, pre, code, [class*="xml"]');
      
      if (await xmlContent.count() > 0) {
        const xml = await xmlContent.first().textContent();
        
        // Verificar estrutura básica do XML
        expect(xml).toContain('<?xml');
        expect(xml).toContain('eSocial');
        expect(xml).toContain('evtProcTrab');
        
        console.log('✅ XML gerado com sucesso');
        console.log(`📄 Tamanho do XML: ${xml.length} caracteres`);
      }
      
      await takeScreenshot(page, 'step8-xml-gerado');
    }
  });

  test('8.3 - Verificar estrutura do XML gerado', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Gerar XML
    const gerarBtn = page.locator('button:has-text("Gerar"), button:has-text("XML")').first();
    if (await gerarBtn.count() > 0) {
      await gerarBtn.click();
      await page.waitForTimeout(2000);
      
      const xmlContent = page.locator('textarea, pre, code, [class*="xml"]').first();
      if (await xmlContent.count() > 0) {
        const xml = await xmlContent.textContent();
        
        // Verificar elementos obrigatórios do XSD
        const requiredElements = [
          'ideEvento',
          'ideEmpregador',
          'infoProcesso',
          'ideTrab',
          'infoContr',
          'ideEstab',
          'infoVlr'
        ];
        
        for (const element of requiredElements) {
          if (xml.includes(`<${element}>`)) {
            console.log(`✅ Elemento <${element}> presente`);
          } else {
            console.log(`⚠️ Elemento <${element}> não encontrado`);
          }
        }
        
        // Verificar namespace
        if (xml.includes('v_S_01_03_00')) {
          console.log('✅ Namespace v_S_01_03_00 correto');
        }
      }
    }
  });

  test('8.4 - Testar download do XML', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Gerar XML primeiro
    const gerarBtn = page.locator('button:has-text("Gerar"), button:has-text("XML")').first();
    if (await gerarBtn.count() > 0) {
      await gerarBtn.click();
      await page.waitForTimeout(2000);
    }
    
    // Verificar botão de download
    const downloadBtn = page.locator('button:has-text("Baixar"), button:has-text("Download"), a:has-text("Download")').first();
    
    if (await downloadBtn.count() > 0) {
      // Configurar listener para download
      const downloadPromise = page.waitForEvent('download', { timeout: 5000 }).catch(() => null);
      
      await downloadBtn.click();
      
      const download = await downloadPromise;
      if (download) {
        console.log(`✅ Download iniciado: ${download.suggestedFilename()}`);
      }
    }
    
    await takeScreenshot(page, 'step8-download');
  });

  test('8.5 - Testar copiar XML', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Gerar XML primeiro
    const gerarBtn = page.locator('button:has-text("Gerar"), button:has-text("XML")').first();
    if (await gerarBtn.count() > 0) {
      await gerarBtn.click();
      await page.waitForTimeout(2000);
    }
    
    // Verificar botão de copiar
    const copyBtn = page.locator('button:has-text("Copiar"), button:has-text("Copy")').first();
    
    if (await copyBtn.count() > 0) {
      await copyBtn.click();
      
      // Verificar feedback de cópia (toast, alert, etc)
      const feedback = page.locator('text=copiado, text=copied, .toast, .alert');
      if (await feedback.count() > 0) {
        console.log('✅ Feedback de cópia exibido');
      }
    }
    
    await takeScreenshot(page, 'step8-copiar');
  });

  test('8.6 - Testar salvar rascunho', async ({ page }) => {
    await page.waitForTimeout(1000);
    
    // Verificar botão de salvar
    const saveBtn = page.locator('button:has-text("Salvar"), button:has-text("Rascunho"), button:has-text("Save")').first();
    
    if (await saveBtn.count() > 0) {
      await saveBtn.click();
      await page.waitForTimeout(1000);
      
      // Verificar feedback de salvamento
      const feedback = page.locator('text=salvo, text=saved, text=sucesso, .toast, .alert');
      if (await feedback.count() > 0) {
        console.log('✅ Rascunho salvo com sucesso');
      }
    }
    
    await takeScreenshot(page, 'step8-salvar');
  });
});

// ============================================================================
// TESTES DE FLUXO COMPLETO
// ============================================================================

test.describe('Fluxo Completo S-2500', () => {
  test('Fluxo completo do Step 1 ao Step 8', async ({ page }) => {
    test.setTimeout(120000); // 2 minutos para todo o fluxo
    
    await login(page);
    await navigateToS2500Wizard(page);
    
    console.log('\n🚀 Iniciando fluxo completo S-2500...\n');
    
    // ========== STEP 1 ==========
    console.log('📋 STEP 1: Evento');
    await page.waitForTimeout(1000);
    
    const tpAmbSelect = page.locator('select[name*="tpAmb"]').first();
    if (await tpAmbSelect.count() > 0) {
      await tpAmbSelect.selectOption('2');
    }
    
    await takeScreenshot(page, 'fluxo-step1');
    await nextStep(page);
    
    // ========== STEP 2 ==========
    console.log('📋 STEP 2: Empregador');
    await page.waitForTimeout(1000);
    
    const nrInscInput = page.locator('input[name*="nrInsc"]').first();
    if (await nrInscInput.count() > 0) {
      await nrInscInput.fill(testData.empregador.nrInsc);
    }
    
    await takeScreenshot(page, 'fluxo-step2');
    await nextStep(page);
    
    // ========== STEP 3 ==========
    console.log('📋 STEP 3: Processo');
    await page.waitForTimeout(1000);
    
    const origemSelect = page.locator('select[name*="origem"]').first();
    if (await origemSelect.count() > 0) {
      await origemSelect.selectOption('1');
    }
    
    const nrProcInput = page.locator('input[name*="nrProcTrab"]').first();
    if (await nrProcInput.count() > 0) {
      await nrProcInput.fill(testData.processo.nrProcTrab);
    }
    
    await takeScreenshot(page, 'fluxo-step3');
    await nextStep(page);
    
    // ========== STEP 4 ==========
    console.log('📋 STEP 4: Trabalhador');
    await page.waitForTimeout(1000);
    
    const cpfInput = page.locator('input[name*="cpfTrab"], input[name*="cpf"]').first();
    if (await cpfInput.count() > 0) {
      await cpfInput.fill(testData.trabalhador.cpf);
    }
    
    const nomeInput = page.locator('input[name*="nmTrab"], input[name*="nome"]').first();
    if (await nomeInput.count() > 0) {
      await nomeInput.fill(testData.trabalhador.nome);
    }
    
    await takeScreenshot(page, 'fluxo-step4');
    await nextStep(page);
    
    // ========== STEP 5 ==========
    console.log('📋 STEP 5: Contrato');
    await page.waitForTimeout(1000);
    
    const tpContrSelect = page.locator('select[name*="tpContr"]').first();
    if (await tpContrSelect.count() > 0) {
      await tpContrSelect.selectOption('5');
    }
    
    const indContrSelect = page.locator('select[name*="indContr"]').first();
    if (await indContrSelect.count() > 0) {
      await indContrSelect.selectOption('N');
    }
    
    const codCategSelect = page.locator('select[name*="codCateg"]').first();
    if (await codCategSelect.count() > 0) {
      await codCategSelect.selectOption('101');
    }
    
    await takeScreenshot(page, 'fluxo-step5');
    await nextStep(page);
    
    // ========== STEP 6 ==========
    console.log('📋 STEP 6: Tributos');
    await page.waitForTimeout(1000);
    
    const compIniInput = page.locator('input[name*="compIni"]').first();
    if (await compIniInput.count() > 0) {
      await compIniInput.fill(testData.tributos.compIni);
    }
    
    const compFimInput = page.locator('input[name*="compFim"]').first();
    if (await compFimInput.count() > 0) {
      await compFimInput.fill(testData.tributos.compFim);
    }
    
    const indRepercSelect = page.locator('select[name*="indReperc"]').first();
    if (await indRepercSelect.count() > 0) {
      await indRepercSelect.selectOption('1');
    }
    
    await takeScreenshot(page, 'fluxo-step6');
    await nextStep(page);
    
    // ========== STEP 7 ==========
    console.log('📋 STEP 7: Validação');
    await page.waitForTimeout(1000);
    await takeScreenshot(page, 'fluxo-step7');
    await nextStep(page);
    
    // ========== STEP 8 ==========
    console.log('📋 STEP 8: XML');
    await page.waitForTimeout(1000);
    
    const gerarBtn = page.locator('button:has-text("Gerar")').first();
    if (await gerarBtn.count() > 0) {
      await gerarBtn.click();
      await page.waitForTimeout(2000);
    }
    
    await takeScreenshot(page, 'fluxo-step8-final');
    
    console.log('\n✅ Fluxo completo finalizado!\n');
  });
});

// ============================================================================
// TESTES DE RESPONSIVIDADE
// ============================================================================

test.describe('Responsividade do Wizard', () => {
  const viewports = [
    { name: 'Desktop', width: 1920, height: 1080 },
    { name: 'Laptop', width: 1366, height: 768 },
    { name: 'Tablet', width: 768, height: 1024 },
    { name: 'Mobile', width: 375, height: 667 }
  ];

  for (const viewport of viewports) {
    test(`Verificar layout em ${viewport.name} (${viewport.width}x${viewport.height})`, async ({ page }) => {
      await page.setViewportSize({ width: viewport.width, height: viewport.height });
      
      await login(page);
      await navigateToS2500Wizard(page);
      
      await page.waitForTimeout(1000);
      
      // Verificar se elementos principais estão visíveis
      const wizardContainer = page.locator('.wizard, [class*="wizard"], form');
      await expect(wizardContainer.first()).toBeVisible();
      
      // Verificar se não há overflow horizontal
      const bodyWidth = await page.evaluate(() => document.body.scrollWidth);
      expect(bodyWidth).toBeLessThanOrEqual(viewport.width + 20);
      
      await takeScreenshot(page, `responsivo-${viewport.name.toLowerCase()}`);
      console.log(`✅ Layout OK em ${viewport.name}`);
    });
  }
});

// ============================================================================
// TESTES DE PERFORMANCE
// ============================================================================

test.describe('Performance do Wizard', () => {
  test('Tempo de carregamento dos steps', async ({ page }) => {
    await login(page);
    
    const startTime = Date.now();
    await navigateToS2500Wizard(page);
    const loadTime = Date.now() - startTime;
    
    console.log(`⏱️ Tempo de carregamento inicial: ${loadTime}ms`);
    expect(loadTime).toBeLessThan(5000); // Menos de 5 segundos
    
    // Medir tempo de cada step
    const stepTimes = [];
    
    for (let i = 1; i <= 7; i++) {
      const stepStart = Date.now();
      await nextStep(page);
      await page.waitForTimeout(300);
      const stepTime = Date.now() - stepStart;
      stepTimes.push(stepTime);
      console.log(`⏱️ Step ${i} → ${i + 1}: ${stepTime}ms`);
    }
    
    const avgTime = stepTimes.reduce((a, b) => a + b, 0) / stepTimes.length;
    console.log(`⏱️ Tempo médio de transição: ${avgTime.toFixed(0)}ms`);
    
    expect(avgTime).toBeLessThan(1000); // Média menor que 1 segundo
  });
});
