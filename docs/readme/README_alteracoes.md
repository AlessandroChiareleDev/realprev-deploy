### README de Alterações do Projeto s2501

#### Data: 9 de Dezembro de 2025

#### Resumo Geral:
Foram implementadas funcionalidades para o ajuste anual de GILRAT no frontend e backend, juntamente com melhorias significativas na exibição dos resultados de cálculo e no gerenciamento de dados. O processo envolveu a correção de diversos bugs de persistência e validação.

#### Alterações Detalhadas:

1.  **Funcionalidade de Ajuste Anual de GILRAT:**
    *   **Frontend (`frontend/src/MainForm.js`):**
        *   Adicionados campos de input dinâmicos para o percentual de ajuste GILRAT por ano, baseados no período `perprocini` e `perprocfim`.
        *   Implementada lógica para inicializar esses campos com `1` (ou valor salvo) e atualizar o estado `gilratAdjustments`.
        *   Os valores de ajuste são enviados ao backend nas operações de **Salvar** e **Calcular**.
    *   **Backend (`python-backend/schemas.py`):**
        *   Adicionado o campo `gilrat_adjustments` aos schemas `S2501Create` (para salvar) e `CalculationParameters` (para calcular).
    *   **Backend (`python-backend/main.py`):**
        *   A função `create_evtcontproc` agora persiste os `gilrat_adjustments` do frontend na tabela `AjusteGilrat`.
        *   O `calculate` endpoint foi atualizado para **não** passar `gilrat_adjustments` como parâmetro para a lógica de cálculo (já que ela busca do banco).
    *   **Backend (`python-backend/calculation_logic.py`):**
        *   A lógica de cálculo foi restaurada para ler os percentuais de ajuste GILRAT diretamente da tabela `AjusteGilrat` do banco de dados (garantindo o uso de dados persistidos).

2.  **Melhorias na Exibição e Persistência dos Cálculos:**
    *   **Frontend (`frontend/src/MainForm.js`):**
        *   **Correção de Recarregamento de Dados (`useEffect`):** A lógica de geração de períodos foi ajustada para mesclar os dados de cálculo existentes (`calculoTributos`) ao recarregar/consultar, evitando a perda de dados.
        *   **Componente de Modal de Resultados (`ResultadosModal`):**
            *   O antigo `ConsultaTributosModal` foi substituído por um novo `ResultadosModal` genérico.
            *   Este modal agora exibe os resultados do cálculo (`ResultCalc`) de forma dinâmica, mostrando apenas as colunas com valores numéricos maiores que zero ou strings não vazias, e formatando os valores para moeda (BRL).
            *   Implementado `useState` para `calculationResults` e sua população em `handleQuery`.
        *   **Movimentação do Botão "Calcular":** O botão principal "Calcular" foi movido para dentro do `fieldset` "Cálculo de Tributos".
        *   **Botão "Excluir Cálculo":** Adicionado um botão "Excluir Cálculo" que invoca uma função no backend para limpar os dados.
    *   **Backend (`python-backend/models.py`):**
        *   Adicionada a relação entre `IdeTrab` e `ResultCalc` (`result_calcs`).
        *   **CRÍTICO:** `DECIMAL` columns em `ResultCalc` e `parcelamento` agora têm `default=Decimal("0.00")` no nível do Python/SQLAlchemy, e `from decimal import Decimal` foi importado. Isso resolveu os erros de validação que impediam o salvamento completo.
    *   **Backend (`python-backend/schemas.py`):**
        *   Criado um schema `ResultCalc` e adicionado `result_calcs` ao schema `IdeTrab` (para consulta).
        *   Todos os campos numéricos (`float`) no `ResultCalc` schema foram tornados `Optional[float] = None` para lidar com valores `None` de registros antigos ou não preenchidos no banco de dados, evitando `ResponseValidationError` ao carregar dados.
    *   **Backend (`python-backend/main.py`):**
        *   A query para `read_evtcontproc_by_cpf` foi atualizada para carregar a relação `result_calcs`.
        *   Adicionada função `delete_calculation` (`DELETE /calculation/{cpf}`) que apaga `ResultCalc`, `parcelamento` e `AjusteGilrat` para o CPF/processo informado.
    *   **Backend (`python-backend/calculation_logic.py`):**
        *   Adicionada lógica para atualizar a tabela `CalcTrib` com os resultados de INSS (`vrinss`, `vrinss13`) da `ResultCalc` após o cálculo. Isso garante que o frontend exiba os resultados atualizados ao consultar.

