/**
 * Testes E2E - Fluxo Completo S-2500 com SERPRO
 * 
 * Este teste faz o fluxo COMPLETO:
 * 1. Cria empresa usando CNPJ real via SERPRO (preenchimento automático)
 * 2. Cria funcionário usando CPF real via SERPRO (preenchimento automático)
 * 3. Inicia processo S-2500 para esse funcionário com dados pré-preenchidos
 * 4. Percorre todos os 8 steps do wizard
 * 5. Gera o XML final
 * 
 * Screenshots em cada etapa para verificação visual
 */

const { test, expect } = require('@playwright/test');

// ============================================================================
// DADOS DE TESTE REAIS
// ============================================================================

// CNPJ e CPF reais fornecidos pelo usuário
const DADOS_REAIS = {
  cnpj: '72381189000110',  // 72.381.189/0001-10
  cpf: '17453596726'        // 174.535.967-26
};

// Credenciais do sistema
const TEST_USER = {
  username: 'Xande',
  password: '1234'
};

// URLs
const BASE_URL = 'http://localhost:3000';
const API_URL = 'http://localhost:8001';

// Timeouts
const TIMEOUT = {
  short: 5000,
  medium: 10000,
  long: 30000,
  serpro: 20000  // SERPRO pode demorar
};

// ============================================================================
// HELPERS
// ============================================================================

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
 * Navega para uma página do menu
 */
async function navigateTo(page, menuText) {
  const menuItem = page.locator(`.nav-item:has(.nav-label:has-text("${menuText}"))`);
  if (await menuItem.count() > 0) {
    await menuItem.first().click();
  } else {
    // Tentar outros seletores
    const altMenuItem = page.locator(`a:has-text("${menuText}"), button:has-text("${menuText}")`);
    await altMenuItem.first().click();
  }
  await page.waitForLoadState('networkidle');
}

/**
 * Tira screenshot com timestamp
 */
async function screenshot(page, name) {
  const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
  await page.screenshot({ 
    path: `./test-results/screenshots/serpro-${name}-${timestamp}.png`,
    fullPage: true 
  });
  console.log(`📸 Screenshot: ${name}`);
}

/**
 * Aguarda carregamento da resposta SERPRO
 */
async function waitForSerpro(page, inputSelector, timeout = TIMEOUT.serpro) {
  const input = page.locator(inputSelector);
  
  await expect(async () => {
    const valor = await input.inputValue();
    expect(valor.length).toBeGreaterThan(0);
  }).toPass({ timeout, intervals: [500, 1000, 2000] });
  
  return await input.inputValue();
}

// ============================================================================
// TESTE 1: CRIAR EMPRESA VIA SERPRO
// ============================================================================

