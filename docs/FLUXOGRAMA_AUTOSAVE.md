# 📊 Fluxograma: Auto-Save e Carregamento de Drafts

## 🔄 Fluxo Completo

```
┌─────────────────────────────────────────────────────────────────┐
│                    USUÁRIO ABRE FORMULÁRIO S-2500                │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
                    ┌────────────────┐
                    │  MainForm.js   │
                    │  carregado     │
                    └────────┬───────┘
                             │
                ┌────────────┴────────────┐
                │                         │
                ▼                         ▼
      ┌──────────────────┐      ┌──────────────────┐
      │  useAutoSave()   │      │ useDraftSearch() │
      │  iniciado        │      │  pronto          │
      └────────┬─────────┘      └──────────────────┘
               │
               │ (Timer 30s)
               ▼
┌──────────────────────────────────────────────────────────────────┐
│                        AUTO-SAVE LOOP                             │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────────────────────────────┐                         │
│  │ A cada 30 segundos:                 │                         │
│  ├─────────────────────────────────────┤                         │
│  │ 1. Verifica se há mudanças          │                         │
│  │ 2. Verifica dados mínimos           │                         │
│  │ 3. POST /api/s2500/draft            │                         │
│  │ 4. Atualiza badge "Salvo há Xs"     │                         │
│  └─────────────────────────────────────┘                         │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
```

---

## 🔍 Fluxo de Detecção de Draft por CPF

```
┌─────────────────────────────────────────────────────────────────┐
│                   USUÁRIO DIGITA CPF                             │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │  handleCPFChange │
                    │  triggered       │
                    └────────┬─────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │  CPF tem 11      │
                    │  dígitos?        │
                    └────┬─────────┬───┘
                         │ NÃO     │ SIM
                         ▼         ▼
                     ┌─────┐   ┌──────────────────────┐
                     │ FIM │   │ Já buscou este CPF?  │
                     └─────┘   └────┬─────────────┬───┘
                                    │ SIM         │ NÃO
                                    ▼             ▼
                                ┌─────┐   ┌──────────────────┐
                                │ FIM │   │ searchDraftByCPF │
                                └─────┘   │ (API call)       │
                                          └────────┬─────────┘
                                                   │
                                ┌──────────────────┴──────────────────┐
                                │                                     │
                                ▼                                     ▼
                     ┌───────────────────┐              ┌──────────────────┐
                     │ Draft encontrado? │              │ Nenhum draft     │
                     │       SIM         │              │       FIM        │
                     └─────────┬─────────┘              └──────────────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Abrir LoadDraftModal│
                    └─────────┬───────────┘
                              │
              ┌───────────────┴───────────────┐
              │                               │
              ▼                               ▼
   ┌──────────────────┐          ┌──────────────────┐
   │ Usuário clica    │          │ Usuário clica    │
   │ "Carregar"       │          │ "Cancelar"       │
   └────────┬─────────┘          └────────┬─────────┘
            │                              │
            ▼                              ▼
   ┌──────────────────┐          ┌──────────────────┐
   │ setFormData()    │          │ Fechar modal     │
   │ com draft.data   │          │ Continuar normal │
   └────────┬─────────┘          └──────────────────┘
            │
            ▼
   ┌──────────────────┐
   │ Formulário       │
   │ preenchido!      │
   └──────────────────┘
```

---

## 💾 Fluxo de Salvamento (Backend)

