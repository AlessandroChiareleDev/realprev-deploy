# 🔐 Guia de Execução: Sincronização Automática de Procurações eSocial

**Data:** 01/02/2026  
**Versão:** 1.0.0

---

## 📋 O Que Foi Implementado

✅ **3 novos componentes:**

1. **Script de atualização** - Extrai CPF de certificados existentes
2. **Serviço de procurações** - Consulta eSocial automaticamente
3. **Endpoints da API** - Sincroniza e lista procurações

---

## 🚀 Passo a Passo de Execução

### **1️⃣ Atualizar Certificado Existente (Extrair CPF)**

Execute este script **UMA VEZ** para extrair o CPF do certificado já cadastrado:

```powershell
cd C:\Dev\Projeto\python-backend
C:/Users/marco/AppData/Local/Programs/Python/Python313/python.exe _scripts_migracao\update_existing_certificate.py
```

**Saída esperada:**
```
======================================================================
🔄 ATUALIZAÇÃO: Extrair CPF de Certificados Existentes
======================================================================

📋 Encontrados 1 certificado(s) para atualizar

🔍 Processando certificado ID 1: JOÃO SILVA
   ✅ Atualizado: CPF 09332337870 | Tipo: PF

✅ Atualização concluída!
   - 1/1 certificado(s) atualizado(s)
======================================================================
```

---

### **2️⃣ Sincronizar Procurações do eSocial**

Agora use a **API REST** para consultar as procurações:

#### **Opção A: Via Postman/Insomnia**

```http
POST http://localhost:8001/api/certificado/sincronizar-procuracoes
Content-Type: application/json
Authorization: Bearer <seu_token_jwt>

{
  "ambiente": "producao-restrita"
}
```

#### **Opção B: Via cURL**

```bash
curl -X POST "http://localhost:8001/api/certificado/sincronizar-procuracoes?ambiente=producao-restrita" \
  -H "Authorization: Bearer <seu_token>"
```

**Resposta esperada:**
```json
{
  "sucesso": true,
  "total_procuracoes": 3,
  "novas": 3,
  "atualizadas": 0
}
```

---

### **3️⃣ Listar Procurações Cadastradas**

Verificar procurações salvas no banco:

```http
GET http://localhost:8001/api/certificado/procuracoes
Authorization: Bearer <seu_token>
```

**Resposta:**
```json
{
  "success": true,
  "total": 3,
  "procuracoes": [
    {
      "id": 1,
      "cnpj_cpf_outorgante": "95591723000119",
      "nome_outorgante": "EMPRESA XYZ LTDA",
      "tipo_outorgante": "PJ",
      "numero_procuracao": "BR202600001234",
      "data_inicio": "01/01/2026",
      "data_fim": "31/12/2026",
      "tipos_eventos_autorizados": ["S-1000", "S-2200", "S-2500", "S-2501"],
      "status": "ativa",
      "validada_em": "01/02/2026 14:35"
    },
    {
      "id": 2,
      "cnpj_cpf_outorgante": "12345678000190",
      "nome_outorgante": "EMPRESA ABC LTDA",
      "tipo_outorgante": "PJ",
      "numero_procuracao": "BR202600005678",
      "data_inicio": "15/01/2026",
      "data_fim": "30/06/2026",
      "tipos_eventos_autorizados": ["S-2500", "S-2501"],
      "status": "ativa",
      "validada_em": "01/02/2026 14:35"
    }
  ]
}
```

---

## 🔧 Verificar no Banco de Dados

### **No DB Browser for SQLite:**

```sql
-- 1. Ver certificado atualizado
SELECT id, nome_titular, cpf_titular, tipo_titular 
FROM certificados 
WHERE ativo = 1;

-- 2. Ver procurações sincronizadas
SELECT 
    p.id,
    p.cnpj_cpf_outorgante,
    p.nome_outorgante,
    p.numero_procuracao,
    p.data_inicio,
    p.data_fim,
    p.status,
    c.nome_titular as certificado_titular
FROM procuracoes_eletronicas p
JOIN certificados c ON p.certificado_id = c.id;
```

---

## ⚙️ Como Funciona o Serviço

### **Fluxo da Sincronização:**

```
1. API recebe requisição POST /sincronizar-procuracoes
   ↓
2. Busca certificado ativo no banco
   ↓
3. Extrai CPF do titular (já salvo no campo cpf_titular)
   ↓
4. Monta envelope SOAP com CPF
   ↓
5. Faz requisição HTTPS ao eSocial (com certificado A1)
   ↓
6. eSocial retorna XML com lista de procurações
   ↓
7. Parse do XML e extração de dados:
   - CNPJ/CPF outorgante
   - Nome/Razão Social
   - Número da procuração
   - Período de validade
   - Tipos de eventos autorizados
   ↓
8. Salva/atualiza na tabela procuracoes_eletronicas
   ↓
9. Retorna estatísticas (novas/atualizadas)
```