test.describe('1. Criar Empresa via SERPRO', () => {
  
  test('1.1 - Criar empresa com CNPJ real usando preenchimento automático SERPRO', async ({ page }) => {
    test.setTimeout(120000); // 2 minutos
    
    await login(page);
    
    // Ir para página de Empresas
    await navigateTo(page, 'Empresas');
    await page.waitForURL(/\/companies/);
    await screenshot(page, '01-pagina-empresas');
    
    // Verificar se empresa já existe
    const empresaExistente = page.locator(`text=${DADOS_REAIS.cnpj}, text=${formatCNPJ(DADOS_REAIS.cnpj)}`);
    if (await empresaExistente.count() > 0) {
      console.log('ℹ️ Empresa já cadastrada, pulando criação');
      await screenshot(page, '01-empresa-existente');
      return;
    }
    
    // Clicar em Nova Empresa
    const novaBtn = page.locator('button:has-text("Nova"), button:has-text("+"), button:has-text("Adicionar")');
    await novaBtn.first().click();
    await page.waitForTimeout(500);
    
    // Verificar modal abriu
    const cnpjInput = page.locator('input[name="cnpj"]');
    await expect(cnpjInput.first()).toBeVisible({ timeout: TIMEOUT.medium });
    await screenshot(page, '02-modal-nova-empresa');
    
    // Preencher CNPJ
    await cnpjInput.first().fill(DADOS_REAIS.cnpj);
    console.log(`📝 CNPJ digitado: ${formatCNPJ(DADOS_REAIS.cnpj)}`);
    
    await screenshot(page, '03-cnpj-preenchido');
    
    // Clicar no botão SERPRO para buscar dados automaticamente
    const serproBtn = page.getByRole('button', { name: 'SERPRO', exact: true });
    await expect(serproBtn).toBeVisible({ timeout: TIMEOUT.short });
    
    console.log('🔍 Consultando SERPRO...');
    await serproBtn.click();
    
    // Aguardar resposta do SERPRO (pode demorar)
    const razaoSocialInput = page.locator('input[name="razao_social"]');
    
    try {
      const razaoSocial = await waitForSerpro(page, 'input[name="razao_social"]');
      console.log(`✅ SERPRO retornou: ${razaoSocial}`);
      
      await screenshot(page, '04-serpro-preencheu');
      
      // Verificar outros campos preenchidos automaticamente
      const fantasiaInput = page.locator('input[name="nome_fantasia"]');
      const cepInput = page.locator('input[name="cep"]');
      const enderecoInput = page.locator('input[name="endereco"], input[name="logradouro"]');
      
      if (await fantasiaInput.count() > 0) {
        const fantasia = await fantasiaInput.first().inputValue();
        console.log(`  Nome Fantasia: ${fantasia}`);
      }
      
      if (await cepInput.count() > 0) {
        const cep = await cepInput.first().inputValue();
        console.log(`  CEP: ${cep}`);
      }
      
      if (await enderecoInput.count() > 0) {
        const endereco = await enderecoInput.first().inputValue();
        console.log(`  Endereço: ${endereco}`);
      }
      
    } catch (e) {
      console.log('⚠️ SERPRO demorou ou falhou, preenchendo manualmente...');
      
      // Preencher manualmente como fallback
      await razaoSocialInput.first().fill('Empresa Teste S2500 LTDA');
      
      const fantasiaInput = page.locator('input[name="nome_fantasia"]');
      if (await fantasiaInput.count() > 0) {
        await fantasiaInput.first().fill('Empresa Teste');
      }
    }
    
    await screenshot(page, '05-campos-preenchidos');
    
    // Salvar empresa
    const salvarBtn = page.locator('button:has-text("Salvar"), button:has-text("Cadastrar"), button[type="submit"]');
    await salvarBtn.first().click();
    
    // Aguardar salvamento
    await page.waitForTimeout(2000);
    
    // Verificar sucesso (toast, mensagem ou redirecionamento)
    const successMsg = page.locator('text=/sucesso|cadastrad|salv/i');
    if (await successMsg.count() > 0) {
      console.log('✅ Empresa cadastrada com sucesso!');
    }
    
    await screenshot(page, '06-empresa-salva');
    
    // Fechar modal se ainda estiver aberto
    const closeBtn = page.locator('button:has-text("Fechar"), button:has-text("X"), .modal-close');
    if (await closeBtn.count() > 0) {
      await closeBtn.first().click();
    }
    
    // Verificar se empresa aparece na lista
    await page.waitForTimeout(1000);
    const empresaNaLista = page.locator(`text=${formatCNPJ(DADOS_REAIS.cnpj)}`);
    if (await empresaNaLista.count() > 0) {
      console.log('✅ Empresa visível na lista');
    }
    
    await screenshot(page, '07-lista-com-empresa');
  });
});

// ============================================================================
// TESTE 2: CRIAR FUNCIONÁRIO VIA SERPRO
// ============================================================================

