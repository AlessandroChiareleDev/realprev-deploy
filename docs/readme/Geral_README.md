# Projeto S-2501 - Processos Trabalhistas eSocial

Sistema completo full-stack para gerenciar e calcular tributos de processos trabalhistas conforme evento S-2501 do eSocial.

## 📋 Visão Geral

Aplicação robusta que permite cadastrar, editar, consultar e calcular tributos de processos trabalhistas, incluindo:
- Informações do empregador e trabalhador
- Dados do processo judicial
- Cálculos automáticos de INSS, GILRAT e Imposto de Renda
- Parcelamento judicial (CPC 916 e Judicial)
- Rendimentos de RRA (Rendimentos Recebidos Acumuladamente)
- Deduções, dependentes e pensão alimentícia
- Sistema completo de auditoria e logs
- Controle de acesso baseado em funções (RBAC)

## 🏗️ Arquitetura

### Frontend (React 18)
- **Tecnologia**: React 18.3.1
- **Porta**: 3000
- **Bibliotecas**: axios, react-router-dom
- **Recursos**:
  - Interface responsiva com tabs organizadas
  - Validação de CPF/CNPJ em tempo real
  - Máscaras de entrada para campos monetários e datas
  - Modais para consulta de tributos e parcelamento
  - Modo fullscreen após login
  - Sistema de navegação entre trabalhadores

### Backend (Python/FastAPI)
- **Tecnologia**: FastAPI, SQLAlchemy, SQLite
- **Porta**: 8001 (definitiva)
- **Recursos**:
  - API RESTful completa
  - Autenticação JWT com refresh tokens
  - RBAC (Admin, Operador, Consulta, User)
  - Cálculo automático de tributos
  - Ajustes GILRAT por ano
  - Sistema de auditoria com registro detalhado de alterações
  - Timezone configurado para Brasil (America/Sao_Paulo)

## 🚀 Como Executar

### Pré-requisitos
- Python 3.13+
- Node.js 18+
- npm

### 1. Backend

