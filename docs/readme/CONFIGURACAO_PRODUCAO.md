# 🚀 Guia de Migração para Produção eSocial

## ✅ Sistema Configurado com config.py

O sistema agora usa **configuração centralizada** através do arquivo `config.py`.

---

## 🎯 Migração para Produção - MÉTODO SIMPLIFICADO

### Opção 1: Variável de Ambiente (RECOMENDADO)

#### Windows:
```cmd
set ESOCIAL_AMBIENTE=producao_restrita
```

#### Linux/Mac:
```bash
export ESOCIAL_AMBIENTE=producao_restrita
```

#### Arquivo .env (permanente):
```env
ESOCIAL_AMBIENTE=producao_restrita
```

**Pronto!** Apenas definindo essa variável, TODO o sistema muda para produção:
- ✅ XMLs gerados com `tpAmb="1"`
- ✅ Scheduler usa URLs de produção
- ✅ Todos os endpoints usam ambiente correto

---

### Opção 2: Editar config.py Diretamente

Altere **UMA ÚNICA LINHA** no arquivo `python-backend/config.py`:

```python
# Linha ~24
ESOCIAL_AMBIENTE = os.getenv('ESOCIAL_AMBIENTE', 'producao_restrita')  # Era 'homologacao'
```

---

## 🔍 Verificar Configuração Atual

### Via API:
```bash
GET /api/config/ambiente
```

**Resposta:**
```json
{
  "ambiente": "homologacao",
  "tp_amb_xml": "2",
  "producao": false,
  "descricao": "Homologação",
  "scheduler": {
    "intervalo_minutos": 15,
    "alerta_dias": 3
  },
  "url_envio": "https://webservices.envio.esocial.gov.br/...",
  "url_consulta": "https://webservices.consulta.esocial.gov.br/..."
}
```

---

## 📋 Checklist Completo de Migração

### Antes de Migrar:
- [ ] ✅ Testar completamente em homologação
- [ ] ✅ Verificar certificado digital válido para produção
- [ ] ✅ Backup completo do banco de dados
- [ ] ✅ Backup do Repositorio_XML
- [ ] ✅ Documentar configuração atual

### Migração:
- [ ] ✅ Definir `ESOCIAL_AMBIENTE=producao_restrita`
- [ ] ✅ Reiniciar o backend
- [ ] ✅ Verificar via `/api/config/ambiente`
- [ ] ✅ Testar com 1 processo piloto

### Pós-Migração:
- [ ] ✅ Monitorar logs do scheduler
- [ ] ✅ Verificar recebimento de S-5501
- [ ] ✅ Acompanhar campo `ocorr` no banco

---

## 📊 Diferenças entre Ambientes eSocial

| Característica | Homologação | Produção Restrita | Produção |
|----------------|-------------|-------------------|----------|
| **tpAmb** | 2 | 1 | 1 |
| **URL Envio** | webservices.envio.esocial.gov.br | webservices.producaorestrita.esocial.gov.br | webservices.producao.esocial.gov.br |
| **URL Consulta** | webservices.consulta.esocial.gov.br | webservices.producaorestrita.esocial.gov.br | webservices.producao.esocial.gov.br |
| **Dados** | Fictícios/Teste | Reais (Grupo 1) | Reais (Todos) |
| **Impacto** | Nenhum | Legal/Fiscal | Legal/Fiscal |

---

## 🔧 Configurações Adicionais (Opcionais)

### Alterar Intervalo do Scheduler
```env
SCHEDULER_INTERVAL_MINUTES=10  # Verificar a cada 10 minutos
```

### Alterar Tempo de Alerta
```env
SCHEDULER_ALERT_DAYS=5  # Alertar após 5 dias aguardando
```

### Chaves de Segurança (OBRIGATÓRIO EM PRODUÇÃO)
```bash
# Gerar chave forte
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Adicionar ao .env:
```env
SECRET_KEY=sua-chave-gerada-aqui
JWT_SECRET_KEY=outra-chave-gerada-aqui
```

---

## 🎯 Resumo Ultra-Rápido

**Para ir para produção:**
1. Criar arquivo `.env` (copiar de `.env.example`)
2. Definir `ESOCIAL_AMBIENTE=producao_restrita`
3. Gerar e definir `SECRET_KEY`
4. Reiniciar backend
5. Verificar em `/api/config/ambiente`

**Fim!** 🎉

---

## ⚠️ IMPORTANTE

- ⚠️ **Certificado Digital**: Certifique-se de usar certificado válido para produção
- ⚠️ **Backup**: Sempre faça backup antes de qualquer alteração
- ⚠️ **Teste Piloto**: Envie 1 processo de teste antes de processar em massa
- ⚠️ **Monitoramento**: Acompanhe os logs e o campo `ocorr` no banco de dados
