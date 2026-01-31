# 🚀 Guia: Otimizações de Performance do VS Code

**Data:** 31/01/2026  
**Objetivo:** Resolver travamentos constantes do VS Code  
**Status:** ✅ Implementado

---

## 📋 Problema Identificado

O VS Code estava travando constantemente devido a:

1. **OneDrive sincronizando node_modules** (milhares de arquivos)
2. **Pylance indexando pastas enormes** (frontend + backend + e2e)
3. **97+ console.log() ativos** gerando logs gigantes no DevTools
4. **File watchers monitorando arquivos desnecessários**

---

## ✅ Soluções Implementadas

### **1. Configuração do VS Code** (`.vscode/settings.json`)

Criado arquivo de configuração que:

#### 📁 **Exclui pastas pesadas da indexação**
```json
"files.exclude": {
  "**/node_modules": true,    // Milhares de arquivos npm
  "**/__pycache__": true,     // Cache Python
  "**/.venv": true,           // Ambiente virtual Python
  "**/build": true,           // Build do React
  "**/playwright-report": true // Relatórios de teste
}
```

#### 🔍 **Exclui da busca global** (Ctrl+Shift+F)
```json
"search.exclude": {
  "**/node_modules": true,
  "**/*.log": true,           // Logs não precisam de busca
  "**/*.db": true             // Bancos SQLite
}
```

#### 📊 **Reduz uso de memória do Pylance**
```json
"python.analysis.indexing": false,
"python.analysis.memory.keepLibraryAst": false
```

### **2. Logger Inteligente** (`frontend/src/utils/logger.js`)

Criado utilitário para controlar logs:

```javascript
import logger from './utils/logger';

// Ao invés de console.log() direto:
logger.log('Mensagem');        // Só loga se DEBUG_MODE=true
logger.json('Label', objeto);  // Para JSONs grandes
logger.error('Erro');          // Erros sempre logam
```

**Controle via `.env.local`:**
```bash
REACT_APP_DEBUG_MODE=false  # Desabilita logs (produção)
REACT_APP_DEBUG_MODE=true   # Habilita logs (debug)
```

---

## 🔧 O Que Mudou?

### **Antes:**
- ✅ VS Code indexava `frontend/node_modules` (30.000+ arquivos)
- ✅ Pylance analisava `e2e-tests` desnecessariamente
- ✅ File watcher monitorava `.log`, `.db`, `.db-wal` em tempo real
- ✅ 97+ console.log() gerando JSONs gigantes no DevTools

### **Depois:**
- ✅ VS Code ignora pastas pesadas ⚡
- ✅ Pylance focado apenas no código Python relevante ⚡
- ✅ File watcher mais leve ⚡
- ✅ Logs controláveis por variável de ambiente ⚡

---

## 📊 Impacto no Projeto

| Aspecto | Status |
|---------|--------|
| **Localização do projeto** | 🟢 Sem mudanças - continua em `OneDrive\...\Projeto` |
| **Git/GitHub** | 🟢 Sem impacto - `.vscode/settings.json` é opcional |
| **Commits/Push/Pull** | 🟢 Funciona normalmente |
| **GitHub Desktop** | 🟢 Não percebe mudança |
| **Backend (FastAPI)** | 🟢 Roda normalmente |
| **Frontend (React)** | 🟢 Roda normalmente |
| **Testes E2E** | 🟢 Funcionam normalmente |
| **Colaboradores** | 🟢 Também terão melhor performance |

---

## 🎯 Como Usar

### **Modo Normal (Sem Logs)**
```bash
# Abra .env.local e configure:
REACT_APP_DEBUG_MODE=false
```

Reinicie o frontend:
```bash
cd frontend
npm start
```

### **Modo Debug (Com Logs)**
```bash
# Abra .env.local e configure:
REACT_APP_DEBUG_MODE=true
```

Reinicie o frontend para ver logs completos.

---

## 🔄 Aplicando as Mudanças

### **Imediato (Sem Reiniciar)**
✅ Configurações `.vscode/settings.json` aplicam **automaticamente** ao salvar

### **Logs de Debug**
Para ativar/desativar logs:
1. Edite `frontend/.env.local`
2. Mude `REACT_APP_DEBUG_MODE=true/false`
3. Reinicie o frontend: `Ctrl+C` → `npm start`

---

## 🛠️ Substituir console.log() por logger (Opcional)

**Exemplo de migração:**

### Antes:
```javascript
console.log('📦 ESTRUTURA COMPLETA:', JSON.stringify(data, null, 2));
console.log('Processo:', processo);
```

### Depois:
```javascript
import logger from './utils/logger';

logger.json('📦 ESTRUTURA COMPLETA', data);  // Só loga se DEBUG=true
logger.log('Processo:', processo);
```

**Benefício:** Logs desligam automaticamente em produção, evitando sobrecarga.

---

## ⚙️ Reverter Mudanças (Se Necessário)

### Desativar configuração VS Code:
```bash
# Simplesmente delete o arquivo:
del .vscode\settings.json
```

### Reativar logs completos:
```bash
# Edite frontend/.env.local:
REACT_APP_DEBUG_MODE=true
```

---

## 📚 Arquivos Criados/Modificados

| Arquivo | Ação | Descrição |
|---------|------|-----------|
| `.vscode/settings.json` | ✅ Criado | Configurações de performance VS Code |
| `frontend/.env.local` | ✅ Criado | Controle de logs de debug |
| `frontend/src/utils/logger.js` | ✅ Criado | Utilitário de logs inteligente |
| `docs/OTIMIZACAO_PERFORMANCE_VSCODE.md` | ✅ Criado | Este guia |

---

## 🎯 Resultados Esperados

Após aplicar as otimizações:

- ✅ **VS Code mais responsivo** (sem travamentos)
- ✅ **Menor uso de CPU/Memória**
- ✅ **Buscas mais rápidas** (Ctrl+Shift+F)
- ✅ **Intellisense mais ágil**
- ✅ **DevTools mais leve** (sem logs gigantes)

---

## 🆘 Problemas?

### **VS Code ainda trava?**
1. Feche todos os terminais (`Ctrl+Shift+P` → "Terminal: Kill All Terminals")
2. Recarregue o VS Code (`Ctrl+Shift+P` → "Reload Window")
3. Verifique se OneDrive está pausado (ícone da bandeja)

### **Logs não aparecem?**
Verifique `frontend/.env.local`:
```bash
REACT_APP_DEBUG_MODE=true
```

### **Configuração não aplicou?**
Recarregue o VS Code: `Ctrl+Shift+P` → "Reload Window"

---

## 📝 Notas

- **`.vscode/settings.json`** pode ser commitado (beneficia toda a equipe)
- **`.env.local`** NÃO deve ser commitado (é pessoal)
- **`logger.js`** pode ser usado em qualquer componente React

---

**Criado por:** GitHub Copilot + Marco  
**Data:** 31/01/2026  
**Projeto:** Sistema eSocial S-2500/S-2501