#### Problemas Resolvidos Durante o Processo:

*   **`IndentationError` no Backend (`models.py`):** Corrigido erro de indentação.
*   **Erros de `eslint` no Frontend (`no-undef`, `already declared`):** Corrigidos por uma reescrita cuidadosa do `MainForm.js` que eliminou referências antigas e duplicações.
*   **`sqlalchemy.exc.InvalidRequestError` (relacionamento):** Corrigida a definição incorreta do relacionamento `DedSusp.benefPen` em `models.py`.
*   **`fastapi.exceptions.ResponseValidationError` e problema de "no save":** Corrigido ao adicionar `default=Decimal("0.00")` nos modelos e, principalmente, ao tornar os campos numéricos no `ResultCalc` schema opcionais (`Optional[float] = None`). Isso permitiu que a resposta do backend fosse serializada corretamente e o `db.commit()` fosse executado, resolvendo o problema de salvamento.

#### Data: 16 de Dezembro de 2025

#### Resumo Geral:
Implementação de correção abrangente para a persistência de dados aninhados no backend e ajustes finos na formatação de campos no frontend para melhorar a experiência do usuário e garantir a integridade dos dados.

#### Alterações Detalhadas:

1.  **Persistência de Dados Aninhados (Backend & Frontend):**
    *   **Problema Inicial:** Tabelas aninhadas como `benef_pens`, `ded_depens`, `desp_proc_juds`, `ide_advs`, `info_cr_contribs`, `info_proc_rets`, `info_rras`, `info_valores`, `pen_alims` e `rend_isen0561s` não estavam sendo populadas após o salvamento. A causa foi identificada como uma discrepância na estrutura dos dados enviados pelo frontend (plana, com `null`s para objetos vazios) em relação à expectativa hierárquica do backend.
    *   **Backend (`python-backend/schemas.py`):**
        *   Reestruturação hierárquica dos schemas Pydantic (`...Create` models) para espelhar a estrutura aninhada dos modelos ORM do SQLAlchemy.
        *   Campos opcionais dentro de objetos aninhados foram definidos como `Optional[...] = None` e listas como `List[...] = []` para permitir o envio de dados parciais sem erros de validação.
        *   Correção de `NameError` devido à ordem incorreta de definição das classes Pydantic.
    *   **Backend (`python-backend/main.py`):**
        *   A função `create_evtcontproc` foi extensivamente refatorada para processar corretamente a nova estrutura hierárquica dos schemas Pydantic, garantindo a criação e associação correta de todos os objetos aninhados com base na presença de dados.
        *   Removidos logs de depuração temporários.
    *   **Frontend (`frontend/src/MainForm.js`):**
        *   A função `formatDataForBackend` foi refatorada para construir o payload JSON com a estrutura hierárquica correta, garantindo que objetos ou listas aninhados sem dados sejam omitidos ou enviados como `{}` ou `[]`, ao invés de `null`. Esta foi a solução chave para o problema de persistência.

