/**
 * Teste E2E - Mapear Campos Vazios no S2500
 * 
 * 1. Vai para página de Funcionários
 * 2. Lista empresas existentes
 * 3. Seleciona empresa que tem funcionários
 * 4. Clica no botão S-2500 do funcionário
 * 5. Percorre cada Step e anota campos vazios
 */

const { test, expect } = require('@playwright/test');

// Credenciais
const LOGIN = { username: 'Xande', password: '1234' };

// Resultado do mapeamento
const camposVazios = {
  step1: [],
  step2: [],
  step3: [],
  step4: [],
  step5: [],
  step6: [],
  step7: [],
  step8: []
};

test.describe('Mapear Campos Vazios S2500', () => {
  
  test('Verificar campos vazios em cada Step', async ({ page }) => {
    
    test.setTimeout(600000); // 10 minutos
    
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
    // IR PARA FUNCIONÁRIOS
    // ========================================================================
    console.log('\n👥 INDO PARA FUNCIONÁRIOS...');
    
    await page.click('text=Funcionários', { force: true });
    await page.waitForTimeout(2000);
    await page.waitForSelector('text=Empresas e Funcionários', { timeout: 10000 });
    
    // ========================================================================
    // LISTAR EMPRESAS EXISTENTES
    // ========================================================================
    console.log('\n🏢 LISTANDO EMPRESAS...');
    await page.screenshot({ path: 'test-results/s2500-01-empresas.png', fullPage: true });
    
    // Pegar todas as empresas na lista - cada card tem o CNPJ
    const empresaCards = page.locator('div').filter({ hasText: /\d{2}\.\d{3}\.\d{3}\/\d{4}-\d{2}/ });
    
    // Procurar empresas específicas que sabemos que têm funcionários
    // 524 PARTICIPACOES ou BRAVA ENERGIA
    const empresaBrava = page.locator('text=BRAVA ENERGIA').first();
    const empresa524 = page.locator('text=524 PARTICIPACOES').first();
    
    let empresaSelecionada = null;
    
    if (await empresa524.isVisible({ timeout: 2000 }).catch(() => false)) {
      console.log('   Encontrada: 524 PARTICIPACOES');
      await empresa524.click();
      empresaSelecionada = '524 PARTICIPACOES';
    } else if (await empresaBrava.isVisible({ timeout: 2000 }).catch(() => false)) {
      console.log('   Encontrada: BRAVA ENERGIA');
      await empresaBrava.click();
      empresaSelecionada = 'BRAVA ENERGIA';
    } else {
      // Tentar clicar na primeira empresa com nome visível
      const primeiraEmpresa = page.locator('[style*="companyCard"], [class*="company"]').first();
      await primeiraEmpresa.click().catch(() => {});
      empresaSelecionada = 'Primeira disponível';
    }
    
    await page.waitForTimeout(2000);
    console.log(`✅ Empresa selecionada: ${empresaSelecionada}`);
    
    await page.screenshot({ path: 'test-results/s2500-02-empresa-selecionada.png', fullPage: true });
    
    // ========================================================================
    // VERIFICAR SE TEM FUNCIONÁRIOS
    // ========================================================================
    console.log('\n👤 VERIFICANDO FUNCIONÁRIOS...');
    
    // Aguardar tabela de funcionários carregar
    await page.waitForTimeout(2000);
    
    // Procurar botão S-2500 (cada funcionário tem um)
    const botoesS2500 = page.locator('button:has-text("S-2500"), button:has-text("2500")');
    const countBotoes = await botoesS2500.count();
    console.log(`   Encontrados ${countBotoes} botões S-2500`);
    
    if (countBotoes === 0) {
      console.log('❌ Nenhum funcionário com botão S-2500 encontrado!');
      await page.screenshot({ path: 'test-results/s2500-sem-funcionarios.png', fullPage: true });
      
      // Tentar ver o que tem na página
      const textoBody = await page.locator('body').textContent();
      console.log('   Conteúdo da página:', textoBody.substring(0, 500));
      return;
    }
    
    // Pegar info do funcionário
    const tabelaFunc = page.locator('table tbody tr').first();
    const cpfFunc = await tabelaFunc.locator('td').first().textContent().catch(() => 'CPF?');
    const nomeFunc = await tabelaFunc.locator('td').nth(1).textContent().catch(() => 'Nome?');
    console.log(`   Funcionário: ${nomeFunc} (${cpfFunc})`);
    
    // ========================================================================
    // CLICAR NO BOTÃO S-2500 DO PRIMEIRO FUNCIONÁRIO
    // ========================================================================
    console.log('\n📝 CLICANDO EM S-2500...');
    
    const btnS2500 = botoesS2500.first();
    await btnS2500.click();
    await page.waitForTimeout(2000);
    
    await page.screenshot({ path: 'test-results/s2500-03-modal-processo.png', fullPage: true });
    
    // Pode aparecer modal de rascunhos - clicar em "Novo" ou continuar
    const btnNovo = page.locator('button:has-text("Novo"), button:has-text("Criar Novo"), button:has-text("+ Novo")').first();
    if (await btnNovo.isVisible({ timeout: 3000 }).catch(() => false)) {
      console.log('   Modal de rascunhos - clicando em Novo...');
      await btnNovo.click();
      await page.waitForTimeout(2000);
    }
    
    await page.screenshot({ path: 'test-results/s2500-04-step1-inicio.png', fullPage: true });
    
    // ========================================================================
    // FUNÇÃO AUXILIAR: MAPEAR CAMPOS DE UM STEP
    // ========================================================================
    async function mapearCamposDoStep(stepNum) {
      console.log(`\n📋 STEP ${stepNum}...`);
      await page.waitForTimeout(1000);
      await page.screenshot({ path: `test-results/s2500-step${stepNum}.png`, fullPage: true });
      
      const campos = [];
      
      // Mapear inputs
      const inputs = await page.locator('input:visible').all();
      for (const input of inputs) {
        const name = await input.getAttribute('name').catch(() => '');
        const id = await input.getAttribute('id').catch(() => '');
        const value = await input.inputValue().catch(() => '');
        const type = await input.getAttribute('type').catch(() => 'text');
        const placeholder = await input.getAttribute('placeholder').catch(() => '');
        
        const identificador = name || id || placeholder || 'input_sem_nome';
        
        if (!value || value.trim() === '') {
          campos.push({ tipo: 'input', nome: identificador, type });
          console.log(`   ❌ INPUT VAZIO: ${identificador} (type=${type})`);
        } else {
          console.log(`   ✅ OK: ${identificador} = "${value.substring(0, 30)}"`);
        }
      }
      
      // Mapear selects
      const selects = await page.locator('select:visible').all();
      for (const sel of selects) {
        const name = await sel.getAttribute('name').catch(() => '');
        const id = await sel.getAttribute('id').catch(() => '');
        const value = await sel.inputValue().catch(() => '');
        
        const identificador = name || id || 'select_sem_nome';
        
        if (!value || value === '' || value === 'null' || value === 'undefined') {
          campos.push({ tipo: 'select', nome: identificador });
          console.log(`   ❌ SELECT VAZIO: ${identificador}`);
        } else {
          console.log(`   ✅ SELECT OK: ${identificador} = "${value}"`);
        }
      }
      
      // Mapear textareas
      const textareas = await page.locator('textarea:visible').all();
      for (const ta of textareas) {
        const name = await ta.getAttribute('name').catch(() => '');
        const id = await ta.getAttribute('id').catch(() => '');
        const value = await ta.inputValue().catch(() => '');
        
        const identificador = name || id || 'textarea_sem_nome';
        
        if (!value || value.trim() === '') {
          campos.push({ tipo: 'textarea', nome: identificador });
          console.log(`   ❌ TEXTAREA VAZIO: ${identificador}`);
        }
      }
      
      return campos;
    }
    
    // ========================================================================
    // PERCORRER STEPS
    // ========================================================================
    
    // STEP 1
    camposVazios.step1 = await mapearCamposDoStep(1);
    
    // Botão próximo
    let btnNext = page.locator('button:has-text("Próximo"), button:has-text("Next"), button:has-text("Avançar"), button:has-text("Continuar")').first();
    
    if (await btnNext.isVisible({ timeout: 2000 }).catch(() => false)) {
      await btnNext.click();
      await page.waitForTimeout(2000);
      
      // STEP 2
      camposVazios.step2 = await mapearCamposDoStep(2);
      
      if (await btnNext.isVisible({ timeout: 2000 }).catch(() => false)) {
        await btnNext.click();
        await page.waitForTimeout(2000);
        
        // STEP 3
        camposVazios.step3 = await mapearCamposDoStep(3);
        
        if (await btnNext.isVisible({ timeout: 2000 }).catch(() => false)) {
          await btnNext.click();
          await page.waitForTimeout(2000);
          
          // STEP 4
          camposVazios.step4 = await mapearCamposDoStep(4);
          
          if (await btnNext.isVisible({ timeout: 2000 }).catch(() => false)) {
            await btnNext.click();
            await page.waitForTimeout(2000);
            
            // STEP 5
            camposVazios.step5 = await mapearCamposDoStep(5);
            
            if (await btnNext.isVisible({ timeout: 2000 }).catch(() => false)) {
              await btnNext.click();
              await page.waitForTimeout(2000);
              
              // STEP 6
              camposVazios.step6 = await mapearCamposDoStep(6);
              
              if (await btnNext.isVisible({ timeout: 2000 }).catch(() => false)) {
                await btnNext.click();
                await page.waitForTimeout(2000);
                
                // STEP 7
                camposVazios.step7 = await mapearCamposDoStep(7);
                
                if (await btnNext.isVisible({ timeout: 2000 }).catch(() => false)) {
                  await btnNext.click();
                  await page.waitForTimeout(2000);
                  
                  // STEP 8
                  camposVazios.step8 = await mapearCamposDoStep(8);
                }
              }
            }
          }
        }
      }
    }
    
    // ========================================================================
    // RESUMO FINAL
    // ========================================================================
    console.log('\n' + '='.repeat(70));
    console.log('📊 RESUMO - CAMPOS VAZIOS POR STEP');
    console.log('='.repeat(70));
    
    let total = 0;
    
    for (let i = 1; i <= 8; i++) {
      const step = camposVazios[`step${i}`];
      if (step && step.length > 0) {
        console.log(`\n🔹 STEP ${i}: ${step.length} campos vazios`);
        step.forEach(c => console.log(`   - [${c.tipo}] ${c.nome}${c.type ? ` (${c.type})` : ''}`));
        total += step.length;
      } else if (step) {
        console.log(`\n✅ STEP ${i}: Todos os campos preenchidos!`);
      }
    }
    
    console.log('\n' + '='.repeat(70));
    console.log(`📊 TOTAL: ${total} campos vazios encontrados`);
    console.log('='.repeat(70));
    
    await page.screenshot({ path: 'test-results/s2500-final.png', fullPage: true });
    
  });
});
