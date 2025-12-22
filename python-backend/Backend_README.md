# Backend - Resumo das Alterações (Cálculo, Pré-visualização e CRUD)

Este documento resume as alterações implementadas para a funcionalidade de cálculo de parcelamento, a introdução de um fluxo de pré-visualização, e a correção de operações de salvamento e exclusão de dados.

## Objetivo Principal
O objetivo é estender a funcionalidade de cálculo existente para incluir opções de parcelamento, permitir uma pré-visualização interativa dos cálculos sem salvar no banco de dados, e garantir que as operações de Salvar, Consultar e Excluir funcionem de forma completa e robusta.

## Arquitetura do Fluxo de Trabalho (Pós-Alterações)
1.  **Calcular (Pré-visualização):** O usuário preenche os dados do formulário e clica em "Calcular". O frontend envia os dados para o endpoint `/calculate-preview/{cpf}`. O backend executa os cálculos em memória (sem salvar nada) e retorna os resultados (`ResultCalc` e `parcelamentos`). O frontend exibe esses resultados nos modais.
2.  **Salvar:** Após verificar os resultados da pré-visualização, o usuário clica em "Salvar / Editar". O frontend envia os dados originais do formulário **juntamente com os resultados do cálculo** para o endpoint `/evtcontproc/`. O backend então salva (ou atualiza) o trabalhador e todos os seus dados associados, incluindo os resultados dos cálculos, no banco de dados.
3.  **Consultar:** O usuário clica em "Consultar". O frontend chama o endpoint `/workers/` para obter uma lista de CPFs cadastrados. Uma modal é exibida, permitindo ao usuário selecionar um CPF. Ao selecionar, a aplicação chama o endpoint `/evtcontproc/{cpf}` para carregar todos os dados daquele trabalhador para o formulário.
4.  **Excluir:** O usuário clica em "Excluir". O frontend chama o endpoint `/calculation/{cpf}`. O backend então localiza o trabalhador e apaga **todos os registros associados em cascata** (`CalcTrib`, `InfoCRIRRF`, `InfoIR`, `ResultCalc`, `parcelamento`, etc.), garantindo uma limpeza completa dos dados.

## Alterações Implementadas (Backend)

### `schemas.py`
-   O schema `S2501Create` foi atualizado para incluir os campos opcionais `result_calcs: Optional[List['ResultCalc']]` e `parcelamentos: Optional[List['Parcelamento']]`, permitindo que os resultados dos cálculos sejam recebidos durante a operação de salvamento.
-   Foram adicionados os schemas `CalculationPreviewRequest` e `CalculationPreviewResult` para gerenciar as requisições e respostas do novo fluxo de pré-visualização.
-   Corrigido um `NameError` que impedia a inicialização do servidor, utilizando "forward references" (aspas nos tipos) para as classes que eram usadas antes de sua definição.
-   **Nova Alteração:** Reestruturação significativa dos schemas `...Create` para refletir a hierarquia aninhada dos modelos ORM, tornando os campos opcionais (`Optional[...] = None`) onde apropriado e fornecendo listas vazias (`[]`) como padrão para listas opcionais. Isso garante que o backend possa validar corretamente payloads JSON com dados parciais ou ausentes sem erros.

### `calculation_logic.py`
-   Uma nova função, `calculate_preview(...)`, foi criada. Ela contém a lógica de cálculo de tributos e parcelamentos, mas opera em dados em memória (recebidos do frontend) e retorna os resultados sem persistir no banco de dados.
-   Foi adicionado um log detalhado (`[PREVIEW-CALC-DETAIL]`) para depurar e verificar os percentuais e bases de cálculo utilizados.

### `main.py`
-   **Endpoint de Pré-visualização:** Criado o endpoint `@app.post("/calculate-preview/{cpf}")` que utiliza a função `calculate_preview` para fornecer os resultados de cálculo de forma transiente.
-   **Endpoint de Salvamento (`/evtcontproc/`):** A função `create_evtcontproc` foi significativamente refatorada para:
    -   Receber e processar os `result_calcs` e `parcelamentos` enviados pelo frontend.
    -   Garantir a limpeza completa de registros antigos (`CalcTrib`, `InfoCRIRRF`, `InfoIRComplem`, etc.) antes de salvar novos dados, corrigindo um bug de dados órfãos.
    -   Corrigido um `IndentationError` crítico que impedia a inicialização do servidor.
    -   **Nova Alteração:** A lógica de processamento foi extensivamente modificada para criar e associar corretamente os objetos aninhados (como `InfoIR`, `InfoRRA`, `DedDepen`, `PenAlim`, `InfoProcRet` e seus filhos) a partir da nova estrutura hierárquica dos schemas Pydantic. Isso inclui a criação condicional de sub-objetos com base na presença de dados no payload.