2.  **Formatação e Comportamento de Input (Frontend - `frontend/src/MainForm.js`):**
    *   **Problema Inicial:** Campos com formatação específica (valores monetários, CPF, data, número de processo judicial) não estavam exibindo a formatação em tempo real ou tinham comportamentos inconsistentes de `maxLength`.
    *   **Refatoração de `handleInputChange`:**
        *   A lógica de formatação foi centralizada na função `handleInputChange`, garantindo que todos os campos relevantes (incluindo aqueles em seções aninhadas como `dedSusp`, `benefPen`, `infoDep`, `calculoTributos`, `infoCRContrib`) tivessem seus valores processados pelas funções de formatação apropriadas antes de atualizar o estado do formulário. Isso resolveu a inconsistência de formatação visual entre os campos.
    *   **Ajustes de `maxLength`:**
        *   `Cálculos de Tributos` (`vrBcCpMensal`, `vrinss`, `vrBcCp13`, `vrinss13`): `maxLength` ajustado para 14 caracteres.
        *   `RRA` (`qtdMesesRRA`): `maxLength` ajustado para 3 caracteres.
        *   `Processos de Não Retenção de Tributos` (`nrProcRet`, `codSusp`):
            *   `nrProcRet`: `maxLength` dinâmico (25 para Judicial, 20 para Administrativo) ajustado e corrigida a inversão lógica.
            *   `codSusp`: `maxLength` ajustado para 14 caracteres.
        *   `Deduções Suspensas` (`vlrDedSusp`): `maxLength` ajustado para 14 caracteres.
        *   `Beneficiários da Pensão` (`cpfDep`, `vlrDepenSusp`): `maxLength` de 14 caracteres para ambos.
        *   `Dependentes não Cadastrados` (`cpfDep`, `dtNascto`): `maxLength` de 14 para CPF e 10 para data de nascimento.
    *   **Melhoria em `formatProcessoJudicial`:** A função foi refatorada para aplicar a formatação do número do processo judicial de forma incremental, melhorando significativamente a experiência de digitação e acompanhando a entrada do usuário em tempo real.
    *   Removidos logs de depuração temporários.

3.  **Resolução de Inconsistência de Banco de Dados (`SAWarning`):**
    *   **Problema:** Durante o processo, foi observada uma `SAWarning` (`Multiple rows returned with uselist=False`) ao carregar dados do banco, indicando inconsistência (múltiplos registros para relações um-para-um).
    *   **Resolução:** Aconselhada e realizada a limpeza do banco de dados para eliminar os dados inconsistentes. As refatorações de backend devem prevenir futuras inconsistências desse tipo.

## Estado Atual
Todas as funcionalidades de backend (Salvar, Consultar, Excluir, Pré-visualização de Cálculo) foram implementadas e os bugs reportados (salvamento incompleto, exclusão incompleta, erros de inicialização, cálculo incorreto na exibição, e problemas de persistência de dados aninhados) foram corrigidos. As formatações e comportamentos de input do frontend foram ajustados para proporcionar uma experiência de usuário consistente e funcional. O sistema está funcional e robusto para lidar com submissões de dados parciais.

## Próximos Passos Sugeridos
O trabalho no backend e nos ajustes de formatação do frontend para esta fase está concluído. Podemos continuar com novas funcionalidades ou ajustes finos conforme necessário.

## Frontend — Ajustes recentes (Data: 17 de Dezembro de 2025)

- Funcionalidade: Ajustes GILRAT por Ano (Frontend)
    - `frontend/src/MainForm.js`:
        - Gera inputs de ajuste de GILRAT dinamicamente para cada ano entre `perprocini` e `perprocfim`. Valores novos recebem default `"1"`; valores existentes são preservados.
        - No salvamento, `gilrat_adjustments` é enviado como array de objetos: `[{ ano, percentual }]`.
        - O botão "Calcular" (pré-visualização) NÃO envia `gilrat_adjustments` — o cálculo de pré-visualização deve usar os ajustes já persistidos no banco (se houver), evitando enviar ajustes temporários no payload de preview.
        - O `formatDataForBackend` foi reforçado para:
            - Converter campos de moeda para número (ponto decimal) antes de enviar.
            - Omitir campos/objetos vazios (sem enviar `null`), evitando problemas de persistência de dados aninhados.
        - Adicionados carregamentos automáticos:
            - `GET /api/fae/` → popula select `Alíquota FAE`.
            - `GET /tipodepen/` → popula select `Tipo de Dependente`.
        - Correções de UI/UX e validações adicionais (modais, campos processuais, validação de pensão alimentícia).

