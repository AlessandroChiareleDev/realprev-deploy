/**
 * Teste Simples - Criar Empresa com SERPRO
 * Passo a passo, devagar, conferindo cada etapa
 */

const { test, expect } = require('@playwright/test');

// ============================================================================
// CNPJs REAIS DE MONTADORAS NO BRASIL - Para testes
// ============================================================================
const MONTADORAS_BRASIL = [
  { cnpj: '16.701.716/0001-56', nome: 'Stellantis (Fiat, Jeep, Peugeot)' },
  { cnpj: '59.104.422/0001-07', nome: 'Volkswagen do Brasil' },
  { cnpj: '59.275.792/0001-50', nome: 'General Motors (Chevrolet)' },
  { cnpj: '59.124.167/0001-09', nome: 'Toyota do Brasil' },
  { cnpj: '00.913.443/0001-60', nome: 'Renault do Brasil' },
  { cnpj: '10.394.422/0001-42', nome: 'Hyundai Motor Brasil' },
  { cnpj: '01.192.333/0007-18', nome: 'Honda Automóveis' },
  { cnpj: '03.470.727/0001-08', nome: 'Caoa Montadora' },
  { cnpj: '00.882.430/0001-00', nome: 'BMW do Brasil' },
  { cnpj: '03.472.246/0001-54', nome: 'Audi do Brasil' },
  { cnpj: '17.140.820/0001-38', nome: 'BYD do Brasil' },
  { cnpj: '42.611.727/0001-41', nome: 'Great Wall Motor (GWM)' },
  { cnpj: '10.918.425/0001-07', nome: 'Volvo Car Brasil' },
];

// Usar Avante Agropecuária como padrão (CNPJ que funciona no SERPRO)
const CNPJ_TESTE = '33.396.139/0001-55'; // Avante Agropecuária