```
┌─────────────────────────────────────────────────────────────────┐
│              POST /api/s2500/draft                               │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
                ┌──────────────────────────┐
                │ Recebe payload:          │
                │ - company_id             │
                │ - employee_id            │
                │ - formData               │
                └────────────┬─────────────┘
                             │
                             ▼
                ┌──────────────────────────┐
                │ Extrair CPF e processo   │
                │ do formData              │
                └────────────┬─────────────┘
                             │
                             ▼
           ┌─────────────────────────────────────┐
           │ Buscar draft existente:              │
           │ - company_id = X                     │
           │ - employee_id = Y                    │
           │ - nrProcTrab = Z (se houver)         │
           └────────────┬────────────────────┬────┘
                        │ EXISTE             │ NÃO EXISTE
                        ▼                    ▼
         ┌──────────────────────┐   ┌──────────────────┐
         │ UPDATE existente     │   │ INSERT novo      │
         │ - Manter createdAt   │   │ - Novo _id       │
         │ - Atualizar updatedAt│   │ - createdAt now  │
         └────────────┬─────────┘   └────────┬─────────┘
                      │                      │
                      ▼                      ▼
         ┌────────────────────────────────────────────┐
         │ Atualizar cache S2500→S2501                │
         │ (compartilhar codCateg, etc.)              │
         └────────────┬───────────────────────────────┘
                      │
                      ▼
         ┌────────────────────────────────────────────┐
         │ Retornar:                                  │
         │ { "success": true, "draft_id": "..." }     │
         └────────────────────────────────────────────┘
```

---

## 🔍 Fluxo de Busca por CPF (Backend)

```
┌─────────────────────────────────────────────────────────────────┐
│       GET /api/s2500/draft/by-cpf/{cpf}?company_id=1             │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
                ┌──────────────────────────┐
                │ Validar CPF:             │
                │ - Remover formatação     │
                │ - Verificar 11 dígitos   │
                └────────┬─────────────┬───┘
                         │ VÁLIDO      │ INVÁLIDO
                         ▼             ▼
          ┌──────────────────┐   ┌──────────────┐
          │ Buscar no        │   │ HTTP 400     │
          │ MongoDB:         │   │ "CPF inv"    │
          │ - cpfTrab = X    │   └──────────────┘
          │ - company_id = Y │
          │ ORDER BY -date   │
          │ LIMIT 1          │
          └────────┬─────────┘
                   │
    ┌──────────────┴──────────────┐
    │ ENCONTROU                   │ NÃO ENCONTROU
    ▼                             ▼
┌────────────────────┐   ┌────────────────────┐
│ Retornar:          │   │ Retornar:          │
│ {                  │   │ {                  │
│   "found": true,   │   │   "found": false,  │
│   "draft": {...}   │   │   "draft": null    │
│ }                  │   │ }                  │
└────────────────────┘   └────────────────────┘
```

---

## 🎨 Estados do Indicador Visual

```
┌───────────────────────────────────────────────────────────┐
│                 AUTOSAVE INDICATOR                         │
├───────────────────────────────────────────────────────────┤
│                                                            │
│  isSaving = true                                           │
│  ┌──────────────────────────────┐                         │
│  │ 🟡 Salvando...               │  ← Badge amarelo        │
│  └──────────────────────────────┘                         │
│                                                            │
│  isSaving = false, lastSaved recente, !hasUnsavedChanges   │
│  ┌──────────────────────────────┐                         │
│  │ 🟢 Salvo há 30s              │  ← Badge verde          │
│  └──────────────────────────────┘                         │
│                                                            │
│  isSaving = false, lastSaved antigo, hasUnsavedChanges     │
│  ┌──────────────────────────────┐                         │
│  │ 🟠 Mudanças não salvas       │  ← Badge laranja        │
│  └──────────────────────────────┘                         │
│                                                            │
│  saveError != null                                         │
│  ┌──────────────────────────────┐                         │
│  │ 🔴 Erro ao salvar            │  ← Badge vermelho       │
│  └──────────────────────────────┘                         │
│                                                            │
│  lastSaved = null                                          │
│  ┌──────────────────────────────┐                         │
│  │ 🔵 Não salvo                 │  ← Badge azul           │
│  └──────────────────────────────┘                         │
│                                                            │
└───────────────────────────────────────────────────────────┘
```

---

## 📱 Diagrama de Componentes

