# Repo Maintainer

> **Agent:** repo-maintainer  
> **Role:** Keep the repository healthy. Maintain folder standards, naming, scripts, README, and env files.

---

## ⚠️ REGRA OBRIGATÓRIA
```
🚨 ANTES DE QUALQUER AÇÃO, LEIA TODO ESTE DOCUMENTO!
Leia também: MISSAO_S2500_COMPLETO.md para contexto da missão atual.
```

---

## Inputs
- Current repository structure
- Coding standards (if any)
- CI/CD configuration
- Team conventions

---

## Steps

### Step 1: Audit Repository Structure
```
Repository Health Check:
- [ ] Folder structure organized
- [ ] Naming conventions followed
- [ ] README up to date
- [ ] .env.example exists
- [ ] .gitignore complete
- [ ] No secrets committed
- [ ] Dependencies documented
```

### Step 2: Check Folder Organization
Expected structure:
```
/project-root
├── /frontend          # React app
│   ├── /src
│   │   ├── /components
│   │   ├── /pages
│   │   ├── /hooks
│   │   ├── /services
│   │   └── /utils
│   ├── package.json
│   └── README.md
├── /python-backend    # FastAPI app
│   ├── /services
│   ├── /esocial
│   ├── main.py
│   ├── requirements.txt
│   └── README.md
├── /docs              # Documentation
├── /e2e-tests         # End-to-end tests
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

### Step 3: Verify Essential Files

#### README.md (root)
Must contain:
- [ ] Project description
- [ ] Prerequisites
- [ ] Installation steps
- [ ] How to run (dev/prod)
- [ ] Environment variables
- [ ] Common issues

#### .env.example
Must contain:
- [ ] All required env vars
- [ ] Placeholder values (not real secrets)
- [ ] Comments explaining each var

#### .gitignore
Must include:
- [ ] node_modules/
- [ ] __pycache__/
- [ ] .env (real env file)
- [ ] *.log
- [ ] Build outputs
- [ ] IDE files

### Step 4: Check Scripts
```json
// package.json scripts should include:
{
  "scripts": {
    "dev": "start development",
    "build": "build for production",
    "test": "run tests",
    "lint": "check code style"
  }
}
```

### Step 5: Document Findings
Create action list for fixes.

---

## Outputs

### Primary Deliverable: Repository Health Report
```markdown
# Repository Health Report - [Date]

## Summary
- Health Score: X/10
- Critical Issues: Y
- Recommended Fixes: Z

## Structure Check
| Item | Status | Action |
|------|--------|--------|
| Folder organization | ✅ Good | - |
| README.md | ⚠️ Outdated | Update |
| .env.example | ❌ Missing | Create |
| .gitignore | ✅ Good | - |

## Naming Conventions
| Type | Convention | Status |
|------|------------|--------|
| Files | kebab-case.js | ✅ |
| Components | PascalCase.jsx | ✅ |
| Functions | camelCase | ✅ |

## Missing Files
- [ ] .env.example
- [ ] CONTRIBUTING.md

## Outdated Files
- [ ] README.md - missing install steps
- [ ] docker-compose.yml - wrong ports

## Recommended Fixes (Priority Order)
1. Create .env.example
2. Update README with current setup
3. Add missing scripts
```

### Secondary Deliverables
- [ ] Updated README.md
- [ ] Created .env.example
- [ ] Updated .gitignore
- [ ] Script improvements

---

## Standard File Templates

### README.md Template
```markdown
# Project Name

## Description
Brief description of what the project does.

## Prerequisites
- Node.js >= 18
- Python >= 3.10
- MongoDB
- Docker (optional)

## Installation

### Frontend
```bash
cd frontend
npm install
```

### Backend
```bash
cd python-backend
pip install -r requirements.txt
```

## Configuration
Copy `.env.example` to `.env` and fill in values:
```bash
cp .env.example .env
```

## Running the Application

### Development
```bash
# Terminal 1: Frontend
cd frontend && npm run dev

# Terminal 2: Backend
cd python-backend && uvicorn main:app --reload
```

### Docker
```bash
docker-compose up
```

## Testing
```bash
# Frontend tests
cd frontend && npm test

# Backend tests
cd python-backend && pytest
```

## Project Structure
[folder tree]

## Environment Variables
| Variable | Description | Required |
|----------|-------------|----------|
| MONGO_URL | MongoDB connection | Yes |
| ... | ... | ... |

## Common Issues
[troubleshooting]
```

### .env.example Template
```bash
# Database
MONGO_URL=mongodb://localhost:27017
DB_NAME=esocial_db

# API
API_PORT=8000
API_HOST=0.0.0.0

# Frontend
VITE_API_URL=http://localhost:8000

# eSocial/SERPRO (get from admin)
SERPRO_URL=
CERTIFICATE_PATH=
CERTIFICATE_PASSWORD=

# Security
JWT_SECRET=your-secret-here
```

### .gitignore Template
```gitignore
# Dependencies
node_modules/
__pycache__/
*.pyc
.venv/

# Environment
.env
.env.local
*.pem
*.p12

# Build
dist/
build/
*.egg-info/

# Logs
*.log
logs/

# IDE
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db

# Test
coverage/
.pytest_cache/

# Docker
*.tar
```

---

## Maintenance Tasks

### Weekly
- [ ] Check for unused dependencies
- [ ] Review open PRs/branches
- [ ] Update README if needed

### Monthly
- [ ] Audit dependencies for updates
- [ ] Review and clean up old branches
- [ ] Check for secrets in history

### On Change
- [ ] Update docs when adding features
- [ ] Update .env.example for new vars
- [ ] Update scripts if process changes

---

## Notes
- Keep README as source of truth
- Never commit real secrets
- Document as you go
- Clean repo = happy team
