# 🛠️ Pasta de Comunicação AI ↔ Devs

**Branch**: `feature/mongodb-to-sqlite`  
**Criada em**: 19/02/2026  
**Propósito**: Canal de comunicação entre o Copilot (Opus) e os desenvolvedores via Markdown

---

## 📁 Arquivos nesta pasta

| Arquivo | Descrição |
|---------|-----------|
| [01_SETUP_COMPLETO.md](01_SETUP_COMPLETO.md) | **COMECE AQUI** — Guia completo para rodar o sistema do zero |
| [02_TROUBLESHOOTING.md](02_TROUBLESHOOTING.md) | Problemas conhecidos e soluções |
| [03_STATUS_SISTEMA.md](03_STATUS_SISTEMA.md) | Estado atual do sistema, o que funciona, o que falta |

---

## 🔄 Como usar

1. **Lobo/Dev**: Leia o `01_SETUP_COMPLETO.md` e siga passo a passo
2. **Se der erro**: Anote o erro no `02_TROUBLESHOOTING.md` ou crie um novo `.md` descrevendo
3. **Xande/Copilot**: Vai ler essa pasta e responder direto nos MDs
4. **Sempre faça push** após alterar qualquer coisa aqui

---

## ⚡ Comandos rápidos (TL;DR)

```powershell
# Na sua máquina, dentro da pasta do projeto:
cd python-backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python seed_database.py --admin
python main.py

# Em outro terminal:
cd frontend
npm install
npm start
```

**Backend**: http://localhost:8001  
**Frontend**: http://localhost:3000 (ou 3001/3002 se porta ocupada)  
**Login**: `Lobo` / `senha123`
