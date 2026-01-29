# � GUIA DE INSTALAÇÃO - Sistema eSocial (SEM Docker)

> **Data**: 29/01/2026  
> **Para**: Time de Desenvolvimento  
> **Status**: Sistema migrado para ambiente local Windows  
> **Responsável Migração**: Xande

---

## 📊 O QUE MUDOU - ANTES vs DEPOIS

```
╔═══════════════════════════════════════════════════════════════════════════╗
║                           ANTES (COM DOCKER)                              ║
╠═══════════════════════════════════════════════════════════════════════════╣
║                                                                           ║
║    ┌─────────────────────────────────────────────────────────────┐       ║
║    │                    DOCKER DESKTOP                           │       ║
║    │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │       ║
║    │  │  Container  │  │  Container  │  │  Container  │         │       ║
║    │  │  MongoDB    │  │  Backend    │  │  Frontend   │         │       ║
║    │  │  :27017     │  │  :8001      │  │  :3000      │         │       ║
║    │  └─────────────┘  └─────────────┘  └─────────────┘         │       ║
║    │                                                             │       ║
║    │  📦 docker-compose up                                       │       ║
║    └─────────────────────────────────────────────────────────────┘       ║
║                                                                           ║
║    ❌ Consumia 4GB+ RAM                                                   ║
║    ❌ Lento para iniciar                                                  ║
║    ❌ WSL2 obrigatório                                                    ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝

                              ⬇️ MIGRAÇÃO ⬇️

╔═══════════════════════════════════════════════════════════════════════════╗
║                          AGORA (SEM DOCKER)                               ║
╠═══════════════════════════════════════════════════════════════════════════╣
║                                                                           ║
║    ┌───────────────┐   ┌───────────────┐   ┌───────────────┐             ║
║    │   MongoDB     │   │    Python     │   │   Node.js     │             ║
║    │   8.2.4       │   │    3.11.9     │   │    LTS        │             ║
║    │               │   │               │   │               │             ║
║    │  Windows      │   │    venv       │   │   npm start   │             ║
║    │  Service      │   │    local      │   │               │             ║
║    │  :27017       │   │    :8001      │   │    :3000      │             ║
║    └───────────────┘   └───────────────┘   └───────────────┘             ║
║                                                                           ║
║    ✅ Performance nativa                                                  ║
║    ✅ Startup rápido                                                      ║
║    ✅ Menos RAM                                                           ║
║    ✅ Debug fácil                                                         ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝
```

---

## 🛠️ O QUE VOCÊ PRECISA INSTALAR

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    INSTALAÇÕES OBRIGATÓRIAS                             │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐              │
│   │             │     │             │     │             │              │
│   │  🍃 MongoDB │     │  🐍 Python  │     │  📦 Node.js │              │
│   │    8.x      │     │   3.11+     │     │    LTS      │              │
│   │             │     │             │     │             │              │
│   └─────────────┘     └─────────────┘     └─────────────┘              │
│         │                   │                   │                      │
│         ▼                   ▼                   ▼                      │
│   Banco de dados      Backend API         Frontend React               │
│   Windows Service     FastAPI             npm/npx                      │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 📋 Comandos de Instalação (PowerShell Admin)

```powershell
# 1️⃣ MongoDB
winget install MongoDB.Server

# 2️⃣ Python
winget install Python.Python.3.11

# 3️⃣ Node.js
winget install OpenJS.NodeJS.LTS

# 4️⃣ (Opcional) MongoDB Shell
winget install MongoDB.Shell
```

---


---

## 🚀 COMO RODAR O SISTEMA (DIA A DIA)

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         INICIAR SISTEMA                                 │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│   ┌─────────────────────────────────────────────────────────────┐      │
│   │                    TERMINAL 1 - BACKEND                     │      │
│   ├─────────────────────────────────────────────────────────────┤      │
│   │                                                             │      │
│   │  cd python-backend                                          │      │
│   │  .\venv\Scripts\python.exe -m uvicorn main:app \            │      │
│   │       --host 0.0.0.0 --port 8001 --reload                   │      │
│   │                                                             │      │
│   │  ✅ Uvicorn running on http://0.0.0.0:8001                  │      │
│   │                                                             │      │
│   └─────────────────────────────────────────────────────────────┘      │
│                                                                         │
│   ┌─────────────────────────────────────────────────────────────┐      │
│   │                    TERMINAL 2 - FRONTEND                    │      │
│   ├─────────────────────────────────────────────────────────────┤      │
│   │                                                             │      │
│   │  cd frontend                                                │      │
│   │  npm start                                                  │      │
│   │                                                             │      │
│   │  ✅ Compiled successfully!                                  │      │
│   │  ✅ Local: http://localhost:3000                            │      │
│   │                                                             │      │
│   └─────────────────────────────────────────────────────────────┘      │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘

                              ⬇️ ACESSAR ⬇️

