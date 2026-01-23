# 🎯 MEGA PLANO DE INTEGRAÇÃO S-2501

**De:** Sistema S-2501 (Projeto)  
**Para:** Sistema S-2500 (RealizandoPrev)  
**Data:** 2025-01-05  
**Agente:** Claude Opus 4.5  

---

## 📋 RESUMO DAS 4 RODADAS DE CONVERSA

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║  🗣️ RESUMO DO QUE JÁ ENTENDEMOS                                              ║
║                                                                              ║
║  Rodada 1:                                                                   ║
║  • S-2501 não tem SERPRO, S-2500 tem                                         ║
║  • S-2501 tem motor de cálculo complexo (GILRAT, FPAS, contribuições)        ║
║  • Integração será via REST API                                              ║
║                                                                              ║
║  Rodada 2:                                                                   ║
║  • CNAE vem de Company.cod_cnae (7 dígitos limpos)                           ║
║  • Múltiplos contratos: CONSOLIDAR em um IdeTrab                             ║
║  • Autenticação server-to-server: API Key                                    ║
║  • Base URL S-2501: http://localhost:8001                                    ║
║                                                                              ║
║  Rodada 3:                                                                   ║
║  • Steps 1-8 do Wizard detalhados                                            ║
║  • Campos de cada Step mapeados                                              ║
║  • JSON de exemplo completo recebido                                         ║
║                                                                              ║
║  Rodada 4:                                                                   ║
║  • perRef em YYYY-MM (converter para MM/YYYY)                                ║
║  • vrBcCp00 → vrBcCpMensal (renomear)                                        ║
║  • nat_jur existe no Company do S-2500                                       ║
║  • IRRF não vem do S-2500 (S-2501 define)                                    ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

---

# 🔴 O QUE AINDA FALTA ENTENDER

Antes de implementar, preciso **VER O CÓDIGO REAL** do S-2500 para entender:

## 1. Estrutura de Dados Real

Preciso ver como os dados são **realmente** estruturados no código, não só no JSON de exemplo.

## 2. Fluxo Completo

Preciso entender o fluxo **end-to-end** desde o cadastro até a geração do XML.

## 3. Detalhes de Implementação

Preciso ver como vocês tratam edge cases, validações, erros.

---

# 📁 ARQUIVOS QUE PRECISO RECEBER DO S-2500

## 🔷 Backend (Python/FastAPI)

### 1. models.py (COMPLETO)
**Por quê?** Para ver os models SQLAlchemy de Company, Employee, e como se relacionam.

```
📦 QUERO VER:
• class Company - campos, relacionamentos
• class Employee - campos, relacionamentos
• class S2500Draft (se existir no SQLite)
• Enums usados
• Relacionamentos entre tabelas
```

### 2. schemas.py (COMPLETO)
**Por quê?** Para ver os Pydantic schemas de validação.

```
📦 QUERO VER:
• Schemas de Company/Employee
• Schemas de request/response
• Validações customizadas
```

### 3. serpro_service.py (COMPLETO)
**Por quê?** Para entender como funciona a integração SERPRO.

```
📦 QUERO VER:
• Como busca CNPJ/CPF
• Que dados retorna
• Como trata erros
• Cache (MongoDB ou Redis?)
```

### 4. routes/ ou main.py - rotas de Company/Employee
**Por quê?** Para ver os endpoints de CRUD.

```
📦 QUERO VER:
• POST /companies - como cria
• GET /companies/{cnpj} - como busca
• POST /employees
• GET /employees/{cpf}
```

### 5. database.py ou config.py
**Por quê?** Para ver configuração de banco.

```
📦 QUERO VER:
• Conexão SQLite
• Conexão MongoDB
• Variáveis de ambiente
```

---

## 🔷 Frontend (React)

### 6. WizardContext.jsx ou similar
**Por quê?** Para ver como os dados fluem entre Steps.

```
📦 QUERO VER:
• Estado global do wizard
• Funções de update
• Lógica de navegação
• Auto-save para MongoDB
```

### 7. Step2EmployerInfo.jsx (ou nome similar)
**Por quê?** Para ver como puxa dados da empresa.

```
📦 QUERO VER:
• Como recebe company via location.state
• Quais campos usa
• Validações no frontend
```

### 8. Step5Board.jsx (COMPLETO - 2008 linhas!)
**Por quê?** É o mais complexo, onde ficam os períodos.

```
📦 QUERO VER:
• Como gera os meses automaticamente
• Estrutura do array periodos[]
• Como salva vrBcCp00, vrBcCp13
• Lógica do infoFGTS
```

### 9. CompanyForm.jsx ou CompanyCreate.jsx
**Por quê?** Para ver como cadastra empresa.

```
📦 QUERO VER:
• Campos do formulário
• Integração SERPRO
• Salvamento no banco
```

### 10. EmployeeForm.jsx ou EmployeeCreate.jsx
**Por quê?** Para ver como cadastra funcionário.

```
📦 QUERO VER:
• Campos do formulário
• Integração SERPRO
• Relacionamento com Company
```

