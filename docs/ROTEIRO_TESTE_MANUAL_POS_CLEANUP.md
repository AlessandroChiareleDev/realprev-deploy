# Roteiro de Teste Manual — Pós-Cleanup S-2500

> **Data**: 09/03/2026  
> **Contexto**: Após limpeza completa do sistema legado (Fases 0-5)  
> **URLs**: Backend `http://localhost:8001` | Frontend `http://localhost:3001`  
> **Login**: Usuário `Xande` / Senha `1234`

---

## 🔑 1. Login e Autenticação

| # | Ação | Esperado | ✅/❌ |
|---|------|----------|-------|
| 1.1 | Abrir `http://localhost:3001` no navegador | Tela de login aparece | |
| 1.2 | Logar com `Xande` / `1234` | Redireciona para dashboard/home | |
| 1.3 | Tentar logar com senha errada | Mensagem de erro, não entra | |

---

## 📋 2. Listagem de Processos S-2500

| # | Ação | Esperado | ✅/❌ |
|---|------|----------|-------|
| 2.1 | Navegar para a tela de processos S-2500 | Lista com 9 processos carregados | |
| 2.2 | Verificar se cada processo mostra CPF do trabalhador | CPF visível na lista | |
| 2.3 | Verificar se cada processo mostra nº do processo trabalhista | Nº visível | |

---

## ✏️ 3. Abrir/Editar Processo Existente (Wizard S-2500)

Escolha qualquer processo da lista e abra para edição.

### Step 1 — Informações do Evento
| # | Ação | Esperado | ✅/❌ |
|---|------|----------|-------|
| 3.1 | Campos `indRetif`, `tpAmb`, `procEmi`, `verProc` preenchidos | Valores carregados do banco | |
| 3.2 | Alterar `tpAmb` e voltar | Valor persiste entre steps | |

### Step 2 — Empregador
| # | Ação | Esperado | ✅/❌ |
|---|------|----------|-------|
| 3.3 | Campo `tpInsc` mostra tipo (CNPJ=1 ou CPF=2) | Valor correto | |
| 3.4 | Campo `nrInsc` mostra CNPJ/CPF | Formato válido | |

### Step 3 — Dados do Processo
| # | Ação | Esperado | ✅/❌ |
|---|------|----------|-------|
| 3.5 | `nrProcTrab` preenchido (ex: 0012604-07.2022.5.15.0122) | Número correto | |
| 3.6 | `origem` (1=Justiça do Trabalho, 2=CCP, etc.) | Valor válido | |
| 3.7 | `dtSentenca` preenchido | Data válida | |

### Step 4 — Trabalhador
| # | Ação | Esperado | ✅/❌ |
|---|------|----------|-------|
| 3.8 | `cpfTrab` preenchido | CPF válido | |
| 3.9 | `nmTrab` preenchido | Nome completo | |
| 3.10 | `dtNascto` preenchido | Data válida | |

### Step 5 — Contrato (mais complexo)
| # | Ação | Esperado | ✅/❌ |
|---|------|----------|-------|
| 3.11 | Informações do contrato carregadas | Campos preenchidos | |
| 3.12 | Se tiver remunerações/períodos, exibir na tela | Dados visíveis | |
| 3.13 | Adicionar/remover item (se funcionalidade existir) | Atualiza sem erro | |

### Step 6-7 — Revisão
| # | Ação | Esperado | ✅/❌ |
|---|------|----------|-------|
| 3.14 | Tela de revisão mostra resumo dos dados | Dados corretos | |
| 3.15 | Nenhum campo mostra `undefined` ou `null` | Tudo formatado | |

### Step 8 — Geração XML
| # | Ação | Esperado | ✅/❌ |
|---|------|----------|-------|
| 3.16 | Clicar em "Gerar XML" | XML gerado com sucesso | |
| 3.17 | XML mostrado na tela / disponível para download | Conteúdo XML visível | |
| 3.18 | XML contém tags `<evtProcTrab>`, `<ideEvento>`, `<ideTrab>` | Tags presentes | |

---

## 🆕 4. Criar Novo Processo S-2500