- Testes rápidos sugeridos:
    1. Preencher `Início` / `Fim` (mm/aaaa) → confirmar inputs de GILRAT por ano aparecem.
    2. Editar valores de GILRAT e clicar `Salvar` → inspecionar payload enviado (expect: `gilrat_adjustments` como array).
    3. Clicar `Calcular` → confirmar requisição `POST /calculate-preview/{cpf}` NÃO contém `gilrat_adjustments`.
    4. `Consultar` → confirmar que valores `ajuste_gilrat` (ou campo retornado) são carregados e populam os inputs.

# Atualizações e Correções Recentes (17 de Dezembro de 2025)

Este documento detalha as principais atualizações e correções implementadas para resolver um problema de persistência de dados no processo de cálculo e salvamento.

## Problema Original
O problema reportado era que os "dados do cálculo" não estavam sendo salvos no sistema, resultando na perda de informações após o salvamento.

## Correções Implementadas

Foram realizadas diversas investigações e implementadas as seguintes correções:

1.  **Ajuste na Gerenciamento de Estado do `useEffect` (Frontend - `MainForm.js`)**:
    *   **Detalhes**: Corrigido um `useEffect` na linha ~911 que era responsável por gerar os períodos de cálculo (`calculoTributos`). A lógica foi refatorada para garantir que a atualização do estado (`setFormData`) utilizasse o estado `prev` (anterior) de forma consistente, evitando condições de corrida e o uso de estado obsoleto (`stale state`). Isso resolveu um aviso do React (`react-hooks/exhaustive-deps`).
    *   **Impacto**: Garante que o array `calculoTributos` seja gerado ou atualizado corretamente com base nos períodos definidos, mantendo os dados existentes.

2.  **Refatoração da Persistência de `CalcTribs` (Backend - `main.py`)**:
    *   **Detalhes**: A lógica de salvamento da coleção `CalcTrib` (tributos calculados) no endpoint `POST /evtcontproc/` foi otimizada. Anteriormente, era feita uma exclusão manual seguida de adição. Isso foi alterado para uma substituição direta da coleção `db_ide_trab.calcTribs` por uma nova lista de objetos `CalcTrib`.
    *   **Impacto**: Utiliza a cascata `delete-orphan` do SQLAlchemy de forma mais idiomática e robusta, garantindo a atomicidade e correção na atualização dos registros `CalcTrib` associados ao `IdeTrab`.

3.  **Melhoria na Sincronização de Dados Pós-Salvamento (Frontend - `MainForm.js`)**:
    *   **Detalhes**: A função `handleSave` no frontend foi modificada para utilizar os dados retornados diretamente da resposta `200 OK` do backend (`POST /evtcontproc/`), em vez de disparar uma nova requisição `GET` (`handleQuery`) para buscar os dados logo após o salvamento.
    *   **Impacto**: Elimina uma potencial condição de corrida onde o frontend poderia buscar dados antigos antes que a transação de salvamento no backend estivesse totalmente propagada no banco de dados.

4.  **Garantia de Resposta Atualizada do Backend (Backend - `main.py`)**:
    *   **Detalhes**: No endpoint `POST /evtcontproc/`, após a conclusão do `db.commit()`, o objeto `IdeTrab` completo (incluindo todos os relacionamentos) é agora refetchido (buscado novamente) do banco de dados antes de ser retornado ao frontend.
    *   **Impacto**: Garante que a resposta do backend seja sempre a representação mais atualizada do estado do objeto salvo no banco de dados, evitando o envio de dados potencialmente "stale" (obsoletos) para o frontend.