### **Endpoints do eSocial Consultados:**

| Ambiente | URL |
|----------|-----|
| Produção Restrita | `https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/consultarProcuracao/` |
| Produção | `https://webservices.producao.esocial.gov.br/servicos/empregador/consultarProcuracao/` |

---

## 🛠️ Troubleshooting

### **Erro: "Certificado sem CPF"**

**Causa:** Script de atualização não foi executado

**Solução:**
```bash
python _scripts_migracao\update_existing_certificate.py
```

---

### **Erro: "SSLError" ou "Connection refused"**

**Causa:** Problema com certificado digital ou conectividade

**Soluções:**
1. Verificar validade do certificado
2. Testar conectividade: `ping webservices.producaorestrita.esocial.gov.br`
3. Verificar senha do certificado

---

### **Erro: "Nenhuma procuração encontrada"**

**Causa:** CPF não possui procurações cadastradas no eSocial

**Soluções:**
1. Acessar portal eSocial e cadastrar procuração eletrônica
2. Aguardar até 24h para sincronização
3. Verificar se está no ambiente correto (produção vs restrita)

---

### **Erro 401/403 do eSocial**

**Causa:** Certificado não autorizado ou expirado

**Solução:**
1. Renovar certificado
2. Verificar se é ICP-Brasil válido
3. Testar com outro certificado

---

## 📅 Agendamento Automático (Futuro)

Para sincronizar **automaticamente** a cada 7 dias:

### **Opção 1: Cron Job (Linux)**
```bash
0 3 * * 0 curl -X POST http://localhost:8001/api/certificado/sincronizar-procuracoes
```

### **Opção 2: Task Scheduler (Windows)**
```powershell
# Criar tarefa agendada
$action = New-ScheduledTaskAction -Execute "curl" -Argument "-X POST http://localhost:8001/api/certificado/sincronizar-procuracoes"
$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At 3am
Register-ScheduledTask -TaskName "Sync Procuracoes eSocial" -Action $action -Trigger $trigger
```

### **Opção 3: Python Scheduler (APScheduler)**

Adicionar em `main.py`:
```python
from apscheduler.schedulers.background import BackgroundScheduler

scheduler = BackgroundScheduler()

def job_sincronizar_procuracoes():
    # Sincronizar automaticamente
    pass

scheduler.add_job(job_sincronizar_procuracoes, 'interval', days=7)
scheduler.start()
```

---

## 🔒 Segurança

### **Dados Sensíveis:**

- ✅ Senha do certificado: **Criptografada** no banco
- ✅ Comunicação eSocial: **HTTPS + Certificado mTLS**
- ✅ API: **Requer autenticação JWT**
- ✅ Logs: **Sem exposição de senhas**

### **Recomendações:**

1. Executar sincronização em **horários de baixo tráfego**
2. **Não compartilhar** logs que contenham dados pessoais
3. **Revogar procurações** obsoletas no portal eSocial
4. **Monitorar** status de procurações regularmente

---

## 📊 Monitoramento

### **Verificar última sincronização:**

```sql
SELECT 
    c.nome_titular,
    c.cpf_titular,
    COUNT(p.id) as total_procuracoes,
    MAX(p.validada_em) as ultima_validacao
FROM certificados c
LEFT JOIN procuracoes_eletronicas p ON p.certificado_id = c.id
WHERE c.ativo = 1
GROUP BY c.id;
```

### **Procurações expiradas:**

```sql
SELECT * FROM procuracoes_eletronicas
WHERE status = 'expirada' OR data_fim < DATE('now');
```

---

## ✅ Checklist de Validação

Após execução, verificar:

- [ ] Campo `cpf_titular` preenchido na tabela `certificados`
- [ ] Tabela `procuracoes_eletronicas` com registros
- [ ] Status das procurações = `ativa`
- [ ] Datas de validade corretas
- [ ] Tipos de eventos incluem S-2500/S-2501
- [ ] Endpoint `/api/certificado/procuracoes` retorna dados

---

## 📞 Suporte

**Dúvidas sobre procurações eletrônicas:**
- Portal eSocial: https://login.esocial.gov.br
- Central de Atendimento: 0800 730 0555

**Documentação técnica:**
- `docs/IMPLEMENTACAO_PROCURACOES_ESOCIAL.md`
- `docs/DOCUMENTACAO_TECNICA_ESOCIAL.md`

---

**Última atualização:** 01/02/2026 - Sistema eSocial S-2500/S-2501