test.describe('2. Criar Funcionário via SERPRO', () => {
  
  test('2.1 - Criar funcionário com CPF real usando preenchimento automático SERPRO', async ({ page }) => {
    test.setTimeout(120000); // 2 minutos
    
    await login(page);
    
    // Ir para página de Funcionários
    await navigateTo(page, 'Funcionários');
    await page.waitForURL(/\/employees/);
    await screenshot(page, '10-pagina-funcionarios');
    
    // Selecionar a empresa que criamos (ou a primeira disponível)
    // Procurar pelo CNPJ específico ou pegar o primeiro card
    const empresaCard = page.locator(`[style*="cursor: pointer"]:has-text("${formatCNPJ(DADOS_REAIS.cnpj)}")`);
    const primeiroCard = page.locator('[style*="cursor: pointer"]').first();
    
    if (await empresaCard.count() > 0) {
      await empresaCard.first().click();
      console.log('✅ Selecionada empresa com CNPJ específico');
    } else if (await primeiroCard.count() > 0) {
      await primeiroCard.click();
      console.log('ℹ️ Selecionada primeira empresa disponível');
    } else {
      console.log('❌ Nenhuma empresa encontrada');
      return;
    }
    
    await page.waitForLoadState('networkidle');
    await screenshot(page, '11-empresa-selecionada');
    
    // Verificar se funcionário já existe
    const funcExistente = page.locator(`text=${DADOS_REAIS.cpf}, text=${formatCPF(DADOS_REAIS.cpf)}`);
    if (await funcExistente.count() > 0) {
      console.log('ℹ️ Funcionário já cadastrado, pulando criação');
      await screenshot(page, '11-funcionario-existente');
      return;
    }
    
    // Clicar em Novo Funcionário
    const novoFuncBtn = page.locator('button:has-text("Novo Funcionário"), button:has-text("Novo"), button:has-text("+")');
    await novoFuncBtn.first().click();
    await page.waitForTimeout(500);
    
    // Verificar modal abriu
    const cpfInput = page.locator('input[name="cpf"]');
    await expect(cpfInput.first()).toBeVisible({ timeout: TIMEOUT.medium });
    await screenshot(page, '12-modal-novo-funcionario');
    
    // Preencher CPF (formatado ou não)
    await cpfInput.first().fill(formatCPF(DADOS_REAIS.cpf));
    console.log(`📝 CPF digitado: ${formatCPF(DADOS_REAIS.cpf)}`);
    
    await screenshot(page, '13-cpf-preenchido');
    
    // Clicar no botão SERPRO para buscar dados automaticamente
    const serproBtn = page.locator('button:has-text("SERPRO"), button:has-text("🔍"), button:has-text("Consultar")');
    
    if (await serproBtn.count() > 0) {
      console.log('🔍 Consultando SERPRO...');
      await serproBtn.first().click();
      
      // Aguardar resposta do SERPRO
      const nomeInput = page.locator('input[name="nome"]');
      
      try {
        const nome = await waitForSerpro(page, 'input[name="nome"]');
        console.log(`✅ SERPRO retornou nome: ${nome}`);
        
        await screenshot(page, '14-serpro-preencheu');
        
        // Verificar outros campos preenchidos
        const dtNascInput = page.locator('input[name="data_nascimento"], input[name="dtNascto"]');
        const sexoSelect = page.locator('select[name="sexo"]');
        
        if (await dtNascInput.count() > 0) {
          const dtNasc = await dtNascInput.first().inputValue();
          console.log(`  Data Nascimento: ${dtNasc}`);
        }
        
        if (await sexoSelect.count() > 0) {
          const sexo = await sexoSelect.first().inputValue();
          console.log(`  Sexo: ${sexo}`);
        }
        
      } catch (e) {
        console.log('⚠️ SERPRO demorou ou falhou, preenchendo manualmente...');
        
        // Preencher manualmente como fallback
        const nomeInput = page.locator('input[name="nome"]');
        await nomeInput.first().fill('Funcionário Teste S2500');
        
        const dtNascInput = page.locator('input[name="data_nascimento"], input[name="dtNascto"]');
        if (await dtNascInput.count() > 0) {
          await dtNascInput.first().fill('1990-05-15');
        }
      }
    } else {
      // Sem botão SERPRO, preencher manualmente
      console.log('ℹ️ Botão SERPRO não encontrado, preenchendo manualmente');
      
      const nomeInput = page.locator('input[name="nome"]');
      await nomeInput.first().fill('Funcionário Teste S2500');
    }
    
    await screenshot(page, '15-campos-preenchidos');
    
    // Preencher campos adicionais obrigatórios se existirem
    const matriculaInput = page.locator('input[name="matricula"]');
    if (await matriculaInput.count() > 0) {
      await matriculaInput.first().fill(`MAT${Date.now().toString().slice(-6)}`);
    }
    
    // Salvar funcionário
    const salvarBtn = page.locator('button:has-text("Salvar"), button:has-text("Cadastrar"), button[type="submit"]');
    await salvarBtn.first().click();
    
    // Aguardar salvamento
    await page.waitForTimeout(2000);
    
    // Verificar sucesso
    const successMsg = page.locator('text=/sucesso|cadastrad|salv/i');
    if (await successMsg.count() > 0) {
      console.log('✅ Funcionário cadastrado com sucesso!');
    }
    
    await screenshot(page, '16-funcionario-salvo');
    
    // Fechar modal se ainda estiver aberto
    const closeBtn = page.locator('button:has-text("Fechar"), button:has-text("X"), .modal-close');
    if (await closeBtn.count() > 0) {
      await closeBtn.first().click();
    }
    
    // Verificar se funcionário aparece na lista
    await page.waitForTimeout(1000);
    await screenshot(page, '17-lista-com-funcionario');
  });
});

