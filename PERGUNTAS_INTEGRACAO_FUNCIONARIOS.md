# INTEGRAÇÃO FUNCIONÁRIOS - S-2500/S-2501

## ✅ IMPLEMENTADO

### Fluxo da Página de Funcionários

1. **Lista de Empresas** (`/employees`)
   - Mostra todas as empresas em cards
   - Dados do SERPRO visíveis (CNPJ, município, CNAE)
   - Clique para ver funcionários

2. **Funcionários da Empresa** (`/employees/company/:companyId`)
   - Lista funcionários em tabela
   - Cada funcionário tem 4 botões:
     - 📝 **S-2500** → Modal com rascunhos existentes + opção criar novo
     - 📋 **S-2501** → Modal com processos S-2500 completos para converter
     - ✏️ **Editar** → Modal de edição
     - 🗑️ **Excluir** → Confirmação e exclusão

### Modal de Rascunhos

- **Para S-2500:** Mostra rascunhos existentes do funcionário + botão "Novo Processo"
- **Para S-2501:** Mostra processos S-2500 completos para converter

### URLs Implementadas

| URL | Descrição |
|-----|-----------|
| `/employees` | Lista de empresas |
| `/employees/company/:companyId` | Funcionários de uma empresa |
| `/wizard-s2500/company/:companyId/employee/:employeeId` | Novo processo S-2500 |
| `/wizard-s2500/company/:companyId/employee/:employeeId/draft/:draftId` | Editar rascunho existente |
| `/s2501/company/:companyId/employee/:employeeId/from-s2500/:draftId` | Converter S-2500 para S-2501 |

### Integração com MongoDB

- Endpoint: `GET /api/s2500/drafts` - Lista todos os rascunhos
- Endpoint: `GET /api/s2500/draft/:draftId` - Obtém rascunho específico
- Endpoint: `POST /api/s2500/draft` - Salva novo rascunho
- Endpoint: `POST /api/s2500-to-s2501/:draftId` - Converte S-2500 para S-2501

### Wizard S-2500 Atualizado

- Recebe `companyId`, `employeeId` e `draftId` da URL
- Se tem `draftId`: carrega dados do rascunho existente
- Se não tem: preenche automaticamente dados da empresa/funcionário
- Banner mostra empresa e funcionário selecionados

## 📋 Próximos Passos

1. Implementar formulário completo do S-2501
2. Testar conversão S-2500 → S-2501
3. Adicionar contador de funcionários por empresa nos cards
