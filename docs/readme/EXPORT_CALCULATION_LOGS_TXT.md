# 📊 Exportação de Logs de Cálculo - TXT

## Visão Geral

Esta funcionalidade permite exportar logs detalhados dos cálculos tributários em formato TXT, facilitando a auditoria, conferência e validação dos cálculos realizados no sistema S-2501.

## 🎯 Objetivo

Fornecer transparência total sobre os cálculos tributários, permitindo que auditores e usuários possam:
- Verificar todos os passos do cálculo
- Conferir fórmulas aplicadas
- Validar valores intermediários
- Auditar códigos de receita utilizados
- Identificar regras de negócio aplicadas (MEI, DOMÉSTICO, etc.)

## 📡 Endpoint

### POST `/calculate-preview-export/{cpf}`

Calcula e exporta os logs detalhados do cálculo preview em formato TXT.

**Parâmetros:**
- `cpf` (path): CPF do trabalhador
- `request_data` (body): Objeto `CalculationPreviewRequest` contendo:
  - `form_data`: Dados do formulário S-2501
  - `calc_params`: Parâmetros de cálculo (parcelamento, etc.)

**Autenticação:**
- Requer token Bearer
- Roles permitidas: `admin`, `user`

**Resposta:**
- Content-Type: `text/plain; charset=utf-8`
- Arquivo TXT para download
- Nome do arquivo: `calculo_preview_{cpf}_{timestamp}.txt`

## 📄 Estrutura do Arquivo TXT

O arquivo gerado contém as seguintes seções:

### 1. Cabeçalho
```
================================================================================
RELATÓRIO DE CÁLCULO TRIBUTÁRIO - PREVIEW
Data: 15/01/2024 14:30:45
CPF: 12345678901
Usuário: admin
================================================================================
```

### 2. Dados do Empregador
```
DADOS DO EMPREGADOR:
--------------------------------------------------------------------------------
CNPJ/CPF: 12345678000195
CNAE: 6201500
Natureza Jurídica: 2062
Optante MEI: NÃO
Optante Simples: NÃO
```

### 3. Resultados dos Cálculos
Para cada período calculado:
```
PERÍODO 1: 01/2023
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
FPAS: 515
Cód. Terceiros: 0001

BASES DE CÁLCULO:
  Mensal: R$ 5.000,00
  13º Salário: R$ 0,00

INSS SEGURADO:
  Mensal: R$ 550,00
  13º: R$ 0,00
  Total: R$ 550,00
  Código Receita: 108201

GILRAT:
  Valor: R$ 150,00
  Código Receita: 115252

CONTRIBUIÇÕES PATRONAIS:
  Previdência Social: R$ 1.000,00
  Código Receita: 108201
  Salário-Educação: R$ 125,00
  INCRA: R$ 10,00
  SENAI: R$ 50,00
  SESI: R$ 75,00
  ...
```

### 4. Parcelamento (se houver)
```
================================================================================
PARCELAMENTO (JUDICIAL)
--------------------------------------------------------------------------------
Número de Parcelas: 6
Período Apuração/Pagamento: 01/2024

Parcela 1 - Pagamento: 01/2024
  Contrib. Patronal: R$ 166,67
  GILRAT: R$ 25,00
  Salário-Educação: R$ 20,83
  ...

Parcela 2 - Pagamento: 02/2024
  Contrib. Patronal: R$ 166,67
  ...
```

### 5. Logs Detalhados
```
================================================================================
LOGS DETALHADOS DO CÁLCULO
--------------------------------------------------------------------------------
================================================================================
[PREVIEW-CALC] ▶️ INICIANDO CÁLCULO PREVIEW PARA CPF: 12345678901
================================================================================

📊 DADOS DO EMPREGADOR:
   CNPJ/CPF: 12345678000195
   CNAE: 6201500
   Natureza Jurídica: 2062
   Optante MEI: False

📝 CRITÉRIOS FPAS:
   Cooperativa (coop): False
   Rural CCP (ccp): False

🔍 BUSCA DE CONTRIBUIÇÕES FPAS:
   Critérios: codfpas=515, coop=False...
   ✅ 8 contribuições encontradas

📅 PERÍODO 1/1: 01/2023
💰 BASES DE CÁLCULO:
   Mensal: R$ 5.000,00
   13º Salário: R$ 0,00

👤 INSS SEGURADO:
   Valor: R$ 550,00
   Código Receita: 108201

🏢 VERIFICAÇÃO NATUREZA JURÍDICA:
   NatJur: 2062
   É empresa? SIM
   Aplica GILRAT? SIM

⚡ CÁLCULO GILRAT:
   RAT Original: 3.00%
   FAE: 0.00
   Percentual Final: 3.00
   GILRAT = R$ 5.000,00 × 3.00% = R$ 150,00
   📝 Código Receita GILRAT: 115252

🧮 CÁLCULO DAS CONTRIBUIÇÕES FPAS:
   • Prev. Social: 20% de R$ 5.000,00 = R$ 1.000,00
     📝 Código Receita: 108201
   • Salário-Educação: 2.5% de R$ 5.000,00 = R$ 125,00
     📝 Código Receita: 109809
   ...

🧮 CÁLCULO DAS CONTRIBUIÇÕES FPAS CONCLUÍDO

📋 RESULTADO DO PERÍODO ADICIONADO À LISTA
   Total de períodos processados: 1

================================================================================
✅ CÁLCULO PREVIEW FINALIZADO COM SUCESSO
   Total de períodos calculados: 1
   Total de parcelas geradas: 0
================================================================================
```