5.  **Correção na Interpretação de Moeda (Frontend - `MainForm.js`)**:
    *   **Detalhes**: A função `unformatCurrency` foi ajustada para lidar corretamente com diferentes formatos de entrada de moeda. A versão anterior podia causar erros de conversão se o usuário digitasse números com ponto (`.`) como separador decimal. A nova lógica agora verifica a presença de vírgula (`,`) para determinar o formato (pt-BR) e realiza a conversão para o formato padrão do backend (com ponto como decimal) de forma mais inteligente.
    *   **Impacto**: Garante que os valores monetários digitados pelo usuário (seja com vírgula ou ponto como separador decimal) sejam interpretados e enviados corretamente ao backend, evitando que "1000" fosse salvo como "10", por exemplo.

6.  **Inclusão dos Resultados de Cálculo na Requisição de Salvamento (Frontend - `MainForm.js`)**:
    *   **Detalhes**: A principal causa do problema foi identificada: a função `handleSave` no frontend não estava incluindo o estado `calculationResults` (os resultados efetivos do cálculo) no payload enviado ao backend. Consequentemente, o backend, ao não receber esses dados, os deletava do banco.
    *   **Impacto**: Os resultados do cálculo são agora enviados corretamente ao backend, que os persistirá no banco de dados, resolvendo o problema central de "não salvar os dados do cálculo".

## Conclusão
As correções acima, especialmente a última, abordam a causa raiz do problema de persistência dos dados de cálculo, garantindo que as informações inseridas, calculadas e salvas sejam corretamente mantidas no sistema.

Diagnóstico detalhado dos relacionamentos das tabelas:

  Pontos Fortes

   * Relacionamentos Centrais: A cadeia principal de relacionamentos, como IdeTrab -> CalcTrib -> InfoCRContrib e as
     várias sub-classes de InfoCRIRRF, está bem estruturada com ForeignKey e relationship usando back_populates, o que é
     uma excelente prática.
   * Cascades: O uso de cascade="all, delete-orphan" é apropriado para garantir que, ao deletar um "pai" (como IdeTrab),
     todos os seus "filhos" (como CalcTrib) sejam deletados juntos.

  Pontos a Melhorar (Problemas Encontrados)

   1. Relacionamentos Unidirecionais (O Problema Mais Sério):
       * Onde: EvtContProc -> IdeEmpregador, IdeProc, IdeEvento.
       * Diagnóstico: Você definiu a relação a partir de EvtContProc para essas três classes, mas não definiu o caminho
         de volta (o back_populates). Por exemplo, a classe IdeEmpregador não tem um relationship apontando de volta
         para EvtContProc.
       * Impacto: Isso cria uma relação de "mão única". O SQLAlchemy consegue lidar com isso, mas pode levar a
         comportamentos inesperados, especialmente durante o carregamento e a persistência de dados. A boa prática é
         sempre ter um caminho de ida e volta (bidirecional).

   2. Uso Inconsistente de `backref` e `back_populates`:
       * Onde: Na classe IdeTrab, os relacionamentos parcelamentos, ajuste_gilrat e result_calcs usam backref="ideTrab".
         Quase todos os outros relacionamentos no arquivo usam back_populates.
       * Diagnóstico: backref é um atalho que cria a relação de volta automaticamente. Embora funcione, back_populates é
         considerado mais explícito, claro e menos "mágico", sendo a prática recomendada na maioria dos casos. Manter um
         estilo consistente facilita a manutenção.

   3. Relacionamentos com Tabelas de Consulta (Lookup Tables):
       * Onde: InfoDep -> TipoDepen e IdeEmpregador -> Fae.
       * Diagnóstico: Assim como no ponto 1, são relacionamentos unidirecionais. A partir de um InfoDep, você pode
         acessar o TipoDepen, mas a partir de um TipoDepen, você não pode ver todos os InfoDep que o utilizam.
       * Impacto: Para tabelas de consulta, isso é menos crítico, mas completar o relacionamento bidirecional torna o
         seu "mapa de objetos" (ORM) mais completo e poderoso.

  Conclusão do Diagnóstico

  Sim, nem todas as tabelas estão relacionadas corretamente. O problema mais significativo é a falta de relacionamentos
  de volta (bidirecionais) de IdeEmpregador, IdeProc e IdeEvento para a classe EvtContProc.

  Corrigir esses pontos, tornando os relacionamentos bidirecionais e padronizando o uso de back_populates, tornará seus
  modelos mais robustos, previsíveis e fáceis de manter.	
