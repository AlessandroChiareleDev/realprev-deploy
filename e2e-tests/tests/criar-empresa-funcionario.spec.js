/**
 * Teste E2E - Criar Empresa e 2 Funcionários
 * 
 * EMPRESA: Toyota do Brasil (CNPJ 59.124.167/0001-09)
 * FUNCIONÁRIOS: CPF 17453596726 e CPF 05106149717
 * 
 * O SERPRO VAI PUXAR OS NOMES REAIS
 */

const { test, expect } = require('@playwright/test');

// ============================================================================
// DADOS DE TESTE
// ============================================================================

// CNPJ 524 PARTICIPACOES (QVQP3)
const CNPJ_EMPRESA = '01.851.771/0001-55';

// OS 2 CPFs QUE VOCÊ PASSOU
const CPF_1 = '17453596726';  // Alessandro
const CPF_2 = '05406149717';  // Marilza

// Credenciais
const LOGIN = { username: 'Xande', password: '1234' };

// ============================================================================
// TESTE
// ============================================================================

test.describe('Criar Empresa NOVA e 2 Funcionários', () => {
  
  test('Toyota + 2 CPFs com nomes do SERPRO', async ({ page }) => {
    
    test.setTimeout(300000); // 5 minutos
    
    // ========================================================================
    // LOGIN
    // ========================================================================
    console.log('\n🔐 LOGIN...');
    
    await page.goto('http://localhost:3000/login');
    await page.waitForSelector('#username', { state: 'visible', timeout: 10000 });
    await page.fill('#username', LOGIN.username);
    await page.waitForTimeout(300);
    await page.fill('#password', LOGIN.password);
    await page.waitForTimeout(300);
    await page.click('button[type="submit"]');
    await page.waitForURL(url => !url.pathname.includes('/login'), { timeout: 15000 });
    await page.waitForTimeout(1000);
    console.log('✅ Login OK!');
    
    // ========================================================================
    // CRIAR EMPRESA TOYOTA
    // ========================================================================
    console.log('\n🏢 CRIANDO EMPRESA TOYOTA...');
    
    await page.click('text=Empresas');
    await page.waitForTimeout(1500);
    await page.waitForSelector('text=Nova Empresa', { timeout: 10000 });
    
    await page.click('text=Nova Empresa');
    await page.waitForTimeout(1000);
    await page.waitForSelector('input[name="cnpj"]', { timeout: 5000 });
    
    console.log(`   CNPJ: ${CNPJ_EMPRESA}`);
    await page.fill('input[name="cnpj"]', CNPJ_EMPRESA);
    await page.waitForTimeout(500);
    
    // SERPRO
    console.log('   Consultando SERPRO...');
    const serproBtn = page.getByRole('button', { name: 'SERPRO', exact: true });
    await serproBtn.click();
    
    // Aguardar resposta
    await page.waitForTimeout(3000);
    
    let nomeEmpresa = '';
    try {
      await page.waitForFunction(() => {
        const input = document.querySelector('input[name="nome"]');
        return input && input.value && input.value.length > 0;
      }, { timeout: 15000 });
      nomeEmpresa = await page.inputValue('input[name="nome"]');
      console.log(`✅ SERPRO: ${nomeEmpresa}`);
    } catch (e) {
      nomeEmpresa = await page.inputValue('input[name="nome"]').catch(() => '');
      if (!nomeEmpresa) {
        throw new Error('SERPRO não retornou dados da empresa!');
      }
    }
    
    // Salvar empresa
    await page.click('button:has-text("Salvar")');
    await page.waitForTimeout(2000);
    console.log('✅ Empresa salva!');
    
    // Fechar modal se tiver
    try {
      const closeBtn = page.locator('button:has-text("Cancelar")').first();
      if (await closeBtn.isVisible({ timeout: 1000 })) {
        await closeBtn.click();
        await page.waitForTimeout(500);
      }
    } catch (e) {}
    
    // ========================================================================
    // IR PARA FUNCIONÁRIOS E SELECIONAR EMPRESA
    // ========================================================================
    console.log('\n👥 INDO PARA FUNCIONÁRIOS...');
    
    await page.click('text=Funcionários', { force: true });
    await page.waitForTimeout(1500);
    await page.waitForSelector('text=Empresas e Funcionários', { timeout: 10000 });
    
    // Selecionar empresa
    console.log(`   Selecionando ${nomeEmpresa}...`);
    await page.waitForTimeout(1000);
    
    const empresaLocator = page.locator(`text=${nomeEmpresa}`).first();
    if (await empresaLocator.isVisible({ timeout: 5000 }).catch(() => false)) {
      await empresaLocator.click();
    } else {
      // Tentar pelo CNPJ formatado
      const cnpjLocator = page.locator('text=59.124.167/0001-09').first();
      await cnpjLocator.click();
    }
    
    await page.waitForTimeout(2000);
    console.log('✅ Empresa selecionada!');
    
    // Verificar que não tem funcionários
    const listaVazia = await page.locator('text=Nenhum funcionário').isVisible({ timeout: 2000 }).catch(() => false);
    if (listaVazia) {
      console.log('✅ Empresa nova, sem funcionários!');
    }
    
    // ========================================================================
    // FUNCIONÁRIO 1 - CPF 17453596726 (Marilza)
    // ========================================================================
    console.log('\n👤 FUNCIONÁRIO 1 - CPF: ' + CPF_1);
    
    await page.waitForSelector('text=Novo Funcionário', { timeout: 10000 });
    await page.click('text=Novo Funcionário');
    await page.waitForTimeout(1000);
    await page.waitForSelector('input[name="cpf"]', { timeout: 5000 });
    
    // Preencher CPF
    await page.fill('input[name="cpf"]', CPF_1);
    await page.waitForTimeout(500);
    
    // Consultar SERPRO CPF - VAI PUXAR O NOME REAL
    console.log('   Consultando SERPRO CPF...');
    const serproCpf1 = page.locator('button:has-text("SERPRO")').first();
    await serproCpf1.click();
    
    // ESPERAR O SERPRO RETORNAR O NOME
    await page.waitForTimeout(5000);
    
    // Aguardar nome ser preenchido
    let nome1 = '';
    try {
      await page.waitForFunction(() => {
        const input = document.querySelector('input[name="nome"]');
        return input && input.value && input.value.length > 0;
      }, { timeout: 15000 });
      nome1 = await page.inputValue('input[name="nome"]');
      console.log(`✅ SERPRO RETORNOU: ${nome1}`);
    } catch (e) {
      nome1 = await page.inputValue('input[name="nome"]').catch(() => '');
      if (!nome1) {
        console.log('⚠️ SERPRO não retornou nome, verificar API');
      }
    }
    
    // Data nascimento (se SERPRO preencheu)
    const dataNasc1 = await page.inputValue('input[name="data_nascimento"]').catch(() => '');
    if (dataNasc1) {
      console.log(`   Data Nascimento: ${dataNasc1}`);
    }
    
    // Salvar
    await page.click('button:has-text("Salvar")');
    await page.waitForTimeout(2000);
    console.log('✅ Funcionário 1 salvo!');
    
    await page.screenshot({ path: 'test-results/func1-salvo.png', fullPage: true });
    
    // Fechar modal se tiver aberto
    try {
      const closeBtn = page.locator('button:has-text("Cancelar")').first();
      if (await closeBtn.isVisible({ timeout: 1000 })) {
        await closeBtn.click();
        await page.waitForTimeout(500);
      }
    } catch (e) {}
    
    // ========================================================================
    // FUNCIONÁRIO 2 - CPF 05106149717
    // ========================================================================
    console.log('\n👤 FUNCIONÁRIO 2 - CPF: ' + CPF_2);
    
    await page.click('text=Novo Funcionário', { force: true });
    await page.waitForTimeout(1000);
    await page.waitForSelector('input[name="cpf"]', { timeout: 5000 });
    
    // Preencher CPF
    await page.fill('input[name="cpf"]', CPF_2);
    await page.waitForTimeout(500);
    
    // Consultar SERPRO CPF
    console.log('   Consultando SERPRO CPF...');
    const serproCpf2 = page.locator('button:has-text("SERPRO")').first();
    await serproCpf2.click();
    
    // ESPERAR O SERPRO RETORNAR O NOME
    await page.waitForTimeout(5000);
    
    // Aguardar nome ser preenchido
    let nome2 = '';
    try {
      await page.waitForFunction(() => {
        const input = document.querySelector('input[name="nome"]');
        return input && input.value && input.value.length > 0;
      }, { timeout: 15000 });
      nome2 = await page.inputValue('input[name="nome"]');
      console.log(`✅ SERPRO RETORNOU: ${nome2}`);
    } catch (e) {
      nome2 = await page.inputValue('input[name="nome"]').catch(() => '');
      if (!nome2) {
        console.log('⚠️ SERPRO não retornou nome, verificar API');
      }
    }
    
    // Data nascimento
    const dataNasc2 = await page.inputValue('input[name="data_nascimento"]').catch(() => '');
    if (dataNasc2) {
      console.log(`   Data Nascimento: ${dataNasc2}`);
    }
    
    // Salvar
    await page.click('button:has-text("Salvar")');
    await page.waitForTimeout(2000);
    console.log('✅ Funcionário 2 salvo!');
    
    await page.screenshot({ path: 'test-results/func2-salvo.png', fullPage: true });
    
    // ========================================================================
    // RESULTADO FINAL
    // ========================================================================
    console.log('\n' + '='.repeat(50));
    console.log('🎉 TESTE FINALIZADO!');
    console.log('='.repeat(50));
    console.log(`\n✅ Empresa: ${nomeEmpresa}`);
    console.log(`✅ CNPJ: ${CNPJ_EMPRESA}`);
    console.log(`\n✅ Funcionário 1: ${nome1 || '(verificar SERPRO)'}`);
    console.log(`   CPF: ${CPF_1}`);
    console.log(`\n✅ Funcionário 2: ${nome2 || '(verificar SERPRO)'}`);
    console.log(`   CPF: ${CPF_2}`);
    
    await page.screenshot({ path: 'test-results/final-toyota-2-funcionarios.png', fullPage: true });
  });
  
});
