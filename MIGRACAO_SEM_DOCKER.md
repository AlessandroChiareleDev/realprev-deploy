# 🚀 PLANO DE MIGRAÇÃO: Remover Docker do Desenvolvimento

**Data:** 2026-01-26  
**Autor:** Copilot + Xandao  
**Status:** PRONTO PARA EXECUTAR  
**Branch:** XandaoV5 (depois merge para main)

---

## 📋 RESUMO EXECUTIVO

Este documento descreve o plano completo para remover o Docker do ambiente de **desenvolvimento local**, mantendo os Dockerfiles para deploy futuro em produção.

### Objetivo
- ✅ Rodar backend Python diretamente no Windows
- ✅ Rodar frontend React diretamente no Windows
- ✅ Instalar MongoDB localmente (ou usar Atlas cloud)
- ✅ Manter todos os dados existentes
- ✅ Não quebrar nenhuma funcionalidade

---

## 🏗️ ARQUITETURA ATUAL (COM DOCKER)

```
┌─────────────────────────────────────────────────────────────┐
│                    DOCKER COMPOSE                            │
├─────────────────┬─────────────────┬─────────────────────────┤
│   MongoDB       │    Backend      │       Frontend          │
│   Container     │    Container    │       Container         │
│   :27017        │    :8001        │       :3000             │
│                 │                 │                         │
│  Volume:        │  Volume:        │  Volume:                │
│  mongodb_data   │  ./python-backend│  ./frontend            │
└─────────────────┴─────────────────┴─────────────────────────┘
         │                │                    │
         │    ┌───────────┴───────────┐       │
         │    │     s2501.db          │       │
         │    │   (arquivo local)     │       │
         │    └───────────────────────┘       │
         │                                     │
    mongodb://mongodb:27017          http://localhost:8001
```

---

## 🎯 ARQUITETURA NOVA (SEM DOCKER)

```
┌─────────────────────────────────────────────────────────────┐
│                    WINDOWS LOCAL                             │
├─────────────────┬─────────────────┬─────────────────────────┤
│   MongoDB       │    Python       │       Node.js           │
│   Serviço Win   │    venv         │       npm start         │
│   :27017        │    :8001        │       :3000             │
│                 │                 │                         │
│  Data:          │  Arquivo:       │  Pasta:                 │
│  C:\data\db     │  s2501.db       │  frontend\              │
└─────────────────┴─────────────────┴─────────────────────────┘
         │                │                    │
         │    ┌───────────┴───────────┐       │
         │    │     s2501.db          │       │
         │    │   (mesmo arquivo)     │       │
         │    └───────────────────────┘       │
         │                                     │
    mongodb://localhost:27017        http://localhost:8001
```

---

## 📦 PRÉ-REQUISITOS

### Software Necessário:

| Software | Versão | Como Verificar | Download |
|----------|--------|----------------|----------|
| Python | 3.11+ | `python --version` | python.org |
| Node.js | 20+ | `node --version` | nodejs.org |
| MongoDB | 7.0+ | `mongod --version` | mongodb.com |
| Git | Qualquer | `git --version` | git-scm.com |

### Verificar Instalações:
```powershell
python --version    # Esperado: Python 3.11.x
node --version      # Esperado: v20.x.x
npm --version       # Esperado: 10.x.x
mongod --version    # Esperado: db version v7.x.x (após instalar)
```

---

## 🔄 FASES DA MIGRAÇÃO

### FASE 1: BACKUP DOS DADOS (5 min)

#### 1.1 Backup do MongoDB (dados do Docker)
```powershell
# Criar pasta de backup
mkdir C:\Users\NITRO\Documents\GitHub\Projeto\backups\mongodb_backup

# Exportar dados do container MongoDB
docker exec realizandoprev-mongodb mongodump --out /backup

# Copiar para máquina local
docker cp realizandoprev-mongodb:/backup C:\Users\NITRO\Documents\GitHub\Projeto\backups\mongodb_backup
```

#### 1.2 Backup do SQLite (já está local, mas fazer cópia)
```powershell
Copy-Item "python-backend\s2501.db" "backups\s2501_backup_pre_migracao.db"
Copy-Item "python-backend\s2501.db-wal" "backups\s2501_backup_pre_migracao.db-wal" -ErrorAction SilentlyContinue
Copy-Item "python-backend\s2501.db-shm" "backups\s2501_backup_pre_migracao.db-shm" -ErrorAction SilentlyContinue
```

#### 1.3 Commit de segurança
```powershell
git add -A
git commit -m "backup: Estado antes da migração sem Docker"
git push origin XandaoV5
```

---

### FASE 2: INSTALAR MONGODB LOCAL (10 min)

#### Opção A: MongoDB Community (Recomendado)

1. **Download:** https://www.mongodb.com/try/download/community
2. **Versão:** 7.0.x (Windows x64)
3. **Tipo:** MSI Installer
4. **Instalação:**
   - Marcar "Install MongoDB as a Service"
   - Data Directory: `C:\data\db` (padrão)
   - Log Directory: `C:\data\log`
   - Marcar "Install MongoDB Compass" (GUI opcional)

