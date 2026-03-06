# sistema de draft do s-2500 — como funciona hoje

## o que é o draft

o draft é um intermediário entre o formulário do frontend e o banco de dados. em vez de salvar cada campo direto nas tabelas do banco, o sistema junta TODOS os dados do wizard em um único objeto JSON gigante (`formData`) e grava isso numa coluna de texto chamada `form_data` dentro da tabela `s2500_drafts`.

funciona assim:

```
[frontend wizard]  →  monta JSON com tudo  →  POST /api/s2500/draft  →  grava JSON inteiro no campo form_data
```

## por que o s-2500 tem draft e o s-2501 não

o s-2501 foi o primeiro evento implementado. ele salva direto em tabelas normalizadas (ide_trabs, calc_tribs, info_cr_contribs, etc). cada campo vai pra sua coluna no banco, sem intermediário JSON.

o s-2500 veio depois, com um wizard de 8 steps e dados mais complexos (contratos, períodos, estabelecimentos, remuneração). na hora de implementar, escolheram o atalho: gravar tudo como JSON numa coluna text e "resolver depois".

## como o fluxo funciona no código

### 1. frontend (wizard)

o `WizardS2500.js` usa o hook `useAutoSave.js` que monta um payload assim:

```javascript
const payload = {
    company_id: companyId,
    employee_id: employeeId,
    formData: formData,       // ← JSON GIGANTE com tudo
    status: 'draft'
};
axios.post('/api/s2500/draft', payload);
```

o `formData` é um objeto com TODA a informação do wizard:
- `ideEvento` (step 1)
- `ideEmpregador` (step 2)
- `infoProcesso` (step 3)
- `ideTrab` (step 4)
- `infoContr` (step 5)
- `infoBaseTrib` → `idePeriodo` (step 6)
- `validacao` (step 7)
- `xmlGerado` (step 8)

### 2. backend — salvamento (`POST /api/s2500/draft`)

no `main.py` (linha ~3450), o endpoint recebe o payload e:

1. extrai `cpf_trab` e `nr_proc_trab` do JSON
2. procura se já existe draft para essa empresa+funcionário+processo
3. **grava o JSON inteiro** como texto → `existing.form_data = json.dumps(form_data)`
4. atualiza campos indexados na tabela draft (cpf_trab, nr_proc_trab, nm_trab, status)
5. atualiza cache s2500_worker_cache (para compartilhar dados com S-2501)
6. **em seguida**, chama `_sync_s2500_draft_to_tables()` para replicar os dados nas tabelas normalizadas

### 3. a sincronização — _sync_s2500_draft_to_tables()

essa função (linha ~3622) faz o trabalho de "espelhar" o JSON nas tabelas normalizadas:

1. **deleta TUDO** do draft nessas tabelas (s2500_ide_evento, s2500_ide_empregador, s2500_info_processo, s2500_ide_trab, s2500_info_contr, s2500_ide_estab, s2500_ide_periodo, s2500_remuneracao)
2. **recria TUDO** lendo do JSON

ou seja: a cada save, limpa e recria TODOS os registros. não faz update campo a campo.

### 4. a reconstrução — _reconstruct_form_data_from_tables()

quando o frontend pede pra carregar um draft (`GET /api/s2500/draft/{id}`), o backend tem duas opções:

1. `_reconstruct_form_data_from_tables()` → lê das tabelas normalizadas e monta o JSON
2. `_get_form_data()` (marcado como **LEGADO**) → lê direto do campo `form_data` (JSON blob)

o código tenta a opção 1 primeiro. se as tabelas estiverem vazias, cai na opção 2. isso mostra que a intenção era migrar pras tabelas, mas o JSON blob continua sendo a "fonte da verdade" no save.

## estrutura no banco

### tabela principal: s2500_drafts

