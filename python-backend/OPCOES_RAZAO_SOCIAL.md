# Opções para Popular Razão Social nos Relatórios

**Data:** 06/02/2026  
**Status Atual:** Nome do Trabalhador ✅ funcionando | Razão Social ❌ faltando

---

## 🔍 Diagnóstico

### ✅ O que está funcionando:
- **Nome do Trabalhador**: Aparece corretamente nos relatórios (CSV, PDF, Excel)
  - Exemplo: `STHEFANNY GUIMARAES DE OLIVEIRA`
  - Fonte: MongoDB `formData.ideTrab.nmTrab`

### ❌ O que está faltando:
- **Razão Social**: Aparece como `N/A` nos relatórios
  - MongoDB `formData.ideEmpregador` não tem campos `nmRazao` ou `nmEmpresa`
  - Estrutura atual no MongoDB:
    ```json
    {
      "tpInsc": "1",
      "nrInsc": "10970887000102",
      "ideResp": null
    }
    ```

### 🏢 Onde a Razão Social EXISTE:
- **SQLite** (tabela `ide_empregadors`):
  - Empresa ID 12, CNPJ `10.970.887/0001-02`
  - `razao_social`: Populado quando consulta Simples Nacional via SERPRO

---

## 📋 Opções de Solução

### **Opção 1: Script de Migração Automática (RECOMENDADA)**
Popular `nmRazao` no MongoDB a partir dos dados do SQLite

**Vantagens:**
- ✅ Corrige todos os processos existentes de uma vez
- ✅ Não precisa recalcular nada
- ✅ Execução rápida (segundos)
- ✅ Não altera dados sensíveis (só adiciona campo faltante)

**Como funciona:**
1. Buscar todos os drafts S-2500 no MongoDB
2. Para cada draft, identificar o CNPJ em `ideEmpregador.nrInsc`
3. Consultar `razao_social` no SQLite (tabela `ide_empregadors`)
4. Atualizar MongoDB adicionando `nmRazao` e `nmEmpresa`

**Arquivo a criar:**
- `migrar_razao_social_mongodb.py`

**Comando:**
```bash
python migrar_razao_social_mongodb.py
```

---

### **Opção 2: Recalcular Processo com Frontend Atualizado**
Refazer o cálculo para que o frontend envie `nmRazao`

**Vantagens:**
- ✅ Garante dados 100% atualizados
- ✅ Testa o fluxo completo corrigido

**Desvantagens:**
- ❌ Precisa refazer cálculo manualmente para cada processo
- ❌ Pode alterar valores se SELIC mudou
- ❌ Trabalhoso se tiver muitos processos

**Mudanças já implementadas no frontend:**
```javascript
// MainForm.js linha ~4075
dataForBackend.ideEmpregador = {
    ...dataForBackend.ideEmpregador,
    nmRazao: simplesNacionalData?.razao_social || null,
    nmEmpresa: simplesNacionalData?.razao_social || null
};
```

**Passos:**
1. Abrir frontend (porta 5173)
2. Consultar CNPJ novamente (vai popular `simplesNacionalData`)
3. Clicar "Calcular Prévia"
4. Gerar relatório

---

### **Opção 3: Fallback Dinâmico nos Relatórios**
Modificar relatórios para buscar razão social do SQLite quando não houver no MongoDB

**Vantagens:**
- ✅ Funciona para processos antigos e novos
- ✅ Não precisa migração de dados

**Desvantagens:**
- ❌ Adiciona query extra ao gerar relatório
- ❌ Performance ligeiramente menor
- ❌ MongoDB continua incompleto

**Mudanças necessárias:**
```python
# Nos 3 arquivos de relatório (PDF, CSV, Excel)
if razao_social == 'N/A' and empresa:
    # Tentar buscar no SQLite se empresa existe
    razao_social = empresa.razao_social or empresa.nome_fantasia or empresa.nome
```

**Arquivos a modificar:**
- `services/relatorio_pdf_service.py`
- `services/relatorio_csv_service.py`
- `services/relatorio_excel_service.py`

---

## 🎯 Recomendação Final

**Combinar Opção 1 + Opção 3:**

1. **Imediato**: Implementar Opção 3 (fallback SQLite)
   - Resolve problema agora mesmo
   - Funciona para todos os processos (antigos e novos)

2. **Depois**: Executar Opção 1 (migração MongoDB)
   - Corrige dados históricos
   - MongoDB fica completo e consistente

3. **Garantia**: Frontend já está corrigido (Opção 2)
   - Novos processos já vão salvar `nmRazao` corretamente

---

## 📊 Status das Correções Implementadas

### ✅ Já Implementado:

1. **Frontend (MainForm.js)**:
   - Linha ~4075: Adiciona `nmRazao` e `nmEmpresa` ao payload

2. **Backend S-2501 (main.py)**:
   - Linha ~770: Salva `razao_social` ao consultar Simples Nacional

3. **Relatórios (3 arquivos)**:
   - Suporte para `ideTrab` como dict ou list
   - Busca no MongoDB primeiro, depois SQLite

4. **Relatório PDF**:
   - Já tem lógica completa de fallback

### ⏳ Pendente:

1. **Migração de dados MongoDB** (Opção 1)
2. **Fallback SQLite em CSV/Excel** (Opção 3)

---

## 🔧 Scripts de Teste Criados

1. **verificar_cache_nomes.py**
   - Verifica estrutura de colunas SQLite vs MongoDB
   - Mostra onde os dados existem

2. **testar_busca_nomes.py**
   - Diagnóstico detalhado de um processo específico
   - Mostra estrutura exata do MongoDB

3. **testar_relatorio_completo.py**
   - Testa geração de PDF, CSV e Excel
   - Mostra se nomes aparecem corretamente

---

## 📝 Próximos Passos (Quando Retomar)

1. Escolher estratégia: Opção 1, 2, 3 ou combinação
2. Se Opção 1: Criar e executar `migrar_razao_social_mongodb.py`
3. Se Opção 3: Adicionar fallback SQLite em CSV/Excel
4. Testar com `testar_relatorio_completo.py`
5. Validar em produção

---

**Arquivos modificados nesta sessão:**
- ✅ `frontend/src/MainForm.js` - Adiciona nmRazao ao payload
- ✅ `python-backend/main.py` - Salva razao_social na consulta Simples
- ✅ `python-backend/services/relatorio_csv_service.py` - Busca nomes MongoDB
- ✅ `python-backend/services/relatorio_excel_service.py` - Busca nomes MongoDB
- ✅ `python-backend/services/relatorio_dctfweb_service.py` - Suporte dict/list

**Resultado atual dos testes:**
```
✅ Nome: STHEFANNY GUIMARAES DE OLIVEIRA
❌ Razão Social: N/A
```