5. **Verificar serviço:**
```powershell
Get-Service MongoDB
# Status deve ser "Running"

# Testar conexão
mongosh --eval "db.runCommand({ping:1})"
```

#### Opção B: MongoDB Atlas (Cloud - Alternativa)

Se não quiser instalar localmente:
1. Criar conta em https://www.mongodb.com/atlas
2. Criar cluster FREE (M0)
3. Configurar Network Access (0.0.0.0/0 para dev)
4. Pegar connection string:
   ```
   mongodb+srv://usuario:senha@cluster.mongodb.net/esocial_system
   ```

---

### FASE 3: IMPORTAR DADOS NO MONGODB LOCAL (5 min)

```powershell
# Restaurar backup no MongoDB local
mongorestore C:\Users\NITRO\Documents\GitHub\Projeto\backups\mongodb_backup\backup

# Verificar dados
mongosh esocial_system --eval "db.s2500_drafts.countDocuments({})"
# Deve mostrar o número de drafts existentes
```

---

### FASE 4: CONFIGURAR BACKEND PYTHON (10 min)

#### 4.1 Criar Virtual Environment
```powershell
cd C:\Users\NITRO\Documents\GitHub\Projeto\python-backend

# Criar venv
python -m venv venv

# Ativar
.\venv\Scripts\Activate.ps1

# Instalar dependências
pip install --upgrade pip
pip install -r requirements.txt
```

#### 4.2 Criar arquivo .env (se não existir)
```powershell
# Criar .env com configurações locais
@"
# MongoDB Local
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=esocial_system

# JWT
JWT_SECRET=your_jwt_secret_key_here_min_32_characters_change_in_production

# SERPRO
SERPRO_CNPJ_ENVIRONMENT=production
SERPRO_CPF_ENVIRONMENT=production
SERPRO_CNPJ_CONSUMER_KEY=PlqKufWLzrn6l6IfC81LrzXrJM8a
SERPRO_CNPJ_SECRET=hEbPx07VkjyNcsk8MBewUOsPPv4a
SERPRO_CPF_CONSUMER_KEY=PlqKufWLzrn6l6IfC81LrzXrJM8a
SERPRO_CPF_SECRET=hEbPx07VkjyNcsk8MBewUOsPPv4a

# Python
PYTHONUNBUFFERED=1
"@ | Out-File -FilePath ".env" -Encoding UTF8
```

#### 4.3 Atualizar mongodb_config.py (se necessário)

O arquivo já usa `os.environ.get('MONGODB_URL', 'mongodb://localhost:27017')`, então vai funcionar automaticamente com o .env.

#### 4.4 Testar Backend
```powershell
cd C:\Users\NITRO\Documents\GitHub\Projeto\python-backend
.\venv\Scripts\Activate.ps1

# Rodar backend
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

Acessar: http://localhost:8001/docs (Swagger)

---

### FASE 5: CONFIGURAR FRONTEND REACT (5 min)

#### 5.1 Instalar dependências
```powershell
cd C:\Users\NITRO\Documents\GitHub\Projeto\frontend

# Limpar cache (opcional)
Remove-Item -Recurse -Force node_modules -ErrorAction SilentlyContinue
Remove-Item package-lock.json -ErrorAction SilentlyContinue

# Instalar
npm install
```

#### 5.2 Verificar variável de ambiente

O frontend já usa `process.env.REACT_APP_API_URL || 'http://localhost:8001'`, então vai funcionar automaticamente.

#### 5.3 Testar Frontend
```powershell
cd C:\Users\NITRO\Documents\GitHub\Projeto\frontend
npm start
```

Acessar: http://localhost:3000

---

### FASE 6: CRIAR SCRIPTS DE INICIALIZAÇÃO (5 min)

#### 6.1 Criar start-dev.ps1 (na raiz do projeto)
```powershell
@"
# ============================================
# START-DEV.PS1 - Iniciar ambiente de desenvolvimento
# ============================================
# Uso: .\start-dev.ps1
# ============================================

Write-Host "🚀 Iniciando RealizandoPrev (Modo Local)..." -ForegroundColor Cyan

# Verificar MongoDB
`$mongoService = Get-Service MongoDB -ErrorAction SilentlyContinue
if (`$mongoService.Status -ne 'Running') {
    Write-Host "⚠️ MongoDB não está rodando. Iniciando..." -ForegroundColor Yellow
    Start-Service MongoDB
    Start-Sleep -Seconds 3
}
Write-Host "✅ MongoDB OK" -ForegroundColor Green