| coluna | tipo | o que guarda |
|--------|------|-------------|
| id | INTEGER PK | identificador |
| form_data | TEXT | **JSON gigante com TUDO** |
| cpf_trab | VARCHAR(11) | extraído do JSON para indexação |
| nm_trab | VARCHAR(200) | extraído do JSON |
| nr_proc_trab | VARCHAR(50) | extraído do JSON |
| nr_insc | VARCHAR(14) | extraído do JSON |
| status | VARCHAR(20) | draft / generated / sent |
| xml_gerado | TEXT | XML do eSocial |
| xml_assinado | TEXT | XML assinado |
| xml_retorno | TEXT | retorno eSocial |
| protocolo | VARCHAR(200) | protocolo envio |
| nr_recibo | VARCHAR(200) | número recibo |
| + ~20 colunas de workflow | | assinatura, envio, consulta, erros, etc |

### tabelas normalizadas (espelho do JSON)

| tabela | FK | dados |
|--------|-----|-------|
| s2500_ide_evento | draft_id | indRetif, tpAmb, procEmi, verProc |
| s2500_ide_empregador | draft_id | tpInsc, nrInsc, ideResp |
| s2500_info_processo | draft_id | origem, nrProcTrab, dtSent, ufVara, codMunic, idVara |
| s2500_ide_trab | draft_id | cpfTrab, nmTrab, dtNascto |
| s2500_info_contr | draft_id | tpContr, indContr, codCateg, matricula, ~30 campos |
| s2500_ide_estab | info_contr_id | tpInsc, nrInsc, compIni, compFim, indReperc |
| s2500_ide_periodo | draft_id + info_contr_id | perRef, vrBcCpMensal, vrInss, vrBcFGTS, etc |
| s2500_remuneracao | info_contr_id | dtRemun, vrSalFx, undSalFixo |

**total: 1 tabela JSON + 8 tabelas normalizadas**

## o problema

o sistema atual tem **dupla escrita**: grava o JSON inteiro E replica nas tabelas normalizadas. isso significa:

1. **redundância** — mesmos dados gravados 2x em formatos diferentes
2. **risco de dessincronização** — se a sync falhar (e ela pode falhar, está dentro de try/except), o JSON fica desatualizado em relação às tabelas
3. **performance** — a cada save, deleta e recria TODOS os registros relacionados, mesmo que tenha mudado só 1 campo
4. **JSON blob opaco** — não dá pra fazer query/filtro/join diretamente no JSON. se quiser buscar "todos os drafts com codCateg=101", tem que parsear o JSON de cada um
5. **complexidade** — precisa manter 2 funções de conversão (`_sync_to_tables` e `_reconstruct_from_tables`) que fazem o inverso uma da outra
6. **tamanho** — o JSON blob inclui campos vazios, arrays vazios, e toda a estrutura aninhada. draft com 50 períodos pode ter 100KB+ de texto

## como o s-2501 faz (sem draft)

o s-2501 (MainForm.js) salva direto em tabelas normalizadas via `POST /evtcontproc/`:

```
[frontend MainForm]  →  formata dados  →  POST /evtcontproc/  →  grava direto em tabelas ORM
```

no backend (main.py ~linha 744):
- cria/atualiza `IdeEmpregador` direto na tabela
- cria/atualiza `IdeTrab` direto na tabela
- cria/atualiza `EvtContProc` direto na tabela
- limpa e recria `CalcTrib` + `InfoCRContrib`
- limpa e recria `InfoCRIRRF` + subtabelas

**não tem coluna `form_data`**. não tem JSON intermediário. cada campo vai pra sua coluna no banco.

## resumo visual

```
S-2500 (COM draft):
  wizard → JSON blob (formData) → s2500_drafts.form_data (TEXT)
                                       ↓ (sync)
                                   tabelas normalizadas (8 tabelas)

S-2501 (SEM draft):
  MainForm → dados formatados → tabelas normalizadas diretamente
```

o draft foi um atalho de implementação. funciona, mas duplica trabalho e adiciona complexidade desnecessária.