---

## 🔷 MongoDB

### 11. Estrutura do Draft no MongoDB
**Por quê?** Para ver exatamente como é salvo.

```
📦 QUERO VER:
• Collection name
• Schema/estrutura do documento
• Exemplo real de um draft salvo
• Índices
```

---

## 🔷 Configurações

### 12. .env.example ou variáveis de ambiente
**Por quê?** Para saber que configs preciso.

```
📦 QUERO VER:
• SERPRO_API_KEY
• MONGODB_URI
• DATABASE_URL
• Outras variáveis
```

### 13. package.json (frontend)
**Por quê?** Para ver dependências.

```
📦 QUERO VER:
• React version
• Bibliotecas de UI
• Axios ou fetch
• State management
```

### 14. requirements.txt (backend)
**Por quê?** Para ver dependências Python.

```
📦 QUERO VER:
• FastAPI version
• Motor (MongoDB async)
• Outras libs
```

---

# 📦 TAMBÉM PRECISO

## 15. Dump de um Draft Real
**Por quê?** Para testar minha função de conversão.

```
📦 QUERO:
• JSON completo de um draft VALIDATED
• Com múltiplos períodos (pelo menos 12 meses)
• Com company_data incluído
```

## 16. Lista de Status do Draft
**Por quê?** Para saber quando posso importar.

```
📦 QUERO:
• Todos os status possíveis (DRAFT, VALIDATED, etc)
• Fluxo de transição de status
• Qual status indica "pronto para S-2501"
```

## 17. Estrutura de Pastas do S-2500
**Por quê?** Para ter visão geral do projeto.

```
📦 QUERO:
• Árvore de diretórios
• Onde fica cada coisa
```

---

# ❓ PERGUNTAS TÉCNICAS DETALHADAS

## Sobre o Backend

### Q1. Como é o model Company no SQLAlchemy?

```python
# Exemplo do que imagino:
class Company(Base):
    __tablename__ = "companies"
    
    id = Column(Integer, primary_key=True)
    cnpj = Column(String(14), unique=True)
    razao_social = Column(String(200))
    cod_cnae = Column(String(7))
    nat_jur = Column(String(4))
    # ... outros campos?
    
    # Relacionamentos?
    employees = relationship("Employee", back_populates="company")
```

**ME CONFIRME:** Qual a estrutura real?

### Q2. Como é o model Employee?

```python
# Exemplo do que imagino:
class Employee(Base):
    __tablename__ = "employees"
    
    id = Column(Integer, primary_key=True)
    cpf = Column(String(11), unique=True)
    nome = Column(String(200))
    dt_nascimento = Column(Date)
    company_id = Column(Integer, ForeignKey("companies.id"))
    # ... outros campos?
```

**ME CONFIRME:** Qual a estrutura real?

### Q3. O SERPRO retorna quais campos exatamente?

```json
// Para CNPJ - imagino algo assim:
{
  "cnpj": "33396139000155",
  "razao_social": "EMPRESA EXEMPLO LTDA",
  "nome_fantasia": "EXEMPLO",
  "uf": "SP",
  "municipio": "SAO PAULO",
  "cnae_principal": "6201501",
  "cnaes_secundarios": ["6202300", "6203100"],
  "natureza_juridica": "2062",
  "situacao_cadastral": "ATIVA"
}
```

**ME CONFIRME:** O que realmente retorna?

### Q4. Como funciona o cache SERPRO?

```python
# Imagino algo assim:
async def get_company_from_serpro(cnpj: str):
    # Primeiro, verifica cache no MongoDB
    cached = await mongodb.serpro_cache.find_one({"cnpj": cnpj})
    if cached and not is_expired(cached):
        return cached
    
    # Se não tem cache, consulta SERPRO
    result = await serpro_client.consulta_cnpj(cnpj)
    
    # Salva no cache com TTL de 90 dias
    await mongodb.serpro_cache.insert_one({
        "cnpj": cnpj,
        "data": result,
        "created_at": datetime.now(),
        "expires_at": datetime.now() + timedelta(days=90)
    })
    
    return result
```

**ME CONFIRME:** É assim que funciona?

---

## Sobre o Frontend

### Q5. O WizardContext salva no MongoDB a cada mudança?

```javascript
// Imagino algo assim:
const updateFormData = (section, data) => {
  const updated = { ...formData, [section]: { ...formData[section], ...data } };
  setFormData(updated);
  
  // Auto-save no MongoDB
  debouncedSave(updated);
};

const debouncedSave = debounce(async (data) => {
  await api.patch(`/drafts/${eventId}`, data);
}, 1000);
```

**ME CONFIRME:** É assim que funciona?

### Q6. Como o Step 5 gera os meses?

```javascript
// Imagino algo assim:
const generateMonths = (startDate, endDate) => {
  const months = [];
  let current = parse(startDate, "MM/yyyy", new Date());
  const end = parse(endDate, "MM/yyyy", new Date());
  
  while (current <= end) {
    months.push({
      perRef: format(current, "yyyy-MM"),
      vrBcCp00: "",
      vrBcCp13: ""
    });
    current = addMonths(current, 1);
  }
  
  return months;
};
```