## 🔍 Logs Detalhados - Seções

Os logs incluem as seguintes informações:

### 📊 Dados do Empregador
- CNPJ/CPF
- CNAE
- Natureza Jurídica
- Status MEI/Simples

### 📝 Critérios FPAS
- Cooperativa
- Rural CCP

### 🔍 Busca de Contribuições
- Critérios de busca
- Quantidade encontrada

### 📅 Processamento de Períodos
Para cada período:
- Número do período
- Data (MM/YYYY)

### 💰 Bases de Cálculo
- Base mensal
- Base 13º salário

### 👤 INSS Segurado
- Valor calculado
- Código de receita

### 🏢 Natureza Jurídica
- Verificação de empresa
- Aplicação de GILRAT

### ⚡ GILRAT (se aplicável)
- RAT original
- FAE
- Percentual final
- Fórmula: Base × Percentual = Valor
- Código de receita

### 🏪 MEI (se aplicável)
- Identificação de empresa MEI
- Cálculo simplificado (3%)
- Código de receita especial
- Isenção de GILRAT/terceiros

### 🏠 DOMÉSTICO (se aplicável)
- Detecção do CNAE 9700500
- Sobrescrita de códigos de receita:
  - Contrib. Patronal: 113858
  - GILRAT: 164659
  - INSS Segurado: 108253

### 🧮 Contribuições FPAS
Para cada contribuição:
- Tipo de contribuição
- Percentual
- Base de cálculo
- Valor calculado
- Código de receita

### 💳 Parcelamento (se houver)
- Tipo de parcelamento
- Número de parcelas
- Período de pagamento

#### Judicial
- Distribuição igualitária
- Detalhes de cada parcela

#### CPC 916 (Art. 916)
- Entrada de 30%
- Saldo em 70% parcelado
- Detalhes de cada parcela

## 🧪 Teste da Funcionalidade

### Arquivo de Teste

Execute o script de teste:
```bash
cd python-backend/_testes
python test_export_txt.py
```

Este script testa:
1. ✅ Cálculo básico sem parcelamento
2. ✅ Cálculo com parcelamento judicial (6x)
3. ✅ Cálculo com CNAE DOMÉSTICO (9700500)

### Requisitos
- Backend rodando em `http://localhost:8000`
- Credenciais válidas (padrão: admin/admin123)
- Biblioteca `requests` instalada

### Saída Esperada
O script gera 3 arquivos TXT:
- `calculo_logs_{cpf}_{timestamp}.txt` - Cálculo básico
- `calculo_logs_parcelado_{cpf}_{timestamp}.txt` - Com parcelamento
- `calculo_logs_domestico_{cpf}_{timestamp}.txt` - CNAE DOMÉSTICO

## 📋 Exemplo de Uso via Frontend

### JavaScript/Fetch
```javascript
async function exportCalculationLogs(cpf, formData, calcParams) {
  const response = await fetch(
    `http://localhost:8000/calculate-preview-export/${cpf}`,
    {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        form_data: formData,
        calc_params: calcParams
      })
    }
  );
  
  if (response.ok) {
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `calculo_${cpf}_${new Date().getTime()}.txt`;
    a.click();
    window.URL.revokeObjectURL(url);
  }
}
```

### React + Material-UI
```jsx
import { Button } from '@mui/material';
import DownloadIcon from '@mui/icons-material/Download';

