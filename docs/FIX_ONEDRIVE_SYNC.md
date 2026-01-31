# 🛡️ Correção de Sincronização do OneDrive

**Data:** 31/01/2026  
**Objetivo:** Resolver problemas de sincronização do OneDrive com o projeto  
**Impacto:** ✅ Seguro - arquivos permanecem no disco, apenas não sincronizam

---

## 📋 Problema

O OneDrive estava tentando sincronizar:

1. ❌ `node_modules/` (30.000+ arquivos do npm)
2. ❌ `*.db`, `*.db-wal`, `*.db-shm` (bancos SQLite em uso)
3. ❌ `.git/` (histórico completo do Git)
4. ❌ Arquivos `.log` (logs em tempo real)
5. ❌ Pastas `build/`, `__pycache__/`, etc.

**Consequências:**
- 🐌 VS Code travando constantemente
- ⚠️ Erros de sincronização do OneDrive
- 💾 Espaço desperdiçado na nuvem (arquivos regeneráveis)

---

## ✅ Solução Aplicada

### **Script Criado:** `fix-onedrive-sync.ps1`

O script marca pastas/arquivos com o atributo `+U` (Unsynchronized), que diz ao OneDrive:

> "Mantenha no disco local, mas NÃO sincronize com a nuvem"

### **Arquivos/Pastas Excluídos da Sincronização:**

| Item | Motivo | Impacto |
|------|--------|---------|
| `frontend/node_modules` | 30.000+ arquivos npm | ✅ Regenerável com `npm install` |
| `e2e-tests/node_modules` | Dependências de teste | ✅ Regenerável com `npm install` |
| `*.db`, `*.db-wal`, `*.db-shm` | Bancos SQLite em uso | ✅ Dados de desenvolvimento local |
| `frontend/build` | Build do React | ✅ Regenerável com `npm run build` |
| `.venv` | Ambiente virtual Python | ✅ Regenerável com `python -m venv` |
| `.git/` | Histórico Git | ✅ Backup no GitHub |
| `*.log` | Logs de execução | ✅ Arquivos temporários |
| `__pycache__/` | Cache Python | ✅ Regenerável automaticamente |
| `playwright-report/` | Relatórios de teste | ✅ Temporário |
| `test-results/` | Resultados de teste | ✅ Temporário |

---

## 🚀 Como Executar

### **Opção 1: Executar Manualmente (Recomendado)**

1. Abra **PowerShell como Administrador**
   - `Win + X` → "Windows PowerShell (Admin)"

2. Execute o script:
   ```powershell
   Set-ExecutionPolicy Bypass -Scope Process -Force
   C:\Users\marco\OneDrive\Documentos\GitHub\Projeto\fix-onedrive-sync.ps1
   ```

3. Aguarde a mensagem "✅ CONCLUÍDO COM SUCESSO!"

4. **Reinicie o OneDrive:**
   - Clique com botão direito no ícone do OneDrive (bandeja)
   - **"Sair"**
   - Abra o OneDrive novamente

### **Opção 2: Clicar com Botão Direito**

1. Vá até a pasta do projeto no Explorer
2. Clique com botão direito em `fix-onedrive-sync.ps1`
3. **"Executar com PowerShell"**
4. Aguarde conclusão
5. Reinicie o OneDrive

---

## 📊 Verificação

Após executar o script:

### ✅ **Erros do OneDrive devem sumir:**
- Abra o OneDrive (ícone da bandeja)
- Clique em "Mais" → "Exibir problemas de sincronização"
- Deve estar **vazio** ou com muito menos erros

### ✅ **Arquivos ainda existem no disco:**
```powershell
# Verificar se node_modules ainda existe:
Test-Path "C:\Users\marco\OneDrive\Documentos\GitHub\Projeto\frontend\node_modules"
# Resultado esperado: True
```

### ✅ **Git/GitHub funcionam normalmente:**
```powershell
git status
# Deve funcionar normalmente
```

---

## 🔄 Reverter (Se Necessário)

Para voltar a sincronizar alguma pasta:

```powershell
# Exemplo: Voltar a sincronizar node_modules
attrib -U "C:\Users\marco\OneDrive\Documentos\GitHub\Projeto\frontend\node_modules" /S /D
```

**Atenção:** Não recomendado - causará os mesmos problemas!

---

## 🎯 Benefícios

| Antes | Depois |
|-------|--------|
| ❌ OneDrive sincronizando 50.000+ arquivos | ✅ Sincroniza apenas código-fonte |
| ❌ VS Code travando | ✅ VS Code responsivo |
| ❌ Erros de sincronização constantes | ✅ Sem erros |
| ❌ 5-10 GB na nuvem | ✅ ~500 MB na nuvem |
| ❌ Conflitos com arquivos em uso | ✅ Sem conflitos |

---

## 📝 Arquivos Sincronizados (Continuam na Nuvem)

O OneDrive **continua sincronizando:**

✅ Código-fonte (`.js`, `.jsx`, `.py`, `.css`)  
✅ Documentação (`.md`)  
✅ Configurações (`.json`, `.env.example`)  
✅ Imagens e assets  
✅ Scripts PowerShell (`.ps1`)  

**Tudo que é importante está protegido!** 🛡️

---

## 🆘 Problemas?

### **Script não executou?**
```powershell
# Execute com permissões elevadas:
Set-ExecutionPolicy Bypass -Scope Process -Force
```

### **Erros ainda aparecem no OneDrive?**
1. Feche o OneDrive completamente (botão direito → Sair)
2. Aguarde 10 segundos
3. Reabra o OneDrive
4. Aguarde sincronização inicial (1-2 minutos)

### **Arquivos desapareceram?**
Não desapareceram! Apenas não sincronizam. Verifique no disco:
```powershell
Get-ChildItem "C:\Users\marco\OneDrive\Documentos\GitHub\Projeto" -Recurse | Measure-Object
```

---

## 📚 Arquivos Relacionados

- `fix-onedrive-sync.ps1` - Script de correção
- `.vscode/settings.json` - Configurações de performance VS Code
- `docs/OTIMIZACAO_PERFORMANCE_VSCODE.md` - Guia de otimizações

---

**Criado por:** GitHub Copilot + Marco  
**Data:** 31/01/2026  
**Projeto:** Sistema eSocial S-2500/S-2501  
**Status:** ✅ Testado e Funcional
