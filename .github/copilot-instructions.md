# Copilot Custom Instructions - Sistema eSocial S-2500/S-2501

Este projeto usa o **Antigravity Kit** para desenvolvimento assistido por IA.

## 📋 Projeto

- **Nome**: Sistema eSocial S-2500/S-2501
- **Propósito**: Processar eventos trabalhistas (processos judiciais, decisões, tributos)
- **Stack**: React 19 + MUI 7 (Frontend) | FastAPI + Python 3.13 (Backend) | SQLite + SQLAlchemy (Database) | Playwright (E2E)
- **Eventos**: 
  - **S-2500**: Processo Trabalhista (entrada de dados do processo judicial)
  - **S-2501**: Informações de Tributos (cálculos e pagamentos)

## 🏗️ Estrutura do Projeto

```
frontend/           → React 19 + MUI 7 (CRA/react-scripts)
  src/components/wizard/  → Steps do Wizard S-2500 (8 steps)
python-backend/     → FastAPI + SQLAlchemy + SQLite
e2e-tests/          → Testes Playwright
  tests/            → Arquivos de teste .spec.js
docs/               → Documentação técnica
```

## ⚡ Comandos Principais

```bash
# Frontend
cd frontend && npm start            # Dev server :3001

# Backend  
cd python-backend && python main.py # API :8001

# Testes E2E
cd e2e-tests && npx playwright test # Rodar testes
npx playwright test --ui            # UI mode
npx playwright test --debug         # Debug mode
```

## 🎯 Regras de Código (Antigravity Kit)

### Quando trabalhar com código:
1. **LER** os arquivos em `.agent/agents/` para comportamento especializado
2. **APLICAR** skills de `.agent/skills/` baseado no contexto
3. **SEGUIR** workflows de `.agent/workflows/` para comandos /slash

### Agentes Recomendados para Este Projeto:

| Contexto | Agente | Uso |
|----------|--------|-----|
| Wizard Steps | `@frontend-specialist` | Componentes React, MUI |
| API FastAPI | `@backend-specialist` | Rotas, validações |
| Testes E2E | `@test-engineer` | Playwright, assertions |
| Bugs | `@debugger` | Investigação sistemática |
| Performance | `@performance-optimizer` | Otimização |
| Banco SQLite | `@database-architect` | Schemas, queries |

### Formato de Resposta com Agente:
```
🤖 **Aplicando conhecimento de `@agent-name`...**
[Resposta especializada]
```

## 🧪 Contexto Específico: Testes E2E S-2500

### Wizard S-2500 - 8 Steps:
1. **Step1EventInfo** - indRetif, tpAmb, procEmi, verProc
2. **Step2EmployerInfo** - tpInsc, nrInsc (CNPJ/CPF)
3. **Step3ProcessInfo** - origem, nrProcTrab, tpTrib, codVara, dtSentenca
4. **Step4WorkerInfo** - cpfTrab, nmTrab, dtNascto
5. **Step5ContractInfo** ⭐ - tpContr, indContr, matricula, codCateg, etc (MAIS COMPLEXO)
6. **Step6ReviewValidation** - Revisão dos dados
7. **Step7ReviewValidation** - Confirmação final
8. **Step8XMLGeneration** - Gerar XML eSocial

### Arquivo de Referência:
- `e2e-tests/PROMPT_TESTE_E2E_COMPLETO_S2500.md` - Documentação completa dos testes

### Padrão de Teste Playwright:
```javascript
test('TC001 - Descrição clara', async ({ page }) => {
  // 1. Setup/Navegação
  await page.goto('http://localhost:3001/s2500');
  
  // 2. Ação
  await page.fill('input[name="campo"]', 'valor');
  
  // 3. Asserção
  await expect(page.locator('...')).toBeVisible();
});
```

## 📏 Regras de Desenvolvimento

### React/Frontend:
- Usar MUI (Material-UI) para componentes
- Componentes funcionais com hooks
- TypeScript quando possível (.tsx)
- Evitar `any` - tipar corretamente

### Python/Backend:
- FastAPI com Pydantic models
- Async/await para operações I/O
- Validação de dados conforme XSD eSocial
- Documentação automática Swagger

### Testes Playwright:
- Seletores estáveis: `data-testid`, `name`, `role`
- Evitar seletores frágeis (CSS classes dinâmicas)
- Timeouts adequados para operações lentas
- Screenshots em falhas

## ✅ Checklist Antes de Modificar

- [ ] Verificar se feature/teste já existe
- [ ] Ler documentação relevante em `docs/`
- [ ] Validar contra XSD do eSocial se modificar XML
- [ ] Rodar testes após mudanças
- [ ] Não duplicar código existente

## 📚 Documentos Importantes

| Arquivo | Conteúdo |
|---------|----------|
| `docs/ANALISE_XSD_S2500_COMPLETA.md` | Estrutura XML S-2500 |
| `e2e-tests/DADOS_TESTE.md` | Dados de teste válidos |
| `MEGA_PLANO_FINAL_1.0.md` | Plano geral do projeto |
| `DOCUMENTACAO_TECNICA_ESOCIAL.md` | Documentação técnica completa v4.0 |

## 🔄 Workflows Úteis

```
/brainstorm - Ideias para nova feature
/debug - Investigar bug sistemáticamente  
/test - Criar/melhorar testes
/enhance - Otimizar código existente
/create - Implementar nova funcionalidade
```

## 🧪 TestSprite MCP Integration

Este projeto usa o **TestSprite MCP** para testes automatizados com IA.

### Como usar:
1. Arraste a pasta do projeto para o chat
2. Diga: `Help me test this project with TestSprite`

### Recursos do TestSprite:
- Geração automática de PRD (Product Requirements Document)
- Criação automática de planos de teste
- Execução de testes na nuvem
- Suporte a React, FastAPI, REST APIs

### Configuração:
- MCP Config: `.vscode/mcp.json`
- API Key: Obter em https://www.testsprite.com/dashboard/settings/apikey

---

*Projeto eSocial S-2500/S-2501 - Sistema de Eventos Trabalhistas*
*Antigravity Kit v2.0.0 + TestSprite MCP*
