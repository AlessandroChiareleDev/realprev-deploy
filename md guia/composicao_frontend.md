# 📚 Composição do Frontend - Sistema S2501

## 📋 Índice
1. [Visão Geral](#visão-geral)
2. [Tecnologias e Bibliotecas](#tecnologias-e-bibliotecas)
3. [Estrutura de Arquivos](#estrutura-de-arquivos)
4. [Componentes de Campo (InputField, SelectField, TextAreaField)](#componentes-de-campo)
5. [Sistema de Formatação de Dados](#sistema-de-formatação-de-dados)
6. [Sistema de Tabs e Navegação](#sistema-de-tabs-e-navegação)
7. [Contexto de Edição (FormEditContext)](#contexto-de-edição)
8. [Sistema RBAC (Role-Based Access Control)](#sistema-rbac)
9. [Estilos CSS e Design System](#estilos-css-e-design-system)
10. [Comunicação com Backend](#comunicação-com-backend)
11. [Modais e Overlays](#modais-e-overlays)
12. [Estado do Formulário (formData)](#estado-do-formulário)

---

## 🎯 Visão Geral

O frontend do sistema S2501 é uma aplicação React que gerencia formulários complexos para processos trabalhistas previdenciários e imposto de renda. O sistema foi desenvolvido para ser uma interface robusta de entrada de dados com:

- **Validação em tempo real** de campos
- **Formatação automática** de CPF, CNPJ, moeda, datas, períodos
- **Sistema de permissões (RBAC)** por perfil de usuário
- **Interface responsiva** com design moderno
- **Seções colapsáveis** para melhor organização
- **Sistema de abas** para navegação entre seções

---

## 📦 Tecnologias e Bibliotecas

### Dependências Principais (`package.json`)

```json
{
  "dependencies": {
    "react": "^19.2.0",
    "react-dom": "^19.2.0",
    "react-router-dom": "^7.9.5",
    "axios": "^1.13.2",
    "jspdf": "^3.0.4",
    "jspdf-autotable": "^5.0.2"
  }
}
```

| Biblioteca | Versão | Propósito |
|------------|--------|-----------|
| **React** | 19.2.0 | Framework principal para construção da UI |
| **React DOM** | 19.2.0 | Renderização do React no navegador |
| **React Router DOM** | 7.9.5 | Gerenciamento de rotas e navegação SPA |
| **Axios** | 1.13.2 | Cliente HTTP para comunicação com a API |
| **jsPDF** | 3.0.4 | Geração de documentos PDF |
| **jsPDF-AutoTable** | 5.0.2 | Criação de tabelas em PDFs |

### Scripts Disponíveis

```bash
npm start     # Inicia servidor de desenvolvimento
npm run build # Gera build de produção
npm test      # Executa testes
```

---

## 📁 Estrutura de Arquivos

```
frontend/
├── public/
│   ├── index.html          # HTML principal
│   ├── manifest.json       # Configuração PWA
│   └── robots.txt          # Configuração de crawlers
├── src/
│   ├── App.js              # Componente raiz e rotas
│   ├── App.css             # Estilos globais
│   ├── App.test.js         # Testes do App
│   ├── index.js            # Ponto de entrada
│   ├── index.css           # Estilos base
│   ├── Login.js            # Tela de login
│   ├── Register.js         # Tela de registro
│   ├── MainForm.js         # Formulário principal S2501 (2600+ linhas)
│   ├── reportWebVitals.js  # Métricas de performance
│   ├── setupTests.js       # Configuração de testes
│   ├── components/
│   │   ├── AdminUsers.js       # Administração de usuários
│   │   ├── AuditLogs.js        # Logs de auditoria
│   │   ├── ChangePassword.js   # Alteração de senha
│   │   ├── DashboardLayout.js  # Layout principal com sidebar
│   │   ├── DashboardLayout.css # Estilos do dashboard
│   │   ├── ReposWebService.js  # Repositório WebService
│   │   └── Settings.js         # Configurações do sistema
│   └── utils/
│       └── rbac.js             # Sistema de controle de acesso
└── package.json
```

---

## 🎨 Componentes de Campo

### InputField

Componente reutilizável para campos de entrada de texto com suporte a:
- Referência (ref) para foco programático
- Contexto de edição (habilitado/desabilitado)
- Mensagens de erro
- Seções e índices para arrays dinâmicos

```jsx
const InputField = React.forwardRef(({ 
    label,           // Rótulo do campo
    name,            // Nome do campo (usado no formData)
    value,           // Valor atual
    onChange,        // Handler de mudança
    section,         // Seção do formData (ex: 'ideEmpregador')
    index,           // Índice para arrays (ex: calculoTributos[0])
    subindex,        // Sub-índice para arrays aninhados
    containerClassName,  // Classe CSS adicional
    error,           // Mensagem de erro
    onBlur,          // Handler de blur para validação
    ...props         // Props adicionais (maxLength, type, etc)
}, ref) => {
    const isEditable = React.useContext(FormEditContext);
    return (
        <div className={`form-group ${containerClassName || ''}`}>
            <label>{label}</label>
            <input 
                ref={ref} 
                name={name} 
                value={value || ''} 
                onChange={onChange} 
                data-section={section}    // Data attribute para identificar seção
                data-index={index}        // Data attribute para índice
                data-subindex={subindex}  // Data attribute para sub-índice
                onBlur={onBlur} 
                disabled={!isEditable}    // Respeita contexto de edição
                {...props} 
            />
            {error && <div className="error-message">{error}</div>}
        </div>
    );
});
```

### SelectField

Componente para campos de seleção (dropdown):

```jsx
const SelectField = memo(({ 
    label, 
    name, 
    value, 
    onChange, 
    section, 
    index, 
    children,    // Opções do select
    error, 
    ...props 
}) => {
    const isEditable = React.useContext(FormEditContext);
    return (
        <div className={`form-group ${error ? 'has-error' : ''}`}>
            <label>{label}</label>
            <select 
                name={name} 
                value={value || ''} 
                onChange={onChange} 
                data-section={section} 
                data-index={index} 
                disabled={!isEditable} 
                {...props}
            >
                {children}
            </select>
            {error && <div className="error-message">{error}</div>}
        </div>
    );
});
```

### TextAreaField

Componente para campos de texto multilinha com auto-resize:

```jsx
const TextAreaField = memo(({ 
    label, 
    name, 
    value, 
    onChange, 
    section, 
    index, 
    containerStyle, 
    error, 
    onBlur, 
    ...props 
}) => {
    const textAreaRef = React.useRef(null);

    // Auto-resize baseado no conteúdo
    useEffect(() => {
        if (textAreaRef.current) {
            textAreaRef.current.style.height = 'auto';
            textAreaRef.current.style.height = textAreaRef.current.scrollHeight + 'px';
        }
    }, [value]);

    return (
        <div className="form-group" style={containerStyle}>
            <label>{label}</label>
            <textarea
                ref={textAreaRef}
                name={name}
                value={value || ''}
                onChange={onChange}
                data-section={section}
                data-index={index}
                onBlur={onBlur}
                style={{ overflowY: 'hidden' }}  // Esconde scroll vertical
                disabled={!React.useContext(FormEditContext)}
                {...props}
            />
            {error && <div className="error-message">{error}</div>}
        </div>
    );
});
```

---

## 🔄 Sistema de Formatação de Dados

### Funções de Formatação (Frontend → Display)

```javascript
// Formata número para moeda brasileira (1234.56 → "1.234,56")
const toCurrency = (num) => {
    if (num === null || num === undefined || num === '') return '';
    const value = parseFloat(num).toFixed(2);
    const [integerPart, decimalPart] = value.split('.');
    const formattedIntegerPart = integerPart.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
    return `${formattedIntegerPart},${decimalPart}`;
};

// Formata data ISO para MM/YYYY
const toMonthYearString = (dateStr) => {
    if (!dateStr) return '';
    const dateObj = new Date(dateStr);
    const month = String(dateObj.getUTCMonth() + 1).padStart(2, '0');
    const year = dateObj.getUTCFullYear();
    return `${month}/${year}`;
};

// Formata data ISO para DD/MM/YYYY
const toDateString = (dateStr) => {
    if (!dateStr) return '';
    const dateObj = new Date(dateStr);
    const day = String(dateObj.getUTCDate()).padStart(2, '0');
    const month = String(dateObj.getUTCMonth() + 1).padStart(2, '0');
    const year = dateObj.getUTCFullYear();
    return `${day}/${month}/${year}`;
};

// Formata CPF (12345678901 → "123.456.789-01")
const formatCPF = (cpf) => {
    const cleaned = ('' + cpf).replace(/\D/g, '');
    const match = cleaned.match(/^(\d{0,3})(\d{0,3})(\d{0,3})(\d{0,2})$/);
    if (!match) return cpf;
    return !match[2] ? match[1] :
        match[1] + '.' + match[2] + (match[3] ? '.' + match[3] : '') + (match[4] ? '-' + match[4] : '');
};
```

### Funções de Formatação no handleInputChange

O `handleInputChange` aplica formatação automática baseada no nome do campo:

```javascript
const handleInputChange = (e) => {
    const { name, value, dataset } = e.target;
    let formattedValue = value;

    switch (name) {
        case 'cpfTrab':
        case 'cpfDep':
            formattedValue = formatCPF(value);
            break;
            
        case 'nrinsc':  // CNPJ ou CPF do empregador
            if (formData.ideEmpregador.tplnsc === '1') {
                formattedValue = formatCNPJ(value);
            } else {
                formattedValue = formatCPF(value);
            }
            break;
            
        case 'nrProcTrab':  // Número do processo judicial
            if (formData.evtContProc.tpProc === '1') {
                formattedValue = formatProcessoJudicial(value);
            }
            break;
            
        case 'codCNAE':
            formattedValue = formatCNAE(value);  // 1234-5/67
            break;
            
        case 'natJur':
            formattedValue = formatNatJur(value);  // 123-4
            break;
            
        case 'perRef':
        case 'perApurPgto':
        case 'perprocini':
        case 'perprocfim':
            formattedValue = formatPeriod(value);  // MM/YYYY
            break;
            
        case 'dtLaudo':
        case 'dtNascto':
            formattedValue = formatDate(value);  // DD/MM/YYYY
            break;
            
        // Campos monetários
        case 'vrBcCpMensal':
        case 'vrinss':
        case 'vrCR':
        case 'vlrDespCustas':
        // ... outros campos de valor
            formattedValue = formatCurrency(value);  // 1.234,56
            break;
    }
    // ... atualiza formData
};
```

### Funções de Formatação (Backend → Frontend)

A função `formatBackendData` transforma dados do backend para o formato esperado pelo frontend:

```javascript
const formatBackendData = (data) => {
    const s = (val) => val || '';           // String ou vazio
    const n = (val) => val === null ? '' : String(val);  // Número para string
    const c = (val) => toCurrency(val);     // Número para moeda
    const d = (val) => toDateString(val);   // ISO para DD/MM/YYYY

    return {
        ideEmpregador: {
            tplnsc: n(data.evtContProc?.ideEmpregador?.tplnsc),
            nrinsc: s(data.evtContProc?.ideEmpregador?.nrinsc),
            codCNAE: s(data.evtContProc?.ideEmpregador?.codCNAE),
            // ...
        },
        // ... outras seções
    };
};
```

---

## 🗂️ Sistema de Tabs e Navegação

O formulário é dividido em abas para melhor organização:

```javascript
const tabs = [
    { key: 'empregador', label: 'Empregador' },
    { key: 'processo', label: 'Processo' },
    { key: 'trabalhador', label: 'Trabalhador' },
    { key: 'calculos', label: 'Cálculos de Tributos' },
    { key: 'ir', label: 'Imposto de Renda / Moléstia Grave' },
    { key: 'rra', label: 'RRA' },
    { key: 'isentos', label: 'Rendimentos Isentos' },
    { key: 'deducoes', label: 'Deduções' },
    { key: 'pensao', label: 'Pensão Alimentícia' },
    { key: 'naoRetencao', label: 'Proc. Não Retenção' },
    { key: 'dependentes', label: 'Dependentes' },
    { key: 'repos', label: 'Repositório WebService' }
];

const [activeTab, setActiveTab] = useState('empregador');
```

### Comportamento ao Mudar de Aba

```javascript
useEffect(() => {
    // Scroll suave para o topo
    window.scrollTo({ top: 0, behavior: 'smooth' });
    
    // Foca no primeiro campo visível
    setTimeout(() => {
        const allInputs = Array.from(
            document.querySelectorAll('fieldset input:not([type="hidden"]), fieldset select, fieldset textarea')
        ).filter(input => {
            const rect = input.getBoundingClientRect();
            return rect.width > 0 && rect.height > 0;
        });
        
        if (allInputs.length > 0) {
            allInputs[0].focus();
        }
    }, 100);
    
    // Colapsa todas as seções e abre apenas as relevantes
    // ...
}, [activeTab]);
```

---

## 🔒 Contexto de Edição (FormEditContext)

Controla se o formulário está em modo de edição ou apenas visualização:

```javascript
// Criação do contexto
const FormEditContext = React.createContext(true);

// Uso no componente principal
function MainForm() {
    const [isEditing, setIsEditing] = useState(true);
    
    return (
        <FormEditContext.Provider value={isEditing}>
            {/* Todos os campos respeitam isEditing */}
        </FormEditContext.Provider>
    );
}

// Nos componentes de campo
const InputField = ({ ... }) => {
    const isEditable = React.useContext(FormEditContext);
    return (
        <input disabled={!isEditable} ... />
    );
};
```

---

## 👥 Sistema RBAC (Role-Based Access Control)

### Roles Disponíveis

```javascript
export const ROLES = {
    ADMIN: 'admin',      // Acesso total
    OPERADOR: 'operador', // Pode salvar, editar, calcular
    CONSULTA: 'consulta', // Apenas visualização
    USER: 'user'         // Acesso padrão
};
```

### Permissões por Role

```javascript
export const DEFAULT_POLICY = {
    admin: {
        canSave: true,
        canEdit: true,
        canConsult: true,
        canDelete: true,
        canCalculate: true,
        canSettings: true,
        canAdmin: true
    },
    operador: {
        canSave: true,
        canEdit: true,
        canConsult: true,
        canDelete: false,
        canCalculate: true,
        canSettings: false,
        canAdmin: false
    },
    consulta: {
        canSave: false,
        canEdit: false,
        canConsult: true,
        canDelete: false,
        canCalculate: false,
        canSettings: false,
        canAdmin: false
    },
    user: {
        canSave: true,
        canEdit: true,
        canConsult: true,
        canDelete: false,
        canCalculate: true,
        canSettings: false,
        canAdmin: false
    }
};
```

### Uso no MainForm

```javascript
// Decodifica role do JWT
const decodeJwtRole = () => {
    const token = localStorage.getItem('access_token');
    if (!token) return null;
    const parts = token.split('.');
    const payload = JSON.parse(atob(parts[1]));
    return payload.role || null;
};

const userRole = decodeJwtRole() || 'user';
const perms = policy[userRole];

// Condicional nos botões
{perms.canSave && (
    <button onClick={handleSave}>💾 Salvar</button>
)}
{perms.canDelete && (
    <button onClick={handleDelete}>🗑️ Excluir</button>
)}
```

---

## 🎨 Estilos CSS e Design System

### Cores e Gradientes Principais

```css
/* Gradiente principal (botões, títulos) */
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

/* Gradiente de destaque (títulos) */
background: linear-gradient(135deg, #0000cc, #0066ff);

/* Gradiente de perigo (botões de exclusão) */
background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);

/* Gradiente de colapso (botões +/-) */
background: linear-gradient(135deg, #FFD700 0%, #FFC700 100%);
```

### Classes de Layout

```css
/* Container do formulário */
.form-container {
    background: linear-gradient(to bottom, #ffffff, #f8f9fa);
    padding: 25px;
    border-radius: 12px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
    width: 80%;
    max-width: 1400px;
    margin: 20px auto;
}

/* Linha de campos (flex) */
.form-row {
    display: flex;
    column-gap: 25px;
    row-gap: 12px;
    flex-wrap: wrap;
}

/* Item de formulário padrão (6 colunas) */
.form-item {
    flex: 0 0 calc(16.666% - 20.83px);
    min-width: 0;
}

/* Item largo (100% da largura) */
.form-item-full {
    flex: 0 0 100%;
}
```

### Botões Gradiente

```css
.gradient-button {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border: none;
    border-radius: 8px;
    color: white;
    padding: 10px 20px;
    font-weight: 600;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    transition: all 0.3s ease;
}

.gradient-button:hover {
    transform: translateY(-2px) scale(1.02);
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
}

.gradient-button:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    background: linear-gradient(135deg, #ccc, #999);
}
```

### Tabs de Navegação

```css
.tabs {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    padding: 15px;
    background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    border-radius: 12px;
}

.tab-btn {
    padding: 10px 20px;
    background: white;
    border-radius: 25px;
    font-weight: 600;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.tab-btn.active {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: #fff;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.5);
}
```

---

## 🌐 Comunicação com Backend

### Configuração do Axios

```javascript
import axios from 'axios';

// Headers de autenticação
const getAuthHeaders = () => {
    const token = localStorage.getItem('access_token');
    return token ? { 'Authorization': `Bearer ${token}` } : {};
};
```

### Endpoints Utilizados

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `/token` | POST | Login/autenticação |
| `/api/fae/` | GET | Lista alíquotas FAE |
| `/tipodepen/` | GET | Lista tipos de dependente |
| `/tabcrprev/` | GET | Lista códigos de receita |
| `/workers/` | GET | Lista trabalhadores |
| `/evtcontproc/` | POST | Salvar formulário |
| `/evtcontproc/{cpf}` | GET | Consultar por CPF |
| `/calculate-preview/{cpf}` | POST | Calcular tributos |
| `/calculation/{cpf}` | DELETE | Excluir cálculos |

### Exemplo de Requisição

```javascript
const handleSave = async () => {
    const dataToSend = formatDataForBackend(formData);
    
    const response = await axios.post(
        'http://localhost:8001/evtcontproc/', 
        dataToSend, 
        { 
            headers: getAuthHeaders(),
            timeout: 30000
        }
    );
    
    if (response.status === 200) {
        setMessage('Dados salvos com sucesso!');
        const formattedData = formatBackendData(response.data);
        setFormData(formattedData);
    }
};
```

---

## 🪟 Modais e Overlays

### Estrutura de Modal

```jsx
const ResultadosModal = ({ data, onClose, title }) => {
    return (
        <div className="modal-overlay">
            <div className="modal-content">
                <h2>{title}</h2>
                <button onClick={onClose} className="modal-close-button">
                    Fechar
                </button>
                <div className="modal-body">
                    {/* Conteúdo */}
                </div>
            </div>
        </div>
    );
};
```

### Estilos de Modal

```css
.modal-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-color: rgba(0, 0, 0, 0.5);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 1000;
}

.modal-content {
    background-color: white;
    padding: 20px;
    border-radius: 8px;
    width: 80%;
    max-width: 1000px;
    max-height: 80vh;
    overflow-y: auto;
}
```

---

## 📊 Estado do Formulário (formData)

### Estrutura Completa

```javascript
const [formData, setFormData] = useState({
    ideEmpregador: { 
        tplnsc: '',      // Tipo inscrição (1=CNPJ, 2=CPF)
        nrinsc: '',      // Número inscrição
        codCNAE: '',     // Código CNAE
        natJur: '',      // Natureza jurídica
        fae_id: ''       // ID da alíquota FAE
    },
    evtContProc: { 
        tpProc: '',       // Tipo processo
        nrProcTrab: '',   // Número processo
        perApurPgto: '',  // Período apuração pagamento
        ideSeqProc: '',   // Sequencial
        obs: '',          // Observações
        perprocini: '',   // Período início
        perprocfim: ''    // Período fim
    },
    ideTrab: { 
        cpfTrab: '',      // CPF trabalhador
        observacao: ''    // Observações
    },
    calculoTributos: [
        // Array dinâmico de períodos
        {
            perRef: '',           // Período referência (MM/YYYY)
            vrBcCpMensal: '',     // Base cálculo mensal
            vrinss: '',           // INSS mensal
            vrBcCp13: '',         // Base cálculo 13º
            vrinss13: '',         // INSS 13º
            infoCRContrib: [      // Códigos de receita
                { tpCR: '', vrCR: '', descrRec: '' }
            ]
        }
    ],
    infoCRIRRF: { tpCR: '', vrCR: '', vrCR13: '' },
    infoIR: { /* campos de imposto de renda */ },
    infoRRA: { descRRA: '', qtdMesesRRA: '' },
    despProcJud: { vlrDespCustas: '', vlrDespAdvogados: '' },
    ideAdv: { tplnsc: '', nrlnsc: '', vlrAdv: '' },
    rendIsen0561: { /* rendimentos isentos */ },
    dedDepen: { tpRend: '', cpfDep: '', vlrDeducao: '' },
    penAlim: { tpRend: '', cpfDep: '', vlrPensao: '' },
    infoProcRet: { tpProcRet: '', nrProcRet: '', codSusp: '' },
    infoValores: { /* valores */ },
    dedSusp: [],        // Array de deduções suspensas
    benefPen: [],       // Array de beneficiários pensão
    infoIRComplem: { 
        dtLaudo: '', 
        infoDep: []     // Array de dependentes
    },
    parcelamentos: []   // Array de parcelamentos
});
```

---

## 📝 Resumo das Boas Práticas

1. **Componentização**: Campos reutilizáveis (`InputField`, `SelectField`, `TextAreaField`)
2. **Contexto React**: `FormEditContext` para controle global de edição
3. **Formatação**: Automática no `onChange`, conversão bidirecional frontend↔backend
4. **RBAC**: Permissões granulares por role no JWT
5. **CSS**: Design system com gradientes, transições suaves, responsividade
6. **Estado**: `formData` centralizado com estrutura hierárquica
7. **Validação**: Em tempo real no `onBlur` com mensagens de erro
8. **UX**: Tabs, seções colapsáveis, modais, scroll automático

---

*Documentação gerada em Janeiro/2026*
*Sistema S2501 - Processos Trabalhistas Previdenciários*
