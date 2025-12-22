# Diretrizes de CSS e Design System

## Botões Padronizados

### Classes Disponíveis

#### 1. `.gradient-button` (Botão Primário)
Botão padrão para ações principais
```css
- Background: linear-gradient(135deg, #667eea 0%, #764ba2 100%)
- Cor do texto: white
- Border-radius: 8px
- Padding: 10px 20px
- Box-shadow com efeito de elevação
- Transições suaves em hover/active
```

**Uso:**
```jsx
<button className="gradient-button">Salvar</button>
```

#### 2. `.gradient-button.delete-button` (Botão de Exclusão)
Para ações destrutivas ou cancelamento
```css
- Background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%)
- Cor do texto: white
- Mesmas propriedades de border, padding e sombra
```

**Uso:**
```jsx
<button className="gradient-button delete-button">Excluir</button>
<button className="gradient-button delete-button">Cancelar</button>
```

#### 3. `.gradient-button.icon-btn` (Botão de Ícone)
Para botões circulares com ícones (navegação, ações rápidas)
```css
- Border-radius: 50%
- Min-width/height: 50px (42px em mobile)
- Font-size: 20px (18px em mobile)
- Display: flex com centralização
```

**Uso:**
```jsx
<button className="gradient-button icon-btn">▶</button>
<button className="gradient-button icon-btn" disabled>◀</button>
```

#### 4. `.gradient-button.collapse-btn` (Botão de Colapso)
Para expandir/colapsar fieldsets
```css
- Background: linear-gradient(135deg, #FFD700 0%, #FFC700 100%)
- Cor do texto: black com text-shadow
- Border-radius: 6px
- Padding reduzido: 6px 14px
```

**Uso:**
```jsx
<button className="gradient-button collapse-btn">▼</button>
```

#### 5. `.modal-close-button` (Botão Fechar Modal)
Para fechar diálogos e modais
```css
- Background: gradiente vermelho (igual delete-button)
- Float: right
- Padding: 8px 16px
```

**Uso:**
```jsx
<button className="modal-close-button" onClick={onClose}>✕ Fechar</button>
```

### Estados dos Botões

#### `:hover`
- Inversão do gradiente
- Elevação aumentada (translateY(-2px))
- Box-shadow mais intenso
- Scale ligeiramente maior (1.02)

#### `:active`
- Retorna à posição original (translateY(0))
- Box-shadow reduzido
- Scale normal (1)

#### `:disabled`
- Opacity: 0.6
- Background: linear-gradient(135deg, #ccc, #999)
- Cursor: not-allowed
- Transform e hover desabilitados

## Responsividade

### Mobile (max-width: 768px)
```css
- Botões com padding reduzido: 8px 16px
- Font-size: 0.9em
- Icon buttons: 42px × 42px
- Botões em colunas empilhadas (flex-direction: column)
- Width: 100% para botões em .top-actions e .bottom-actions
```

### Acessibilidade

#### Contraste Alto (prefers-contrast: high)
```css
- Border: 2px solid #000
- Font-weight: 700 (negrito)
- Delete buttons: border-color #8B0000
```

#### Movimento Reduzido (prefers-reduced-motion: reduce)
```css
- Todas as transitions desabilitadas
- Transform removido em hover
```

## Evitar Estilos Inline

❌ **NÃO FAZER:**
```jsx
<button style={{ padding: '10px', background: '#4CAF50' }}>Salvar</button>
```

✅ **FAZER:**
```jsx
<button className="gradient-button">Salvar</button>
```

### Exceções Permitidas
Somente quando necessário substituir cores específicas:
```jsx
<button 
  className="gradient-button" 
  style={{ background: 'linear-gradient(135deg, #4CAF50 0%, #45a049 100%)' }}
>
  + Novo Registro
</button>
```

## Paleta de Cores

### Primárias
- **Roxo/Azul:** #667eea → #764ba2 (Ações principais)
- **Rosa/Vermelho:** #f093fb → #f5576c (Exclusão/Cancelamento)
- **Dourado:** #FFD700 → #FFC700 (Colapso/Especial)
- **Verde:** #4CAF50 → #45a049 (Sucesso/Criar)

### Contraste
Todos os gradientes garantem contraste mínimo de 4.5:1 com texto branco (WCAG AA)

### Sombras
```css
- Normal: 0 4px 15px rgba(102, 126, 234, 0.4)
- Hover: 0 6px 20px rgba(102, 126, 234, 0.6)
- Active: 0 2px 8px rgba(0, 0, 0, 0.15)
```

## Checklist de Implementação

Ao adicionar novos botões:

- [ ] Usar classe `.gradient-button` como base
- [ ] Adicionar modificador apropriado (delete-button, icon-btn, collapse-btn)
- [ ] Evitar estilos inline
- [ ] Verificar estado `:disabled` se aplicável
- [ ] Testar em mobile (< 768px)
- [ ] Verificar contraste com ferramentas de acessibilidade
- [ ] Testar com `prefers-reduced-motion` ativado

## Referências

- [WCAG 2.1 - Contrast Guidelines](https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum.html)
- [MDN - prefers-reduced-motion](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion)
- [MDN - prefers-contrast](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-contrast)