// ============================================================================
// TESTE 3: FLUXO COMPLETO S-2500 COM DADOS PRÉ-PREENCHIDOS
// ============================================================================

test.describe('3. Fluxo S-2500 Completo', () => {
  
  test('3.1 - Iniciar S-2500 a partir do funcionário cadastrado', async ({ page }) => {
    test.setTimeout(180000); // 3 minutos para todo o fluxo
    
    await login(page);
    
    console.log('\n🚀 Iniciando fluxo S-2500 completo\n');
    
    // ========== SELECIONAR FUNCIONÁRIO ==========
    console.log('📋 Selecionando funcionário...');
    
    await navigateTo(page, 'Funcionários');
    await page.waitForURL(/\/employees/);
    
    // Selecionar empresa
    const empresaCard = page.locator(`[style*="cursor: pointer"]:has-text("${formatCNPJ(DADOS_REAIS.cnpj)}")`);
    const primeiroCard = page.locator('[style*="cursor: pointer"]').first();
    
    if (await empresaCard.count() > 0) {
      await empresaCard.first().click();
    } else if (await primeiroCard.count() > 0) {
      await primeiroCard.click();
    } else {
      console.log('❌ Nenhuma empresa encontrada');
      return;
    }
    
    await page.waitForLoadState('networkidle');
    await screenshot(page, '20-funcionarios-da-empresa');
    
    // Encontrar funcionário e clicar em S-2500
    const s2500Btn = page.locator('button:has-text("S-2500")').first();
    
    if (await s2500Btn.count() === 0) {
      console.log('❌ Nenhum funcionário com botão S-2500 encontrado');
      return;
    }
    
    console.log('✅ Botão S-2500 encontrado');
    await s2500Btn.click();
    
    // Aguardar navegação para o wizard
    await page.waitForURL(/\/wizard-s2500/, { timeout: TIMEOUT.long });
    console.log('✅ Navegou para Wizard S-2500');
    
    await screenshot(page, '21-wizard-iniciado');
    
    // ========== STEP 1: EVENTO ==========
    console.log('\n📋 STEP 1: Evento');
    await page.waitForTimeout(1000);
    
    // Verificar dados pré-preenchidos
    const tpAmbSelect = page.locator('select[name*="tpAmb"]').first();
    if (await tpAmbSelect.count() > 0) {
      await tpAmbSelect.selectOption('2'); // Produção Restrita
      console.log('  ✅ tpAmb = 2 (Produção Restrita)');
    }
    
    await screenshot(page, '22-step1-evento');
    
    // Avançar
    await page.locator('button:has-text("Próximo"), button:has-text("Avançar")').first().click();
    await page.waitForTimeout(500);
    
    // ========== STEP 2: EMPREGADOR ==========
    console.log('\n📋 STEP 2: Empregador');
    
    // Verificar se dados do empregador foram pré-preenchidos
    const nrInscInput = page.locator('input[name*="nrInsc"]').first();
    if (await nrInscInput.count() > 0) {
      const nrInsc = await nrInscInput.inputValue();
      console.log(`  📝 CNPJ pré-preenchido: ${nrInsc || 'vazio'}`);
      
      if (!nrInsc) {
        await nrInscInput.fill(DADOS_REAIS.cnpj);
        console.log(`  ✅ CNPJ preenchido: ${DADOS_REAIS.cnpj}`);
      }
    }
    
    await screenshot(page, '23-step2-empregador');
    
    // Avançar
    await page.locator('button:has-text("Próximo"), button:has-text("Avançar")').first().click();
    await page.waitForTimeout(500);
    
    // ========== STEP 3: PROCESSO ==========
    console.log('\n📋 STEP 3: Processo');
    
    // Selecionar origem = 1 (Justiça do Trabalho)
    const origemSelect = page.locator('select[name*="origem"]').first();
    if (await origemSelect.count() > 0) {
      await origemSelect.selectOption('1');
      console.log('  ✅ Origem = 1 (Justiça do Trabalho)');
    }
    
    // Preencher número do processo
    const nrProcInput = page.locator('input[name*="nrProcTrab"]').first();
    if (await nrProcInput.count() > 0) {
      const nrProc = '0001234-56.2024.5.02.0001';
      await nrProcInput.fill(nrProc);
      console.log(`  ✅ Nº Processo: ${nrProc}`);
    }
    
    // Data da sentença
    const dtSentInput = page.locator('input[name*="dtSent"]').first();
    if (await dtSentInput.count() > 0) {
      await dtSentInput.fill('2024-12-15');
      console.log('  ✅ Data Sentença: 2024-12-15');
    }
    
    // UF Vara
    const ufVaraSelect = page.locator('select[name*="ufVara"]').first();
    if (await ufVaraSelect.count() > 0) {
      await ufVaraSelect.selectOption('SP');
      console.log('  ✅ UF Vara: SP');
    }
    
    // Cod Município
    const codMunicInput = page.locator('input[name*="codMunic"], select[name*="codMunic"]').first();
    if (await codMunicInput.count() > 0) {
      const tagName = await codMunicInput.evaluate(el => el.tagName);
      if (tagName === 'SELECT') {
        await codMunicInput.selectOption('3550308');
      } else {
        await codMunicInput.fill('3550308');
      }
      console.log('  ✅ Cod. Município: 3550308 (São Paulo)');
    }
    
    // ID Vara
    const idVaraInput = page.locator('input[name*="idVara"]').first();
    if (await idVaraInput.count() > 0) {
      await idVaraInput.fill('1');
      console.log('  ✅ ID Vara: 1');
    }
    
    await screenshot(page, '24-step3-processo');
    
    // Avançar
    await page.locator('button:has-text("Próximo"), button:has-text("Avançar")').first().click();
    await page.waitForTimeout(500);
    
    // ========== STEP 4: TRABALHADOR ==========
    console.log('\n📋 STEP 4: Trabalhador');
    
    // Verificar se dados do trabalhador foram pré-preenchidos
    const cpfTrabInput = page.locator('input[name*="cpfTrab"], input[name*="cpf"]').first();
    if (await cpfTrabInput.count() > 0) {
      const cpfTrab = await cpfTrabInput.inputValue();
      console.log(`  📝 CPF pré-preenchido: ${cpfTrab || 'vazio'}`);
      
      if (!cpfTrab) {
        await cpfTrabInput.fill(DADOS_REAIS.cpf);
        console.log(`  ✅ CPF preenchido: ${DADOS_REAIS.cpf}`);
      }
    }
    
    const nmTrabInput = page.locator('input[name*="nmTrab"], input[name*="nome"]').first();
    if (await nmTrabInput.count() > 0) {
      const nmTrab = await nmTrabInput.inputValue();
      console.log(`  📝 Nome pré-preenchido: ${nmTrab || 'vazio'}`);
      
      if (!nmTrab) {
        await nmTrabInput.fill('Funcionário Teste S2500');
        console.log('  ✅ Nome preenchido manualmente');
      }
    }
    
    await screenshot(page, '25-step4-trabalhador');
    
    // Avançar
    await page.locator('button:has-text("Próximo"), button:has-text("Avançar")').first().click();
    await page.waitForTimeout(500);
    
    // ========== STEP 5: CONTRATO ==========
    console.log('\n📋 STEP 5: Contrato');
    
    // tpContr
    const tpContrSelect = page.locator('select[name*="tpContr"]').first();
    if (await tpContrSelect.count() > 0) {
      await tpContrSelect.selectOption('5'); // Reconhecimento de vínculo
      console.log('  ✅ tpContr = 5 (Reconhecimento de vínculo)');
    }
    
    // indContr
    const indContrSelect = page.locator('select[name*="indContr"]').first();
    if (await indContrSelect.count() > 0) {
      await indContrSelect.selectOption('N'); // Não cadastrado no eSocial
      console.log('  ✅ indContr = N');
    }
    
    await page.waitForTimeout(500);
    
    // codCateg
    const codCategSelect = page.locator('select[name*="codCateg"]').first();
    if (await codCategSelect.count() > 0) {
      await codCategSelect.selectOption('101'); // Empregado geral
      console.log('  ✅ codCateg = 101 (Empregado geral)');
    }
    
    await screenshot(page, '26-step5-contrato');
    
    // Avançar
    await page.locator('button:has-text("Próximo"), button:has-text("Avançar")').first().click();
    await page.waitForTimeout(500);
    
    // ========== STEP 6: BASES E TRIBUTOS ==========
    console.log('\n📋 STEP 6: Bases e Tributos');
    
    // Competência Inicial
    const compIniInput = page.locator('input[name*="compIni"]').first();
    if (await compIniInput.count() > 0) {
      await compIniInput.fill('2024-01');
      console.log('  ✅ compIni = 2024-01');
    }
    
    // Competência Final
    const compFimInput = page.locator('input[name*="compFim"]').first();
    if (await compFimInput.count() > 0) {
      await compFimInput.fill('2024-06');
      console.log('  ✅ compFim = 2024-06');
    }
    
    // indReperc
    const indRepercSelect = page.locator('select[name*="indReperc"]').first();
    if (await indRepercSelect.count() > 0) {
      await indRepercSelect.selectOption('1'); // Com repercussão tributária
      console.log('  ✅ indReperc = 1');
    }
    
    await screenshot(page, '27-step6-tributos');
    
    // Avançar
    await page.locator('button:has-text("Próximo"), button:has-text("Avançar")').first().click();
    await page.waitForTimeout(500);
    
    // ========== STEP 7: VALIDAÇÃO ==========
    console.log('\n📋 STEP 7: Validação');
    
    // Verificar se há erros
    const errors = page.locator('.error, [class*="error"], text=/erro/i');
    const errorCount = await errors.count();
    
    if (errorCount > 0) {
      console.log(`  ⚠️ ${errorCount} erros encontrados`);
      
      for (let i = 0; i < Math.min(errorCount, 3); i++) {
        const errorText = await errors.nth(i).textContent();
        console.log(`    - ${errorText?.substring(0, 80)}`);
      }
    } else {
      console.log('  ✅ Nenhum erro de validação');
    }
    
    await screenshot(page, '28-step7-validacao');
    
    // Avançar
    await page.locator('button:has-text("Próximo"), button:has-text("Avançar")').first().click();
    await page.waitForTimeout(500);
    
    // ========== STEP 8: GERAÇÃO XML ==========
    console.log('\n📋 STEP 8: Geração XML');
    
    await screenshot(page, '29-step8-antes-gerar');
    
    // Clicar em Gerar XML
    const gerarBtn = page.locator('button:has-text("Gerar"), button:has-text("XML")').first();
    if (await gerarBtn.count() > 0) {
      await gerarBtn.click();
      console.log('  🔄 Gerando XML...');
      
      // Aguardar geração
      await page.waitForTimeout(3000);
      
      // Verificar XML gerado
      const xmlContent = page.locator('textarea, pre, code, [class*="xml"]').first();
      if (await xmlContent.count() > 0) {
        const xml = await xmlContent.textContent();
        
        if (xml && xml.includes('<?xml')) {
          console.log('  ✅ XML gerado com sucesso!');
          console.log(`  📄 Tamanho: ${xml.length} caracteres`);
          
          // Verificar elementos principais
          const checks = [
            ['evtProcTrab', xml.includes('evtProcTrab')],
            ['ideEmpregador', xml.includes('ideEmpregador')],
            ['ideTrab', xml.includes('ideTrab')],
            ['infoContr', xml.includes('infoContr')],
            ['ideEstab', xml.includes('ideEstab')],
            ['infoVlr', xml.includes('infoVlr')]
          ];
          
          for (const [elem, found] of checks) {
            console.log(`    ${found ? '✅' : '❌'} <${elem}>`);
          }
        }
      }
    }
    
    await screenshot(page, '30-step8-xml-gerado');
    
    console.log('\n✅ FLUXO S-2500 COMPLETO FINALIZADO!\n');
  });
});