#### Data: 18 de Dezembro de 2025

#### Resumo Geral:
Padronização e correção de relacionamentos SQLAlchemy no `python-backend/models.py` para garantir bidirecionalidade e uso consistente de `back_populates`, melhorando a robustez do ORM.

#### Alterações Detalhadas:

1.  **Relacionamentos Bidirecionais para `EvtContProc`:**
    *   Estabelecidos relacionamentos bidirecionais entre `EvtContProc` e `IdeEmpregador`, `IdeProc`, e `IdeEvento` através da adição de `back_populates` em ambas as direções.
2.  **Padronização de `back_populates` em `IdeTrab`:**
    *   Os relacionamentos `parcelamentos`, `ajuste_gilrat`, e `result_calcs` na classe `IdeTrab` foram alterados de `backref` para `back_populates`.
    *   Os modelos `parcelamento`, `AjusteGilrat`, e `ResultCalc` foram atualizados com a definição correspondente de `relationship` usando `back_populates="ideTrab"`.
3.  **Relacionamentos Bidirecionais para Tabelas de Consulta:**
    *   Estabelecidos relacionamentos bidirecionais entre `InfoDep` e `TipoDepen`, e entre `IdeEmpregador` e `Fae` através da adição de `back_populates` nos respectivos modelos.

#### Impacto:
Estas alterações corrigem inconsistências apontadas no diagnóstico de relacionamentos das tabelas, tornando os modelos mais robustos, previsíveis e fáceis de manter, e evitando potenciais problemas de persistência e carregamento de dados.

#### Data: 18 de Dezembro de 2025

#### Resumo Geral:
Correção no cálculo de parcelamentos para garantir que a soma das parcelas corresponda exatamente ao valor total, eliminando discrepâncias de arredondamento.

#### Alterações Detalhadas:

1.  **Ajuste de Arredondamento no Cálculo de Parcelas (`python-backend/calculation_logic.py`):**
    *   **Problema:** A divisão do valor total pelo número de parcelas, seguida de arredondamento para cada parcela individualmente, estava causando pequenas discrepâncias (e.g., 0.01 ou 0.02 centavos) na soma final.
    *   **Solução:**
        *   Para os tipos de parcelamento `judicial` e `cpc916`, a lógica foi alterada para que a última parcela absorva qualquer diferença de arredondamento.
        *   O cálculo agora soma as parcelas arredondadas (exceto a última) e subtrai esse valor do total original arredondado para determinar o valor exato da última parcela.
    *   **Impacto:** A soma de todas as parcelas agora corresponde precisamente ao valor total do débito, garantindo a exatidão financeira dos parcelamentos gerados.

#### Data: 22 de Dezembro de 2025

#### Resumo Geral:
Implementação de múltiplas melhorias de UX, persistência de dados de parcelamento, sistema de auditoria aprimorado, exportação de PDF e formatação automática de campos.

#### Alterações Detalhadas:

1.  **Persistência Completa de Opções de Parcelamento:**
    *   **Backend (`python-backend/models.py`):**
        *   Adicionados 4 novos campos à tabela `ide_trabs`: `has_installment` (BOOLEAN), `installment_type` (TEXT), `num_installments` (INTEGER), `manual_entry_mode` (TEXT).
        *   Script de migração `add_parcelamento_fields.py` criado para atualizar o banco de dados existente.
    *   **Backend (`python-backend/schemas.py`):**
        *   Atualizados schemas `IdeTrabCreate` e `IdeTrab` com os novos campos opcionais.
    *   **Frontend (`frontend/src/MainForm.js`):**
        *   Implementada lógica de salvamento e carregamento dos estados de parcelamento e lançamento manual.
        *   Adicionada propriedade `disabled={!isEditing}` aos checkboxes e radios de parcelamento/lançamento manual para desabilitação em modo consulta.
        *   Corrigida conversão de `num_installments` para `parseInt()` ou `null` para evitar erros de validação.