| # | Ação | Esperado | ✅/❌ |
|---|------|----------|-------|
| 4.1 | Clicar em "Novo Processo" / botão de criar | Wizard abre vazio | |
| 4.2 | Preencher Step 1: tpAmb=2 (Produção Restrita), procEmi=1 | Salva e avança | |
| 4.3 | Preencher Step 2: tpInsc=1, nrInsc=95591723000119 | Salva e avança | |
| 4.4 | Preencher Step 3: nrProcTrab=0001234-56.2024.5.02.0001, origem=1 | Salva e avança | |
| 4.5 | Preencher Step 4: cpfTrab=12345678909, nmTrab=TESTE, dtNascto=01/01/1990 | Salva e avança | |
| 4.6 | Preencher Step 5: tpContr=1, indContr=S | Salva e avança | |
| 4.7 | Revisar nos Steps 6-7 | Dados corretos | |
| 4.8 | Gerar XML no Step 8 | XML gerado sem erro | |

---

## 🔄 5. Funcionalidades Cruzadas

| # | Ação | Esperado | ✅/❌ |
|---|------|----------|-------|
| 5.1 | Navegar entre steps (Próximo/Anterior) | Dados persistem em cada step | |
| 5.2 | Sair do wizard e voltar ao processo | Dados salvos permanecem | |
| 5.3 | Recarregar a página (F5) durante edição | Dados recuperados do banco | |

---

## 🏥 6. Health & Endpoints de API (via navegador ou Postman)

Acesse esses URLs direto no navegador:

| # | URL | Esperado | ✅/❌ |
|---|-----|----------|-------|
| 6.1 | `http://localhost:8001/health` | `{"status":"ok","database":"ok","timestamp":"..."}` | |
| 6.2 | `http://localhost:8001/docs` | Swagger UI (documentação automática FastAPI) | |
| 6.3 | `http://localhost:8001/monitor/stats` | Métricas do sistema (uptime, db size, etc.) | |

---

## 📊 7. S-2501 Não Afetado

> Verificar que o módulo S-2501 (tributos) continua funcionando normalmente.

| # | Ação | Esperado | ✅/❌ |
|---|------|----------|-------|
| 7.1 | Navegar para tela de S-2501 | Tela carrega sem erro | |
| 7.2 | Listar cálculos/tributos existentes | Dados aparecem | |
| 7.3 | Gerar XML S-2501 de um registro existente | XML gerado | |

---

## ⚠️ 8. Testes Negativos (coisas que NÃO devem acontecer)

| # | Verificação | Esperado | ✅/❌ |
|---|-------------|----------|-------|
| 8.1 | Console do navegador (F12) sem erros JavaScript | Sem erros vermelhos | |
| 8.2 | Nenhuma menção a "draft" ou "autosave" visível na UI | Termos removidos | |
| 8.3 | Swagger (`/docs`) não mostra rota `generate_s2500_xml_from_draft` | Rota inexistente | |
| 8.4 | Abrir DevTools > Network ao gerar XML: requisição não vai para `/api/s2500/draft/save` | Rota legada não é chamada | |

---

## 🛠️ 9. Teste Rápido via Terminal (Opcional)

Se quiser testar via PowerShell sem abrir navegador:

```powershell
# Login
$token = (Invoke-RestMethod -Method POST -Uri http://localhost:8001/token -Body @{username="Xande";password="1234"}).access_token

# Listar processos
Invoke-RestMethod -Uri http://localhost:8001/api/s2500/drafts -Headers @{Authorization="Bearer $token"}

# Carregar processo 1
Invoke-RestMethod -Uri http://localhost:8001/api/s2500/draft/1 -Headers @{Authorization="Bearer $token"}

# Gerar XML do processo 1
Invoke-RestMethod -Method POST -Uri http://localhost:8001/api/s2500/generate/1 -Headers @{Authorization="Bearer $token"}

# Health
Invoke-RestMethod http://localhost:8001/health
```

---

## ✅ Checklist Final

- [ ] Login funciona
- [ ] Listagem de processos OK
- [ ] Abrir processo existente carrega todos os dados
- [ ] Navegar entre steps sem perder dados
- [ ] Gerar XML funciona
- [ ] Criar novo processo funciona
- [ ] S-2501 não foi afetado
- [ ] Nenhum erro no console do navegador
- [ ] Swagger (/docs) acessível e sem rotas legadas

---

*Roteiro criado após cleanup Fases 0-5 (remoção de S2500Draft, EsocialEvent, autosave, draft functions)*