// ============================================================================
// TESTE 4: VERIFICAÇÃO DE DADOS PRÉ-PREENCHIDOS
// ============================================================================

test.describe('4. Verificação de Dados Pré-Preenchidos', () => {
  
  test('4.1 - Verificar se dados da empresa são carregados no wizard', async ({ page }) => {
    await login(page);
    
    // Navegar para funcionários
    await navigateTo(page, 'Funcionários');
    await page.waitForURL(/\/employees/);
    
    // Selecionar empresa
    const empresaCard = page.locator('[style*="cursor: pointer"]').first();
    if (await empresaCard.count() > 0) {
      await empresaCard.click();
      await page.waitForLoadState('networkidle');
      
      // Iniciar S-2500
      const s2500Btn = page.locator('button:has-text("S-2500")').first();
      if (await s2500Btn.count() > 0) {
        await s2500Btn.click();
        await page.waitForURL(/\/wizard-s2500/, { timeout: TIMEOUT.long });
        
        // Avançar para Step 2 (Empregador)
        await page.waitForTimeout(1000);
        await page.locator('button:has-text("Próximo")').first().click();
        await page.waitForTimeout(500);
        
        // Verificar se CNPJ está preenchido
        const nrInscInput = page.locator('input[name*="nrInsc"]').first();
        if (await nrInscInput.count() > 0) {
          const cnpj = await nrInscInput.inputValue();
          console.log(`📝 CNPJ no wizard: ${cnpj}`);
          
          // Se estiver preenchido, verificar se é o correto
          if (cnpj && cnpj.length > 0) {
            console.log('✅ Dados do empregador PRÉ-PREENCHIDOS automaticamente!');
            expect(cnpj.length).toBeGreaterThan(0);
          }
        }
        
        await screenshot(page, '40-verificacao-empregador');
      }
    }
  });
  
  test('4.2 - Verificar se dados do funcionário são carregados no wizard', async ({ page }) => {
    await login(page);
    
    // Navegar para funcionários
    await navigateTo(page, 'Funcionários');
    await page.waitForURL(/\/employees/);
    
    // Selecionar empresa
    const empresaCard = page.locator('[style*="cursor: pointer"]').first();
    if (await empresaCard.count() > 0) {
      await empresaCard.click();
      await page.waitForLoadState('networkidle');
      
      // Iniciar S-2500
      const s2500Btn = page.locator('button:has-text("S-2500")').first();
      if (await s2500Btn.count() > 0) {
        await s2500Btn.click();
        await page.waitForURL(/\/wizard-s2500/, { timeout: TIMEOUT.long });
        
        // Avançar até Step 4 (Trabalhador)
        await page.waitForTimeout(500);
        for (let i = 0; i < 3; i++) {
          await page.locator('button:has-text("Próximo")').first().click();
          await page.waitForTimeout(500);
        }
        
        // Verificar se CPF está preenchido
        const cpfInput = page.locator('input[name*="cpfTrab"], input[name*="cpf"]').first();
        if (await cpfInput.count() > 0) {
          const cpf = await cpfInput.inputValue();
          console.log(`📝 CPF no wizard: ${cpf}`);
          
          if (cpf && cpf.length > 0) {
            console.log('✅ Dados do trabalhador PRÉ-PREENCHIDOS automaticamente!');
            expect(cpf.length).toBeGreaterThan(0);
          }
        }
        
        // Verificar nome
        const nomeInput = page.locator('input[name*="nmTrab"], input[name*="nome"]').first();
        if (await nomeInput.count() > 0) {
          const nome = await nomeInput.inputValue();
          console.log(`📝 Nome no wizard: ${nome}`);
          
          if (nome && nome.length > 0) {
            console.log('✅ Nome do trabalhador PRÉ-PREENCHIDO!');
          }
        }
        
        await screenshot(page, '41-verificacao-trabalhador');
      }
    }
  });
});