┌─────────────────────────────────────────────────────────────────────────┐
│   🖥️  Frontend    →  http://localhost:3000                             │
│   🔌  API         →  http://localhost:8001                             │
│   📚  Swagger     →  http://localhost:8001/docs                        │
│   🔐  Login       →  (credenciais no .env ou perguntar ao time)        │
└─────────────────────────────────────────────────────────────────────────┘
```

---


---

## 📁 ESTRUTURA DO PROJETO

```
Projeto/
│
├── 📂 frontend/              # React App (port 3000)
│   ├── src/
│   │   └── components/
│   │       └── wizard/       # Wizard S-2500 (8 steps)
│   └── package.json
│
├── 📂 python-backend/        # FastAPI (port 8001)
│   ├── main.py               # Entrada da API
│   ├── requirements.txt      # Dependências Python
│   ├── .env                  # ⚠️ SUAS CREDENCIAIS
│   ├── s2501.db             # SQLite local
│   └── venv/                 # Ambiente virtual
│
├── 📂 e2e-tests/             # Testes Playwright
│   ├── tests/
│   │   ├── s2500-grid-meses.spec.js
│   │   └── helpers/
│   └── package.json
│
└── 📂 md guia/               # Documentação
    └── ARQUITETURA_SISTEMA_SEM_DOCKER.md
```

---

## ⚠️ TROUBLESHOOTING

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     PROBLEMAS COMUNS                                    │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ❌ "MongoDB não está rodando"                                          │
│  ┌────────────────────────────────────────────┐                        │
│  │  Get-Service MongoDB                       │                        │
│  │  Start-Service MongoDB                     │                        │
│  └────────────────────────────────────────────┘                        │
│                                                                         │
│  ❌ "npm não reconhecido"                                               │
│  ┌────────────────────────────────────────────┐                        │
│  │  # Reiniciar PowerShell ou usar caminho:   │                        │
│  │  & "C:\Program Files\nodejs\npm.cmd" start │                        │
│  └────────────────────────────────────────────┘                        │
│                                                                         │
│  ❌ "python não reconhecido"                                            │
│  ┌────────────────────────────────────────────┐                        │
│  │  # Reiniciar PowerShell após instalar      │                        │
│  │  # Ou usar py ao invés de python           │                        │
│  │  py -m venv venv                           │                        │
│  └────────────────────────────────────────────┘                        │
│                                                                         │
│  ❌ "Porta 8001 em uso"                                                 │
│  ┌────────────────────────────────────────────┐                        │
│  │  # Encontrar e matar processo              │                        │
│  │  netstat -ano | findstr 8001               │                        │
│  │  Stop-Process -Id <PID> -Force             │                        │
│  └────────────────────────────────────────────┘                        │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## ✅ CHECKLIST FINAL

```
┌─────────────────────────────────────────────────────────────────────────┐
│                      TUDO FUNCIONANDO?                                  │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│   [ ] MongoDB instalado e rodando como serviço                         │
│   [ ] Python 3.11+ instalado                                           │
│   [ ] Node.js LTS instalado                                            │
│   [ ] venv criado em python-backend/                                   │
│   [ ] Dependências Python instaladas (pip install -r requirements.txt) │
│   [ ] npm install feito no frontend/                                   │
│   [ ] Arquivo .env configurado                                         │
│   [ ] Backend rodando em localhost:8001                                │
│   [ ] Frontend rodando em localhost:3000                               │
│   [ ] Login funcionando (usar credenciais do time)                     │
│                                                                         │
│                    🎉 SISTEMA PRONTO!                                  │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

> **Dúvidas?** Consultar o time no Slack ou verificar a documentação em `md guia/`