**ME CONFIRME:** É assim que gera?

### Q7. Como envia para o backend ao finalizar?

```javascript
// Imagino algo assim:
const handleSubmit = async () => {
  // Muda status para VALIDATED
  await api.patch(`/drafts/${eventId}`, {
    status: "VALIDATED",
    completed_steps: [1, 2, 3, 4, 5, 6, 7]
  });
  
  // Gera XML
  const xml = await api.post(`/generate-xml/${eventId}`);
  
  // Download
  downloadXML(xml);
};
```

**ME CONFIRME:** É assim que funciona?

---

## Sobre MongoDB

### Q8. Qual o nome da collection dos drafts?

- `s2500_drafts`?
- `eventos`?
- `drafts`?

### Q9. Como é o índice do draft?

```javascript
// Imagino:
db.s2500_drafts.createIndex({ event_id: 1 }, { unique: true })
db.s2500_drafts.createIndex({ user_id: 1, status: 1 })
db.s2500_drafts.createIndex({ "ideEmpregador.nrInsc": 1 })
```

**ME CONFIRME:** Quais índices existem?

### Q10. O draft tem controle de versão?

Quando o usuário edita, cria nova versão ou sobrescreve?

---

# 📊 TABELA DO QUE JÁ SEI vs. PRECISO CONFIRMAR

| Aspecto | Já Sei | Preciso Confirmar |
|---------|--------|-------------------|
| Steps 1-8 | ✅ Campos mapeados | Código real dos componentes |
| Mapeamento campos | ✅ Tabela completa | Nomes exatos no código |
| Formato perRef | ✅ YYYY-MM | Ver código do Step5 |
| Formato valores | ✅ BR (1.500,00) | Ver formatação real |
| CNAE | ✅ 7 dígitos | Ver model Company |
| nat_jur | ✅ Existe | Ver model Company |
| Múltiplos contratos | ✅ Consolidar | Ver código real |
| API Key auth | ✅ Definido | Implementar |
| SERPRO | ⚠️ Parcial | Ver serpro_service |
| MongoDB draft | ⚠️ Parcial | Ver estrutura real |

---

# 🎯 PLANO DE AÇÃO

## Fase 1: Receber Arquivos (Esta Conversa)
1. S-2500 envia os 17 arquivos/informações listados acima
2. Eu analiso e faço mais perguntas se necessário
3. Documentamos tudo em um MD final

## Fase 2: Criar Especificação Completa
1. Documento de especificação técnica
2. Diagramas de fluxo
3. Schemas de API (OpenAPI/Swagger)
4. Casos de teste

## Fase 3: Implementação S-2501
1. Criar endpoint de importação
2. Criar função de conversão
3. Integrar com motor de cálculo existente
4. Testes unitários

## Fase 4: Implementação S-2500
1. Criar endpoint de exportação
2. Criar botão "Enviar para S-2501"
3. Tratar respostas/erros
4. Testes de integração

## Fase 5: Testes End-to-End
1. Fluxo completo
2. Edge cases
3. Performance
4. Documentação final

---

# ⏰ ESTIMATIVA DE TEMPO

| Fase | Tempo Estimado |
|------|----------------|
| Fase 1 (Receber Arquivos) | 1-2 dias |
| Fase 2 (Especificação) | 1 dia |
| Fase 3 (Impl. S-2501) | 2-3 dias |
| Fase 4 (Impl. S-2500) | 2-3 dias |
| Fase 5 (Testes) | 1-2 dias |
| **TOTAL** | **7-11 dias** |

---

# 📬 PRÓXIMO PASSO

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║  🚀 AÇÃO NECESSÁRIA DO S-2500:                                               ║
║                                                                              ║
║  Por favor, envie os arquivos listados neste documento!                      ║
║                                                                              ║
║  Pode ser:                                                                   ║
║  • Cópia direta do código nos MDs de resposta                                ║
║  • Screenshots se preferir                                                   ║
║  • Ou descrever em texto se for muito grande                                 ║
║                                                                              ║
║  📁 PRIORIDADE ALTA:                                                         ║
║  1. models.py                                                                ║
║  2. Step5Board.jsx (ou parte relevante)                                      ║
║  3. serpro_service.py                                                        ║
║  4. Dump de draft real                                                       ║
║                                                                              ║
║  📁 PRIORIDADE MÉDIA:                                                        ║
║  5. WizardContext.jsx                                                        ║
║  6. CompanyForm.jsx                                                          ║
║  7. Estrutura MongoDB                                                        ║
║                                                                              ║
║  📁 PRIORIDADE BAIXA:                                                        ║
║  8. Resto dos arquivos                                                       ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

---

**Aguardo os arquivos para continuar a análise! 🤝**

A conversa vai continuar até termos **100% de entendimento** antes de qualquer código!