-   **Endpoint de Exclusão (`/calculation/{cpf}`):** A função `delete_calculation` foi completamente reescrita. A nova lógica agora carrega o trabalhador e todos os seus dados relacionados em memória antes de apagar o registro principal, garantindo que o `cascade="all, delete-orphan"` do SQLAlchemy funcione de forma eficaz e apague todos os dados dependentes (`info_irs`, `evt_cont_procs`, etc.), resolvendo o problema de exclusão incompleta.
-   **Endpoint de Listagem (`/workers/`):** Criado o endpoint `@app.get("/workers/")` para retornar a lista de CPFs de todos os trabalhadores cadastrados, dando suporte à nova modal de consulta no frontend.

### `database.py`
-   Analisado e confirmado que a configuração para SQLite (`check_same_thread`, `timeout`, `WAL`) estava correta, levando à conclusão de que o erro `database is locked` era causado por um processo externo (DB Browser).

## Identificação e Resolução de Problemas Recentes

Esta seção documenta os problemas encontrados e as soluções implementadas para garantir a persistência correta dos dados aninhados:

1.  **`NameError` em `schemas.py`:**
    *   **Problema:** Após a reestruturação inicial dos schemas para aninhamento, foi detectado um `NameError` devido à ordem de definição das classes Pydantic. Classes filhas estavam sendo referenciadas antes de serem definidas.
    *   **Resolução:** O arquivo `schemas.py` foi reordenado para garantir que todas as classes Pydantic fossem definidas em ordem de dependência (da mais dependente para a menos dependente), resolvendo o erro de inicialização do servidor.

2.  **Falha na Persistência de Tabelas Aninhadas (`benef_pens`, `ded_depens`, `desp_proc_juds`, etc.):**
    *   **Problema:** Após as refatorações iniciais, várias tabelas aninhadas (listadas pelo usuário) não estavam sendo populadas. A depuração revelou que o frontend estava enviando `null` explicitamente para objetos aninhados que não continham dados, fazendo com que o backend ignorasse a criação desses registros.
    *   **Resolução (Backend):** Os schemas Pydantic foram ajustados para tornar esses campos explicitamente `Optional` e permitir listas vazias como padrão, permitindo que o backend validasse payloads sem dados completos.
    *   **Resolução (Frontend - `MainForm.js`):** A função `formatDataForBackend` no frontend foi refatorada para construir o payload JSON de forma hierárquica, garantindo que objetos aninhados sem dados fossem omitidos ou enviados como objetos/listas vazias (`{}` ou `[]`), em vez de `null`.

3.  **`SAWarning` de Múltiplos Registros para Relação Um-para-Um:**
    *   **Problema:** Durante as operações de consulta (`GET`), o SQLAlchemy emitia um `SAWarning` (`Multiple rows returned with uselist=False for lazily-loaded attribute 'InfoCRIRRF.infoIR'`). Isso indicava que o banco de dados continha múltiplas entradas para uma relação um-para-um (ex: vários `InfoIR`s para um único `InfoCRIRRF`), o que é uma inconsistência de dados.
    *   **Resolução:** Embora este problema fosse uma inconsistência de dados pré-existente e não diretamente um bug de código na lógica de salvamento mais recente, ele foi mitigado pela recomendação de limpeza do banco de dados para garantir um estado consistente para testes. As refatorações da função `create_evtcontproc` devem prevenir a introdução de novas inconsistências desse tipo.

## Estado Atual
Todas as funcionalidades de backend (Salvar, Consultar, Excluir, Pré-visualização de Cálculo) foram implementadas e os bugs reportados (salvamento incompleto, exclusão incompleta, erros de inicialização e cálculo incorreto na exibição) foram corrigidos. A persistência de dados em tabelas aninhadas foi totalmente validada, e o sistema agora lida corretamente com a submissão de dados parciais do frontend. O sistema está funcional e aguardando os próximos passos.

## Próximos Passos Sugeridos
O trabalho no backend para esta fase está concluído. Podemos continuar com novas funcionalidades ou ajustes finos conforme necessário.

### Integração com Frontend (observações importantes)

- O frontend (`frontend/src/MainForm.js`) passou por ajustes para suportar inputs dinâmicos de ajuste anual de GILRAT. Pontos relevantes para o backend:
    - O frontend envia, ao salvar (`POST /evtcontproc/`), um campo `gilrat_adjustments` no formato array: `[{ "ano": 2024, "percentual": 1.5 }, ...]`. O backend deve aceitar e persistir esse array quando presente no payload.
    - Ao solicitar pré-visualização (`POST /calculate-preview/{cpf}`) o frontend NÃO envia `gilrat_adjustments` — o cálculo deve ler os ajustes GILRAT já persistidos no banco de dados (quando aplicável). Isso evita divergências entre cálculo em memória e dados persistidos.
    - Payloads do frontend são montados por `formatDataForBackend` (frontend) que:
        - Converte campos monetários formatados (ex.: "1.234,56") para números com ponto decimal (ex.: "1234.56").
        - Omite objetos aninhados vazios (envia `{}` ou `[]` quando apropriado, evita `null`), para evitar perda de persistência de tabelas filhas.
    - Para depuração: checar endpoints `/api/fae/` e `/tipodepen/` — o frontend carrega estas listas no mount para popular selects (`Alíquota FAE` e `Tipo de Dependente`).
