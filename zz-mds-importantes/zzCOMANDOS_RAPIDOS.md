# ⚡ Comandos Rápidos - Sistema eSocial S-2500/S-2501

> **Ambiente**: Local (sem Docker)  
> **Atualizado**: 29/01/2026  
> **Documentação Completa**: [docs/DOCUMENTACAO_TECNICA_ESOCIAL.md](../docs/DOCUMENTACAO_TECNICA_ESOCIAL.md)

---

## 📋 EVENTOS DO SISTEMA

| Evento | Descrição | Banco |
|--------|-----------|-------|
| **S-2500** | Processo Trabalhista | MongoDB |
| **S-2501** | Tributos do Processo | SQLite |
| **S-2555** | Consolidação | SQLite |
| **S-3500** | Exclusão de Eventos | SQLite |
| **S-5501** | Retorno do Governo | SQLite |

---

## 🚀 INICIAR SISTEMA COMPLETO

```powershell
# Comando único para subir tudo
.\start-local.ps1
```

Isso inicia:
- ✅ MongoDB (serviço Windows)
- ✅ Backend FastAPI (porta 8001)
- ✅ Frontend React (porta 3000)

---

## 📦 COMANDOS INDIVIDUAIS

### 1️⃣ MongoDB
```powershell
# Ver status
Get-Service MongoDB

# Iniciar
Start-Service MongoDB

# Parar
Stop-Service MongoDB

# Reiniciar
Restart-Service MongoDB
```

### 2️⃣ Backend (FastAPI)
```powershell
# Terminal 1 - Iniciar Backend
cd python-backend
.\venv\Scripts\activate
python -m uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

### 3️⃣ Frontend (React)
```powershell
# Terminal 2 - Iniciar Frontend
cd frontend
npm start
```

---

## 🔗 URLs DO SISTEMA

| Serviço | URL | Descrição |
|---------|-----|-----------|
| **Frontend** | http://localhost:3000 | Interface React |
| **Backend** | http://localhost:8001 | API FastAPI |
| **Swagger** | http://localhost:8001/docs | Documentação API |
| **MongoDB** | mongodb://localhost:27017 | S-2500, Cache SERPRO |

### 🔄 Modo Fallback Inteligente

- ✅ **MongoDB disponível**: Sistema híbrido completo (S-2500 + S-2501)
- ⚠️ **MongoDB indisponível**: Sistema continua funcionando apenas com SQLite (S-2501)
- ⚡ **Timeout**: 2 segundos para detectar MongoDB ausente
- 🚀 **Startup não-bloqueante**: Backend inicia mesmo sem MongoDB

---

## 🔍 VERIFICAR STATUS

```powershell
# Verificar todas as portas do sistema
Get-NetTCPConnection -LocalPort 27017,8001,3000 -ErrorAction SilentlyContinue | Select-Object LocalPort, State

# Testar API do backend
Invoke-RestMethod -Uri "http://localhost:8001/status"

# Verificar MongoDB
Get-Service MongoDB
```

---

## 🛑 PARAR SISTEMA

```powershell
# Parar Frontend: Ctrl+C no terminal ou fechar janela

# Parar Backend: Ctrl+C no terminal ou fechar janela

# Parar MongoDB (opcional, pode deixar rodando)
Stop-Service MongoDB
```

### Matar processos forçadamente:
```powershell
# Matar todos os processos Node (Frontend)
Get-Process -Name "node" -ErrorAction SilentlyContinue | Stop-Process -Force

# Matar processo Python (Backend)
Get-Process -Name "python" -ErrorAction SilentlyContinue | Stop-Process -Force
```

---

## 🧪 TESTES E2E

```powershell
# Rodar testes Playwright
cd e2e-tests
npx playwright test

# Modo UI (visualizar testes)
npx playwright test --ui

# Modo Debug
npx playwright test --debug
```

---

## 📊 STATUS ATUAL

Execute para verificar se tudo está OK:

```powershell
Write-Host "`n=== STATUS DO SISTEMA ===" -ForegroundColor Cyan

# MongoDB
$mongo = Get-Service MongoDB -ErrorAction SilentlyContinue
if ($mongo.Status -eq 'Running') { 
    Write-Host "✅ MongoDB: Rodando" -ForegroundColor Green 
} else { 
    Write-Host "❌ MongoDB: Parado" -ForegroundColor Red 
}

# Backend
try { 
    $api = Invoke-RestMethod "http://localhost:8001/status" -TimeoutSec 2
    Write-Host "✅ Backend: Rodando (modo: $($api.mode))" -ForegroundColor Green
} catch { 
    Write-Host "❌ Backend: Parado" -ForegroundColor Red 
}

# Frontend
$frontend = Get-NetTCPConnection -LocalPort 3000 -ErrorAction SilentlyContinue
if ($frontend) { 
    Write-Host "✅ Frontend: Rodando" -ForegroundColor Green 
} else { 
    Write-Host "❌ Frontend: Parado" -ForegroundColor Red 
}
```

---

## 🔧 TROUBLESHOOTING

### Porta já em uso
```powershell
# Ver qual processo usa a porta
Get-NetTCPConnection -LocalPort 8001 | Select-Object OwningProcess
Get-Process -Id <PID>

# Matar processo
Stop-Process -Id <PID> -Force
```

### MongoDB não conecta
```powershell
# Verificar se está instalado
Get-Service MongoDB

# Verificar logs
Get-Content "C:\Program Files\MongoDB\Server\8.0\log\mongod.log" -Tail 50
```

### Backend não inicia
```powershell
# Verificar venv
Test-Path "python-backend\venv\Scripts\python.exe"

# Reinstalar dependências
cd python-backend
.\venv\Scripts\pip install -r requirements.txt
```

---

## 📁 ESTRUTURA DO PROJETO

```
Projeto/
├── start-local.ps1          # 🚀 Script principal (SEM Docker)
├── python-backend/
│   ├── main.py              # API FastAPI
│   ├── venv/                # Python virtual environment
│   ├── s2501.db             # SQLite (S-2501)
│   └── .env                 # Variáveis de ambiente
├── frontend/
│   ├── src/                 # Código React
│   └── package.json         # Dependências npm
└── e2e-tests/               # Testes Playwright
```

---

*Sistema eSocial S-2500/S-2501 - Modo Local (sem Docker)*