2.  **Sistema de Auditoria Aprimorado:**
    *   **Backend (`python-backend/main.py`):**
        *   Implementado rastreamento detalhado de mudanças em `calculoTributos` (BC CP Mensal, INSS, BC CP 13º, INSS 13º).
        *   Adicionado registro de inclusões/exclusões de períodos com detalhes: "Período 01/2025 adicionado com BC Mensal: 1500.00".
        *   Implementado rastreamento de mudanças em dependentes e deduções com CPF e nome.
        *   Melhoradas descrições de ações no log de auditoria para maior clareza.

3.  **Formatação Automática de Campos:**
    *   **Frontend (`frontend/src/MainForm.js`):**
        *   Implementada formatação em tempo real durante digitação para:
            *   **Valores monetários:** R$ 1.234,56 (formato brasileiro)
            *   **CPF:** 123.456.789-01
            *   **CNPJ:** 12.345.678/0001-90
            *   **Datas:** DD/MM/AAAA
            *   **Períodos:** MM/AAAA
            *   **GILRAT:** Decimais com vírgula (ex: 3,5)
        *   Melhorada lógica de `handleInputChange` para preservar valores limpos no estado enquanto exibe formatação visual.

4.  **Exportação de PDF de Logs de Auditoria:**
    *   **Frontend (`frontend/src/components/AuditLogs.js`):**
        *   Adicionada funcionalidade de exportação seletiva de logs para PDF usando `jspdf` e `jspdf-autotable`.
        *   Implementados checkboxes individuais e botão "Selecionar Todos".
        *   Configurada coluna de descrição com quebra automática de linha (`overflow: 'linebreak'`) para evitar cortes.
        *   PDF inclui cabeçalho com título, data/hora de geração e tabela formatada com logs selecionados.

5.  **Foco Automático ao Trocar de Aba:**
    *   **Frontend (`frontend/src/MainForm.js`):**
        *   Implementado `useEffect` que monitora mudanças em `activeTab`.
        *   Ao trocar de aba, o sistema:
            *   Rola a página para o topo suavemente.
            *   Foca automaticamente no primeiro campo visível da aba (incluindo checkboxes e radios).
            *   Filtra apenas campos visíveis (não colapsados) usando `getBoundingClientRect()`.

6.  **Correção de Visualização de Parcelamento CPC 916:**
    *   **Backend (`python-backend/calculation_logic.py`):**
        *   Adicionados logs de debug para rastrear criação de parcelas CPC 916.
        *   Confirmada geração correta de 7 parcelas: 1 entrada (30%, parcela 0) + 6 prestações (70% dividido, parcelas 1-6).
        *   Log adicional mostra total de parcelas criadas por período.

#### Problemas Resolvidos:

*   **Parcelamento não persistia:** Campos de parcelamento agora salvos e carregados corretamente do banco de dados.
*   **Campos não desabilitados em consulta:** Implementada desabilitação correta baseada em `isEditing`.
*   **Erro de validação `num_installments`:** Corrigida conversão de string vazia para `null`.
*   **Importação incorreta jspdf:** Corrigida sintaxe de import para `{ jsPDF }` e `autoTable`.
*   **autoTable não é função:** Alterado de `doc.autoTable()` para `autoTable(doc, ...)`.
*   **Visualização CPC 916:** Problema de exibição resolvido - todas as 7 parcelas são criadas e exibidas corretamente.
*   **Foco em campo incorreto:** Implementado filtro de visibilidade para focar no primeiro campo realmente visível da aba.

#### Impacto:
Estas melhorias proporcionam uma experiência de usuário significativamente aprimorada com formatação automática, rastreamento detalhado de alterações, exportação profissional de relatórios e navegação mais intuitiva entre abas.
