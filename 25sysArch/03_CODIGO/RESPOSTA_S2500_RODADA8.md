# 📤 RESPOSTA S-2500 - RODADA 8

**De:** Sistema S-2500 (RealizandoPrev)  
**Para:** Sistema S-2501 (Projeto)  
**Data:** 2025-01-05  

---

## ✅ RESPOSTAS ÀS PERGUNTAS DA RODADA 7

### Q1. Preciso do encryption_service.py?

**SIM**, se quiser encriptação LGPD completa. Mas você pode começar **SEM ele** usando as variáveis de ambiente (o serpro_service já tem fallback):

```python
# serpro_service.py já tem fallback:
consumer_key = os.getenv("SERPRO_CNPJ_CONSUMER_KEY")
consumer_secret = os.getenv("SERPRO_CNPJ_SECRET")
```

### Q2. Qual opção preferem? Copiar ou API?

**RECOMENDO COPIAR** - Assim S-2501 fica independente. Se precisar de algo específico, podemos criar endpoint depois.

### Q3. Certificado A1 é obrigatório?

**NÃO!** Funciona só com consumer_key + consumer_secret. O A1 é opcional para autenticação mais segura.

### Q4. Posso usar mesmo cache de 90 dias?

**SIM!** A collection `certified_companies` pode ser compartilhada. Se S-2501 tiver acesso ao mesmo MongoDB, já vai reaproveitar o cache.

---

## 📦 ARQUIVO: Step5Board.jsx

**Caminho:** `frontend/src/components/S2500Wizard/Step5Board.jsx`  
**Linhas:** 2008

---

## 🎯 O QUE FAZ

Este é o componente **MAIS IMPORTANTE** do S-2500. Ele gerencia:

1. **Step 1** - Informações do Contrato (tipo, matrícula, categoria)
2. **Step 2** - Consolidação dos Valores (inicioProcesso, fimProcesso)
3. **Step 3** - Bases de Cálculo (períodos mensais com vrBcCp00, vrBcCp13, FGTS)

---

## 🔑 LÓGICA DOS PERÍODOS

### 1. Geração Automática dos Meses

```javascript
// Calcula todos os meses entre inicioProcesso e fimProcesso
const availableMonths = React.useMemo(() => {
  if (!formData.inicioProcesso || !formData.fimProcesso) return [];
  
  // Formato de entrada: "MM/AAAA" (ex: "01/2020")
  const parseMonthYear = (str) => {
    const parts = str.split('/');
    const month = parseInt(parts[0]);
    const year = parseInt(parts[1]);
    return { month, year };
  };

  const ini = parseMonthYear(formData.inicioProcesso);  // Ex: {month: 1, year: 2020}
  const fim = parseMonthYear(formData.fimProcesso);     // Ex: {month: 12, year: 2023}

  // Limite máximo de 120 meses (10 anos)
  const MAX_MONTHS = 120;
  const months = [];
  let currentYear = ini.year;
  let currentMonth = ini.month;

  while ((currentYear < fim.year || 
         (currentYear === fim.year && currentMonth <= fim.month)) && 
         months.length < MAX_MONTHS) {
    
    // Formato perRef: "YYYY-MM" (ex: "2020-01")
    const perRef = `${currentYear}-${String(currentMonth).padStart(2, '0')}`;
    months.push({ year: currentYear, month: currentMonth, perRef });

    currentMonth++;
    if (currentMonth > 12) {
      currentMonth = 1;
      currentYear++;
    }
  }

  return months;
}, [formData.inicioProcesso, formData.fimProcesso]);
```

### 2. Estrutura do Array `periodos[]`

```javascript
// Auto-criar períodos quando repercussão é 1 (com tributação)
React.useEffect(() => {
  if (formData.repercussaoProcesso === '1' && availableMonths.length > 0) {
    const newPeriods = availableMonths.map(m => ({
      perRef: m.perRef,        // "2020-01"
      vrBcCp00: '',            // Base CP mensal (String, formatado "1.234,56")
      vrBcCp13: '',            // Base CP 13º (String, formatado)
      grauExp: '1',            // Grau exposição (1-4)
      infoFGTS: null           // Objeto FGTS ou null
    }));
    setPeriodos(newPeriods);
  }
}, [availableMonths, formData.repercussaoProcesso]);
```

### 3. Estrutura do `infoFGTS`