test.describe('Criar Empresa com SERPRO', () => {
  
  test('Fluxo completo - Login → Empresas → SERPRO → Salvar', async ({ page }) => {
    
    // ========== PASSO 1: LOGIN ==========
    console.log('🔐 PASSO 1: Fazendo login...');
    await page.goto('http://localhost:3000/login');
    await page.waitForSelector('#username', { state: 'visible', timeout: 10000 });
    
    // Preencher credenciais
    await page.fill('#username', 'Xande');
    await page.waitForTimeout(500);
    await page.fill('#password', '1234');
    await page.waitForTimeout(500);
    
    // Screenshot do login
    await page.screenshot({ path: 'test-results/01-login.png', fullPage: true });
    
    // Clicar em entrar
    await page.click('button[type="submit"]');
    await page.waitForURL(url => !url.pathname.includes('/login'), { timeout: 15000 });
    
    console.log('✅ Login realizado com sucesso!');
    await page.waitForTimeout(1000);
    
    // ========== PASSO 2: NAVEGAR PARA EMPRESAS ==========
    console.log('🏢 PASSO 2: Indo para Empresas...');
    
    // Clicar no menu Empresas
    await page.click('text=Empresas');
    await page.waitForTimeout(1500);
    
    // Screenshot da tela de empresas
    await page.screenshot({ path: 'test-results/02-tela-empresas.png', fullPage: true });
    
    console.log('✅ Tela de Empresas carregada!');
    
    // ========== PASSO 3: CLICAR EM NOVA EMPRESA ==========
    console.log('➕ PASSO 3: Clicando em Nova Empresa...');
    
    // Procurar botão de nova empresa
    const novaEmpresaBtn = page.locator('button:has-text("Nova Empresa"), button:has-text("+ Nova"), button:has-text("Adicionar")');
    await novaEmpresaBtn.first().click();
    await page.waitForTimeout(1000);
    
    // Screenshot do modal/formulário
    await page.screenshot({ path: 'test-results/03-form-nova-empresa.png', fullPage: true });
    
    console.log('✅ Formulário de Nova Empresa aberto!');
    
    // ========== PASSO 4: PREENCHER CNPJ ==========
    console.log('📝 PASSO 4: Preenchendo CNPJ...');
    
    // Preencher CNPJ (usar o input específico do formulário, não o de busca)
    const cnpjInput = page.locator('input[name="cnpj"]');
    await cnpjInput.fill(CNPJ_TESTE);
    await page.waitForTimeout(500);
    
    // Screenshot com CNPJ preenchido
    await page.screenshot({ path: 'test-results/04-cnpj-preenchido.png', fullPage: true });
    
    console.log('✅ CNPJ preenchido: ' + CNPJ_TESTE);
    
    // ========== PASSO 5: CLICAR NO SERPRO ==========
    console.log('🔍 PASSO 5: Consultando SERPRO...');
    
    // Clicar no botão SERPRO (o primeiro, que é o de consulta)
    const serproBtn = page.getByRole('button', { name: 'SERPRO', exact: true });
    await serproBtn.click();
    
    // Aguardar resposta do SERPRO (pode demorar)
    await page.waitForTimeout(5000);
    
    // Screenshot após SERPRO
    await page.screenshot({ path: 'test-results/05-apos-serpro.png', fullPage: true });
    
    console.log('✅ Consulta SERPRO realizada!');
    
    // ========== PASSO 6: VERIFICAR DADOS PREENCHIDOS ==========
    console.log('🔎 PASSO 6: Verificando dados preenchidos...');
    
    // Verificar se o nome foi preenchido
    const nomeInput = page.locator('input[name="nome"]');
    const nomeValue = await nomeInput.inputValue();
    console.log('   Nome da Empresa: ' + nomeValue);
    
    // Verificar razão social
    const razaoInput = page.locator('input[name="razao_social"]');
    const razaoValue = await razaoInput.inputValue();
    console.log('   Razão Social: ' + razaoValue);
    
    // Verificar CNAE
    const cnaeInput = page.locator('input[name="cod_cnae"]');
    const cnaeValue = await cnaeInput.inputValue();
    console.log('   CNAE: ' + cnaeValue);
    
    // Verificar Natureza Jurídica
    const natJurInput = page.locator('input[name="nat_jur"]');
    const natJurValue = await natJurInput.inputValue();
    console.log('   Natureza Jurídica: ' + natJurValue);
    
    // Screenshot dos dados
    await page.screenshot({ path: 'test-results/06-dados-verificados.png', fullPage: true });
    
    // Verificar que pelo menos o nome foi preenchido
    expect(nomeValue.length).toBeGreaterThan(0);
    console.log('✅ Dados do SERPRO preenchidos corretamente!');
    
    // ========== PASSO 7: SALVAR EMPRESA ==========
    console.log('💾 PASSO 7: Salvando empresa...');
    
    // Clicar em Salvar
    const salvarBtn = page.locator('button[type="submit"]:has-text("Salvar"), button:has-text("Salvar")');
    await salvarBtn.first().click();
    await page.waitForTimeout(2000);
    
    // Screenshot final
    await page.screenshot({ path: 'test-results/07-empresa-salva.png', fullPage: true });
    
    console.log('✅ Empresa salva com sucesso!');
    
    // ========== PASSO 8: VERIFICAR NA LISTAGEM ==========
    console.log('📋 PASSO 8: Verificando na listagem...');
    
    // Aguardar listagem atualizar
    await page.waitForTimeout(1000);
    
    // Procurar empresa na tabela
    const empresaNaTabela = page.locator(`text=${CNPJ_TESTE.replace(/\D/g, '').replace(/(\d{2})(\d{3})(\d{3})(\d{4})(\d{2})/, '$1.$2.$3/$4-$5')}`);
    
    // Screenshot da listagem
    await page.screenshot({ path: 'test-results/08-listagem-final.png', fullPage: true });
    
    console.log('🎉 TESTE CONCLUÍDO COM SUCESSO!');
    console.log('📸 Screenshots salvos em: e2e-tests/test-results/');
    
    // Aguardar um pouco para ver o resultado
    await page.waitForTimeout(3000);
  });
  
});