# Iniciar Backend (nova janela)
Write-Host "🐍 Iniciando Backend Python..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit -Command `"cd '$PWD\python-backend'; .\venv\Scripts\Activate.ps1; uvicorn main:app --host 0.0.0.0 --port 8001 --reload`""

# Aguardar backend subir
Start-Sleep -Seconds 5

# Iniciar Frontend (nova janela)
Write-Host "⚛️ Iniciando Frontend React..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit -Command `"cd '$PWD\frontend'; npm start`""

Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "✅ SISTEMA INICIADO!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
Write-Host "📍 Frontend: http://localhost:3000" -ForegroundColor White
Write-Host "📍 Backend:  http://localhost:8001" -ForegroundColor White
Write-Host "📍 API Docs: http://localhost:8001/docs" -ForegroundColor White
Write-Host "📍 MongoDB:  mongodb://localhost:27017" -ForegroundColor White
Write-Host ""
"@ | Out-File -FilePath "start-dev.ps1" -Encoding UTF8
```

#### 6.2 Criar stop-dev.ps1 (na raiz do projeto)
```powershell
@"
# ============================================
# STOP-DEV.PS1 - Parar ambiente de desenvolvimento
# ============================================

Write-Host "🛑 Parando RealizandoPrev..." -ForegroundColor Yellow

# Matar processos Node (frontend)
Get-Process -Name "node" -ErrorAction SilentlyContinue | Stop-Process -Force
Write-Host "✅ Frontend parado" -ForegroundColor Green

# Matar processos Python (backend)
Get-Process -Name "python" -ErrorAction SilentlyContinue | Stop-Process -Force
Write-Host "✅ Backend parado" -ForegroundColor Green

# MongoDB continua rodando (é um serviço)
Write-Host "ℹ️ MongoDB continua rodando como serviço" -ForegroundColor Cyan

Write-Host ""
Write-Host "✅ Ambiente de desenvolvimento parado!" -ForegroundColor Green
"@ | Out-File -FilePath "stop-dev.ps1" -Encoding UTF8
```

---

### FASE 7: PARAR E LIMPAR DOCKER (3 min)

```powershell
cd C:\Users\NITRO\Documents\GitHub\Projeto

# Parar containers
docker-compose down

# Verificar que pararam
docker ps

# (OPCIONAL) Remover volumes para liberar espaço
# ⚠️ SÓ FAZER DEPOIS DE CONFIRMAR QUE BACKUP FUNCIONOU!
# docker volume rm realizandoprev_mongodb_data
# docker volume rm realizandoprev_mongodb_config
# docker volume rm realizandoprev_backend_data
```

---

### FASE 8: TESTAR TUDO (10 min)

#### 8.1 Checklist de Testes

| Teste | Comando/Ação | Esperado |
|-------|--------------|----------|
| MongoDB rodando | `mongosh --eval "db.ping()"` | `{ ok: 1 }` |
| Backend sobe | `curl http://localhost:8001/health` | `{"status": "ok"}` |
| Frontend sobe | Acessar http://localhost:3000 | Tela de login |
| Login funciona | admin / admin123 | Redireciona para dashboard |
| Empresas carregam | Menu Empresas | Lista empresas |
| S-2500 funciona | Criar novo draft | Wizard abre |
| Drafts existentes | Listar drafts | Mostra drafts antigos |

#### 8.2 Rodar Testes E2E
```powershell
cd C:\Users\NITRO\Documents\GitHub\Projeto\e2e-tests
npx playwright test --reporter=list
```

---

## 📁 ARQUIVOS CRIADOS/MODIFICADOS

| Arquivo | Ação | Descrição |
|---------|------|-----------|
| `start-dev.ps1` | CRIAR | Script para iniciar ambiente |
| `stop-dev.ps1` | CRIAR | Script para parar ambiente |
| `python-backend/.env` | CRIAR | Variáveis de ambiente |
| `python-backend/venv/` | CRIAR | Virtual environment Python |
| `backups/` | CRIAR | Pasta de backups |

---

## ⏱️ TEMPO TOTAL ESTIMADO

| Fase | Tempo |
|------|-------|
| Backup | 5 min |
| Instalar MongoDB | 10 min |
| Importar dados | 5 min |
| Configurar Backend | 10 min |
| Configurar Frontend | 5 min |
| Criar scripts | 5 min |
| Parar Docker | 3 min |
| Testar | 10 min |
| **TOTAL** | **~55 min** |

---

## ✅ CHECKLIST FINAL

```
□ MongoDB instalado e rodando como serviço
□ Dados importados do Docker para MongoDB local
□ Backend Python rodando com venv
□ Frontend React rodando com npm start
□ Login funcionando
□ Empresas carregando
□ Drafts S-2500 acessíveis
□ Testes E2E passando
□ Docker containers parados
□ Scripts start-dev.ps1 e stop-dev.ps1 criados
□ Commit final na branch XandaoV5
```

---

## 🔙 ROLLBACK (Se algo der errado)

Se precisar voltar ao Docker:

```powershell
cd C:\Users\NITRO\Documents\GitHub\Projeto

# Subir containers novamente
docker-compose up -d

# Verificar
docker ps
```

Os dados do MongoDB ainda estarão no volume Docker (se não deletou).

---

## 📞 PRÓXIMOS PASSOS

Após migração bem-sucedida:

1. **Commit na XandaoV5**
2. **Testar por alguns dias**
3. **Se estável, merge para main**
4. **Atualizar README.md** com novas instruções
5. **Documentar para Lobo** (outro dev)