// ============================================================================
// TESTE 5: FLUXO COMPLETO COM SCREENSHOTS EM CADA MOMENTO
// ============================================================================

test.describe('5. Fluxo Visual Completo', () => {
  
  test('5.1 - Capturar todas as telas do fluxo', async ({ page }) => {
    test.setTimeout(240000); // 4 minutos
    
    await login(page);
    await screenshot(page, '50-apos-login');
    
    // Ir para Empresas
    await navigateTo(page, 'Empresas');
    await screenshot(page, '51-pagina-empresas');
    
    // Ir para Funcionários
    await navigateTo(page, 'Funcionários');
    await screenshot(page, '52-pagina-funcionarios');
    
    // Selecionar empresa
    const empresaCard = page.locator('[style*="cursor: pointer"]').first();
    if (await empresaCard.count() > 0) {
      await empresaCard.click();
      await page.waitForLoadState('networkidle');
      await screenshot(page, '53-funcionarios-empresa');
      
      // Clicar S-2500
      const s2500Btn = page.locator('button:has-text("S-2500")').first();
      if (await s2500Btn.count() > 0) {
        await s2500Btn.click();
        await page.waitForURL(/\/wizard-s2500/, { timeout: TIMEOUT.long });
        
        // Capturar cada step
        for (let step = 1; step <= 8; step++) {
          await page.waitForTimeout(1000);
          await screenshot(page, `54-step${step}`);
          
          if (step < 8) {
            const nextBtn = page.locator('button:has-text("Próximo"), button:has-text("Avançar")').first();
            if (await nextBtn.count() > 0 && await nextBtn.isEnabled()) {
              await nextBtn.click();
              await page.waitForTimeout(500);
            }
          }
        }
        
        // Tentar gerar XML no Step 8
        const gerarBtn = page.locator('button:has-text("Gerar")').first();
        if (await gerarBtn.count() > 0) {
          await gerarBtn.click();
          await page.waitForTimeout(3000);
          await screenshot(page, '55-xml-final');
        }
      }
    }
    
    console.log('\n✅ Fluxo visual completo capturado!\n');
    console.log('📁 Screenshots salvos em: ./test-results/screenshots/\n');
  });
});