```bash
cd C:\Users\marco\s2501-project\python-backend
py -m uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

Backend estará disponível em: http://localhost:8001

### 2. Frontend

```bash
cd C:\Users\marco\s2501-project\frontend
npm start
```

Frontend estará disponível em: http://localhost:3000

### 3. Primeiro Acesso

**Usuário padrão:**
- Username: `admin_test`
- Senha: `admin123`
- Função: Admin

Ao primeiro login, o sistema solicitará alteração de senha.

## 🎯 Funcionalidades Principais

### 1. Gestão de Usuários
- ✅ Cadastro, edição e exclusão de usuários
- ✅ 4 níveis de acesso: Admin, Operador, Consulta, User
- ✅ Proteção contra alteração/exclusão de usuários Admin
- ✅ Troca de senha obrigatória no primeiro acesso
- ✅ Modal de alteração de senha para usuários existentes

### 2. Cadastro de Processos
- ✅ Dados do empregador (CNPJ, CNAE, FAE)
- ✅ Dados do trabalhador (CPF, observações)
- ✅ Informações do processo (número, período, tipo)
- ✅ Cálculo automático por período mensal
- ✅ Ajustes GILRAT configuráveis por ano

### 3. Cálculos de Tributos
- ✅ Previdência Social (INSS) automático
- ✅ GILRAT com ajuste por FAE e ano
- ✅ Terceiros (INCRA, Salário-Educação, SEBRAE, etc.)
- ✅ Imposto de Renda com deduções
- ✅ Preview de cálculo antes de salvar
- ✅ Tabelas de contribuição atualizadas

### 4. Parcelamento
- ✅ Artigo 916 do CPC (30% entrada + parcelas)
- ✅ Parcelamento Judicial (número de parcelas configurável)
- ✅ Visualização de parcelas com vencimentos
- ✅ Exportação de dados de parcelamento
- ✅ Persistência de opções de parcelamento (salvas no banco)
- ✅ Campos desabilitados no modo consulta

### 5. Imposto de Renda
- ✅ Rendimentos tributáveis e isentos
- ✅ Rendimentos de RRA
- ✅ Deduções de dependentes
- ✅ Pensão alimentícia
- ✅ Despesas com processos judiciais
- ✅ Rendimentos isentos Lei 0561
- ✅ Processos de não retenção

### 6. Sistema de Auditoria
- ✅ Log completo de todas as operações (create/edit/delete/login)
- ✅ Rastreamento de alterações campo a campo
- ✅ Registro de mudanças em dependentes e deduções
- ✅ **Rastreamento detalhado de Cálculos de Tributos** (BC CP Mensal, INSS, etc.)
- ✅ Comparação de valores antes/depois para cada campo alterado
- ✅ Timestamp no horário de Brasília
- ✅ Visualização de logs por usuário e data
- ✅ Limpeza de logs restrita a administradores

### 7. Lançamento Manual
- ✅ Opção por lançamentos manuais dos tributos
- ✅ Criação de log permanente (não pode ser excluído)
- ✅ Desabilitação automática de campos relacionados quando ativado
- ✅ Persistência da escolha no banco de dados
- ✅ Campos bloqueados no modo consulta

### 8. Interface
- ✅ Navegação por tabs organizadas
- ✅ Collapse/expand de seções
- ✅ Validação de campos obrigatórios
- ✅ Formatação automática de valores
- ✅ Botões com gradiente estilizados
- ✅ Modo fullscreen automático
- ✅ Navegação entre trabalhadores cadastrados
- ✅ Setas customizadas em selects (sem duplicação)
- ✅ Auto-sincronização de CPF entre abas (localStorage)

## 📊 Banco de Dados

### SQLite (s2501.db)
Localizado em: `python-backend/s2501.db`

**Principais Tabelas:**
- `users` - Usuários e autenticação
- `user_logs` - Logs de auditoria (com flag is_permanent)
- `ide_empregadors` - Empregadores
- `ide_trabs` - Trabalhadores (com opções de parcelamento e lançamento manual)
- `evt_cont_procs` - Processos
- `calc_tribs` - Cálculos de tributos
- `info_crirfs` - Informações de IR
- `info_deps` - Dependentes
- `ded_depens` - Deduções de dependentes
- `pen_alims` - Pensão alimentícia
- `ajuste_gilrats` - Ajustes GILRAT por ano
- `parcelamento` - Dados de parcelamento gerados

**Limpeza Automática:**
- ✅ Deleção em cascata configurada
- ✅ Remoção de registros órfãos
- ✅ Sem duplicação de linhas em edições
- ✅ Limpeza de empregadores não utilizados

## 🔒 Segurança

- Autenticação JWT com tokens de acesso e refresh
- Senhas criptografadas com bcrypt
- RBAC implementado em todos os endpoints
- Validação de entrada em frontend e backend
- CORS configurado adequadamente
- Proteção contra SQL injection (SQLAlchemy ORM)

## 📝 Logs de Auditoria

O sistema registra todas as alterações com detalhamento completo campo a campo.

**Exemplo de log detalhado:**
```
Usuário: Lobo
Data: 22/12/2025, 12:59:11
Ação: edit
Descrição: Cadastro atualizado para CPF: 05541362873. 
Alterações: BC CP Mensal (2024-01): '1000.00' → '1500.00'; 
INSS (2024-01): '100.00' → '150.00'; 
Dedução Dependente CPF 409.273.168-03 (R$ 100.00): adicionada
```

**Logs Permanentes:**
Lançamentos manuais criam logs permanentes que não podem ser excluídos, garantindo rastreabilidade completa das decisões manuais.

**Limpeza de Logs:**
Apenas administradores podem limpar logs não permanentes através da interface de auditoria.

## 🛠️ Tecnologias Utilizadas

### Frontend
- React 18.3.1
- React Router DOM 6.x
- Axios
- JavaScript ES6+
- CSS3 com gradientes

### Backend
- Python 3.13
- FastAPI
- SQLAlchemy
- Pydantic
- python-jose (JWT)
- passlib + bcrypt
- pytz (timezone Brasil)
- uvicorn

## 📚 Documentação Adicional

- [Frontend README](frontend/Frontend_README.md) - Detalhes do frontend
- [Backend README](python-backend/Backend_README.md) - Detalhes do backend
- [Alterações](README_alteracoes.md) - Histórico de mudanças
- [Repos WebService](README_ReposWebService.md) - Integração WebService

## 🐛 Troubleshooting

### Backend não inicia
- Verifique se está executando da pasta `python-backend`
- Confirme que a porta 8001 está livre
- Execute: `py -m pip install -r requirements.txt`

### Frontend não conecta
- Verifique se o backend está rodando na porta 8001
- Limpe o cache do navegador (Ctrl+Shift+R)
- Confirme que não há erros no console

### Banco de dados travado
- Feche DB Browser for SQLite ou qualquer ferramenta de banco
- Reinicie o backend

## 📄 Licença

Projeto interno - Todos os direitos reservados

## 👥 Suporte

Para dúvidas ou problemas, consulte os logs de auditoria ou verifique o terminal do backend para mensagens de erro detalhadas.

---

**Última atualização:** 22/12/2025
**Versão:** 2.1.0
**Status:** ✅ Produção

**Novidades v2.1.0:**
- Sistema de auditoria aprimorado com rastreamento de Cálculos de Tributos
- Persistência de opções de Parcelamento e Lançamento Manual
- Campos bloqueados corretamente no modo consulta
- Logs permanentes para lançamentos manuais
- Auto-sincronização de CPF entre abas