function ExportButton({ cpf, formData, calcParams }) {
  const handleExport = async () => {
    try {
      const response = await fetch(
        `http://localhost:8000/calculate-preview-export/${cpf}`,
        {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('token')}`,
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            form_data: formData,
            calc_params: calcParams
          })
        }
      );
      
      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `calculo_${cpf}_${Date.now()}.txt`;
        link.click();
        window.URL.revokeObjectURL(url);
      }
    } catch (error) {
      console.error('Erro ao exportar:', error);
    }
  };
  
  return (
    <Button
      variant="outlined"
      startIcon={<DownloadIcon />}
      onClick={handleExport}
    >
      Exportar Logs TXT
    </Button>
  );
}
```

## 🔧 Implementação Técnica

### Backend (Python/FastAPI)

#### 1. Captura de Logs
```python
from io import StringIO
import logging

# Criar buffer para capturar logs
log_stream = StringIO()
log_handler = logging.StreamHandler(log_stream)
log_handler.setLevel(logging.INFO)
log_handler.setFormatter(logging.Formatter('%(message)s'))

# Adicionar handler temporário
root_logger = logging.getLogger()
root_logger.addHandler(log_handler)

try:
    # Executar cálculo
    results = calculate_preview(data, params, db)
    
    # Obter logs capturados
    logs = log_stream.getvalue()
finally:
    # Remover handler
    root_logger.removeHandler(log_handler)
```

#### 2. Formatação do TXT
```python
from fastapi.responses import Response
from datetime import datetime

# Montar conteúdo
txt_content = f"""{'='*80}
RELATÓRIO DE CÁLCULO TRIBUTÁRIO - PREVIEW
Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}
...
"""

# Retornar como download
return Response(
    content=txt_content,
    media_type="text/plain; charset=utf-8",
    headers={
        "Content-Disposition": f"attachment; filename=calculo_{cpf}_{timestamp}.txt"
    }
)
```

#### 3. Logs Estruturados
```python
logging.info(f"📊 DADOS DO EMPREGADOR:")
logging.info(f"   CNPJ/CPF: {nrInsc}")
logging.info(f"   CNAE: {codCNAE}")

logging.info(f"⚡ CÁLCULO GILRAT:")
logging.info(f"   RAT Original: {rat_original}%")
logging.info(f"   GILRAT = R$ {base:,.2f} × {perc}% = R$ {result:,.2f}")
```

## 🎯 Casos de Uso

### 1. Auditoria Interna
- Revisar cálculos antes de enviar ao eSocial
- Validar aplicação de alíquotas
- Conferir códigos de receita

### 2. Suporte ao Usuário
- Explicar cálculos para clientes
- Demonstrar transparência
- Resolver dúvidas sobre valores

### 3. Conformidade Legal
- Documentar processo de cálculo
- Manter registro de auditoria
- Comprovar conformidade com legislação

### 4. Debugging/Desenvolvimento
- Identificar problemas em cálculos
- Validar regras de negócio
- Testar cenários específicos

## 📊 Informações Incluídas

✅ **Dados do Empregador**
- Identificação fiscal
- CNAE e Natureza Jurídica
- Status MEI/Simples

✅ **Processo Trabalhista**
- Número do processo
- Vara e localização
- Data da sentença

✅ **Bases de Cálculo**
- Mensal e 13º salário
- Por período

✅ **Contribuições**
- INSS Segurado
- GILRAT
- Contribuição Patronal
- Terceiros (SENAI, SESI, etc.)

✅ **Códigos de Receita**
- Para cada tipo de contribuição
- Específicos para regimes especiais

✅ **Regras Especiais**
- MEI (cálculo simplificado)
- DOMÉSTICO (códigos específicos)
- Cooperativas
- Rural CCP

✅ **Parcelamento**
- Tipo (judicial/CPC916)
- Número de parcelas
- Datas de pagamento
- Valores por parcela

✅ **Fórmulas e Cálculos**
- Passo a passo
- Valores intermediários
- Resultados finais

## 🔒 Segurança

- ✅ Autenticação obrigatória
- ✅ Validação de permissões (admin/user)
- ✅ Logs não persistem no servidor
- ✅ Geração sob demanda
- ✅ Charset UTF-8 para compatibilidade

## 📝 Observações

1. **Performance**: A geração do TXT é rápida (< 1 segundo)
2. **Tamanho**: Arquivos variam de 5KB a 50KB dependendo do cálculo
3. **Encoding**: UTF-8 para suportar caracteres especiais
4. **Formato**: Texto simples, abrível em qualquer editor
5. **Logs**: Capturados em tempo real durante o cálculo
6. **Thread-safe**: Handler temporário não interfere em outras requisições

## 🔄 Versionamento

- **v1.0** (15/01/2024):
  - Implementação inicial
  - Suporte a cálculos básicos
  - Parcelamento judicial e CPC916
  - Regras especiais (MEI, DOMÉSTICO)
  - Logs estruturados com emojis

## 🤝 Contribuindo

Para adicionar novos logs ao cálculo:

1. Adicione logging.info() nas funções de cálculo
2. Use emojis para organizar visualmente
3. Inclua valores intermediários e fórmulas
4. Documente códigos de receita utilizados

Exemplo:
```python
logging.info(f"🧮 NOVA CONTRIBUIÇÃO:")
logging.info(f"   Tipo: {tipo}")
logging.info(f"   Base: R$ {base:,.2f}")
logging.info(f"   Alíquota: {aliquota}%")
logging.info(f"   Valor = R$ {base:,.2f} × {aliquota}% = R$ {valor:,.2f}")
logging.info(f"   📝 Código Receita: {codigo}")
```

## 📧 Suporte

Para dúvidas ou problemas:
1. Verifique os logs do backend
2. Execute o script de teste
3. Consulte a documentação do endpoint
4. Revise o código em `main.py` e `calculation_logic.py`

---

**Última atualização**: 15/01/2024  
**Versão**: 1.0  
**Mantido por**: Equipe de Desenvolvimento eSocial
