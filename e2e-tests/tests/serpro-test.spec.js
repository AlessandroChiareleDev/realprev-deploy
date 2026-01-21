/**
 * Teste SERPRO - CPF e CNPJ
 */

const { test, expect } = require('@playwright/test');

// Login helper
async function login(page) {
  await page.goto('/login');
  await page.waitForSelector('#username', { state: 'visible', timeout: 10000 });
  await page.fill('#username', 'Xande');
  await page.fill('#password', '1234');
  await page.click('button[type="submit"]');
  await page.waitForURL(url => !url.pathname.includes('/login'), { timeout: 15000 });
  
  // Aguardar carregar e clicar no fullscreen do app se existir
  await page.waitForTimeout(1000);
  const fullscreenBtn = page.locator('button:has-text("Fullscreen"), button[title*="fullscreen"], button[title*="Fullscreen"], .fullscreen-btn, [data-testid="fullscreen"]');
  if (await fullscreenBtn.count() > 0) {
    await fullscreenBtn.first().click();
    await page.waitForTimeout(500);
  }
}

test.describe('SERPRO Integration', () => {
  
  test('Consulta CPF 17453596726 - Funcionarios', async ({ page }) => {
    await login(page);
    
    // Navegar para Funcionários
    await page.click('text=Funcionários');
    await page.waitForURL('/employees');
    
    // Clicar em Novo
    await page.click('button:has-text("Novo"), button:has-text("+")');
    await page.waitForTimeout(500);
    
    // Preencher CPF
    await page.fill('input[name="cpf"], input[placeholder*="CPF"]', '174.535.967-26');
    
    // Clicar no botão de consulta SERPRO (buscar, lupa, ou similar)
    const serproBtn = page.locator('button:has-text("SERPRO"), button:has-text("Consultar"), button:has-text("Buscar"), button[title*="SERPRO"], .serpro-btn, [data-testid="serpro-btn"]');
    
    if (await serproBtn.count() > 0) {
      await serproBtn.first().click();
      await page.waitForTimeout(3000);
      
      // Verificar se nome foi preenchido
      const nomeInput = page.locator('input[name="nome"], input[placeholder*="Nome"]');
      const nomeValue = await nomeInput.inputValue();
      
      console.log('Nome retornado:', nomeValue);
      expect(nomeValue).not.toBe('');
    } else {
      console.log('Botão SERPRO não encontrado - verificar interface');
    }
    
    // Screenshot do resultado
    await page.screenshot({ path: 'test-results/cpf-result.png' });
  });

  test('Consulta CNPJ 33396139000155 - Empresas', async ({ page }) => {
    await login(page);
    
    // Navegar para Empresas
    await page.click('text=Empresas');
    await page.waitForURL('/companies');
    
    // Clicar em Nova Empresa
    await page.click('button:has-text("Nova"), button:has-text("+")');
    await page.waitForTimeout(500);
    
    // Preencher CNPJ
    await page.fill('input[name="cnpj"], input[placeholder*="CNPJ"]', '33.396.139/0001-55');
    
    // Clicar no botão de consulta SERPRO
    const serproBtn = page.locator('button:has-text("SERPRO"), button:has-text("Consultar"), button:has-text("Buscar"), button[title*="SERPRO"], .serpro-btn, [data-testid="serpro-btn"]');
    
    if (await serproBtn.count() > 0) {
      await serproBtn.first().click();
      await page.waitForTimeout(3000);
      
      // Verificar se razão social foi preenchida
      const razaoInput = page.locator('input[name="razao_social"], input[placeholder*="Razão"]');
      const razaoValue = await razaoInput.inputValue();
      
      console.log('Razão Social retornada:', razaoValue);
      expect(razaoValue).not.toBe('');
      
      // Verificar CNAE
      const cnaeInput = page.locator('input[name="cod_cnae"], input[placeholder*="CNAE"]');
      if (await cnaeInput.count() > 0) {
        const cnaeValue = await cnaeInput.inputValue();
        console.log('CNAE:', cnaeValue);
      }
      
      // Verificar Natureza Jurídica
      const natJurInput = page.locator('input[name="nat_jur"], input[placeholder*="Natureza"]');
      if (await natJurInput.count() > 0) {
        const natJurValue = await natJurInput.inputValue();
        console.log('Natureza Juridica:', natJurValue);
      }
    } else {
      console.log('Botão SERPRO não encontrado - verificar interface');
    }
    
    // Screenshot do resultado
    await page.screenshot({ path: 'test-results/cnpj-result.png' });
  });

});