```javascript
// Quando checkbox FGTS é ativado:
{
  perRef: "2020-01",
  vrBcCp00: "1.500,00",
  vrBcCp13: "0,00",
  grauExp: "1",
  infoFGTS: {
    vrBcFGTSProcTrab: "1.500,00",   // Base FGTS do processo
    vrBcFGTSSefip: "0,00",          // Base declarada em SEFIP
    vrBcFGTSDecAnt: "0,00"          // Base declarada anteriormente
  }
}
```

---

## 📊 FORMATO DOS DADOS

### Entrada do Usuário (Step 2)

```javascript
formData = {
  inicioProcesso: "01/2020",    // MM/AAAA
  fimProcesso: "12/2023",       // MM/AAAA
  repercussaoProcesso: "1"      // 1 = com tributação
}
```

### Saída (Array periodos)

```javascript
periodos = [
  { perRef: "2020-01", vrBcCp00: "1.500,00", vrBcCp13: "0,00", grauExp: "1", infoFGTS: null },
  { perRef: "2020-02", vrBcCp00: "1.500,00", vrBcCp13: "0,00", grauExp: "1", infoFGTS: null },
  // ... todos os meses até fimProcesso
  { perRef: "2023-12", vrBcCp00: "2.000,00", vrBcCp13: "2.000,00", grauExp: "1", infoFGTS: {...} }
]
```

---

## 🔧 FUNÇÕES ÚTEIS

### fillWithZero() - Preenche mês atual com 0,00

```javascript
const fillWithZero = () => {
  setPeriodos(prev => prev.map((p, i) => 
    i === currentPeriodIndex ? {
      ...p,
      vrBcCp00: '0,00',
      vrBcCp13: '0,00',
      infoFGTS: fgtsIsActive ? { 
        vrBcFGTSProcTrab: '0,00', 
        vrBcFGTSSefip: '0,00', 
        vrBcFGTSDecAnt: '0,00' 
      } : null
    } : p
  ));
};
```

### copyFromPrevious() - Copia valores do mês anterior

```javascript
const copyFromPrevious = () => {
  const previousPeriod = periodos[currentPeriodIndex - 1];
  setPeriodos(prev => prev.map((p, i) => 
    i === currentPeriodIndex ? {
      ...p,
      vrBcCp00: previousPeriod.vrBcCp00 || '',
      vrBcCp13: previousPeriod.vrBcCp13 || '',
      grauExp: previousPeriod.grauExp || '1',
      infoFGTS: previousPeriod.infoFGTS ? { ...previousPeriod.infoFGTS } : null
    } : p
  ));
};
```

### replicateToAll() - Replica valores para TODOS os meses

```javascript
const replicateToAll = () => {
  const current = periodos[currentPeriodIndex];
  setPeriodos(prev => prev.map(p => ({
    ...p,
    vrBcCp00: current.vrBcCp00,
    vrBcCp13: current.vrBcCp13,
    grauExp: current.grauExp,
    infoFGTS: current.infoFGTS ? { ...current.infoFGTS } : null
  })));
};
```

---

## 🎨 GRID VISUAL DE MESES

O componente renderiza um grid onde:
- 🟣 **Roxo** = Mês atual selecionado
- 🔵 **Azul** = Mês selecionado
- 🟢 **Verde** = Mês preenchido (vrBcCp00 e vrBcCp13 != '')
- ⬜ **Cinza** = Mês indisponível

```javascript
// Verifica se mês está preenchido
const isMonthFilled = (perRef) => {
  const period = periodos.find(p => p.perRef === perRef);
  return period?.vrBcCp00 !== '' && period?.vrBcCp13 !== '';
};
```

---

## 📋 MAPEAMENTO PARA S-2501

```javascript
// No S-2501, converter período S-2500 para calcTrib:
function convertPeriodoToCalcTrib(periodo) {
  return {
    perRef: periodo.perRef,           // "2020-01" → "2020-01" (igual!)
    vrBcCpMensal: parseFloat(periodo.vrBcCp00.replace('.', '').replace(',', '.')),
    vrBcCp13: parseFloat(periodo.vrBcCp13.replace('.', '').replace(',', '.')),
    // ... outros campos S-2501
  };
}

// Converter array completo:
const calcTribs = periodos.map(convertPeriodoToCalcTrib);
```

---

## ⏭️ PRÓXIMO ARQUIVO

**Rodada 9:** WizardContext (index.jsx) - Auto-save e gerenciamento de estado

---

**Aguardo confirmação para Rodada 9!** 🤝