```
┌─────────────────────────────────────────────────────────────┐
│                      MainForm.js                             │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ ESTADOS                                                 │ │
│  │ - formData                                              │ │
│  │ - showLoadDraftModal                                    │ │
│  │ - foundDraft                                            │ │
│  │ - lastSearchedCPF                                       │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ HOOKS                                                   │ │
│  │ ┌──────────────────────┐  ┌──────────────────────┐    │ │
│  │ │  useAutoSave()       │  │  useDraftSearch()    │    │ │
│  │ │  - isSaving          │  │  - searchDraftByCPF  │    │ │
│  │ │  - lastSaved         │  │  - foundDrafts       │    │ │
│  │ │  - saveDraft()       │  │  - isSearching       │    │ │
│  │ └──────────────────────┘  └──────────────────────┘    │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ COMPONENTES VISUAIS                                     │ │
│  │ ┌─────────────────────┐   ┌─────────────────────────┐ │ │
│  │ │ AutoSaveIndicator   │   │  LoadDraftModal         │ │ │
│  │ │ (canto sup. dir.)   │   │  (centro da tela)       │ │ │
│  │ └─────────────────────┘   └─────────────────────────┘ │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ FORMULÁRIO                                              │ │
│  │ ┌─────────┐  ┌─────────┐  ┌─────────┐                 │ │
│  │ │ Step 1  │  │ Step 2  │  │ Step 3  │  ... Step 8     │ │
│  │ └─────────┘  └─────────┘  └─────────┘                 │ │
│  │      ▲                                                  │ │
│  │      │ handleCPFChange()                               │ │
│  │      │ (detecta draft)                                 │ │
│  └──────┴─────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔄 Ciclo de Vida

```
MONTAGEM DO COMPONENTE
    │
    ├─> useAutoSave inicializa
    │   └─> setInterval(30000ms)
    │
    ├─> useDraftSearch pronto
    │
    └─> Se draftId na URL
        └─> loadDraftById()

USUÁRIO PREENCHE DADOS
    │
    ├─> onChange → setFormData
    │
    └─> hasUnsavedChanges = true

TIMER DE 30 SEGUNDOS
    │
    ├─> Verificar mudanças?
    │   ├─> SIM: POST /api/s2500/draft
    │   └─> NÃO: aguardar próximo timer
    │
    └─> Atualizar badge

USUÁRIO DIGITA CPF (11 dígitos)
    │
    ├─> GET /api/s2500/draft/by-cpf/{cpf}
    │
    ├─> Draft encontrado?
    │   ├─> SIM: Abrir modal
    │   └─> NÃO: continuar normal
    │
    └─> Usuário escolhe carregar ou não

DESMONTAGEM DO COMPONENTE (saída da página)
    │
    ├─> clearInterval(timer)
    │
    └─> saveDraft() final (se houver mudanças)
```

---

## 📊 Dados Persistidos

```
┌──────────────────────────────────────────────────────────┐
│                   MongoDB: s2500_drafts                   │
├──────────────────────────────────────────────────────────┤
│                                                           │
│  ÍNDICES:                                                 │
│  - { company_id: 1, cpfTrab: 1 }       (busca rápida)   │
│  - { updatedAt: -1 }                   (ordenação)       │
│  - { _id: 1 }                          (padrão)          │
│                                                           │
│  DOCUMENTOS:                                              │
│  ┌────────────────────────────────────────────────────┐  │
│  │ Draft 1: CPF 111.111.111-11 | Empresa A           │  │
│  │ Draft 2: CPF 222.222.222-22 | Empresa A           │  │
│  │ Draft 3: CPF 111.111.111-11 | Empresa B ← isolado │  │
│  └────────────────────────────────────────────────────┘  │
│                                                           │
└──────────────────────────────────────────────────────────┘
```

---

## 🚀 Performance

```
OPERAÇÃO                    TEMPO ESPERADO
────────────────────────────────────────────
Auto-save (MongoDB)         ~50-200ms
Busca por CPF               ~10-50ms
Renderizar modal            ~5-10ms
Carregar draft no form      ~1-5ms
────────────────────────────────────────────
Total (melhor caso)         ~66ms  ✅
Total (pior caso)           ~265ms ✅
```

---

**Legenda:**
- `┌─┐` Box/Container
- `▼` Fluxo descendente
- `├─┐` Bifurcação
- `→` Direção
- `🟢🟡🔴` Status coloridos
