# 📚 Como Gerar Documentação

Este guia explica como gerar os documentos PDF do sistema eSocial.

---

## 🚀 Método 1: Duplo Clique (MAIS FÁCIL)

1. Vá até a pasta: `C:\Dev\Projeto`
2. **Duplo clique** em: `GERAR-DOCUMENTOS.bat`
3. Aguarde a geração
4. Escolha se deseja abrir os documentos
5. No navegador: `Ctrl + P` → Salvar como PDF

---

## ⚡ Método 2: PowerShell

```powershell
# Abrir PowerShell na pasta do projeto
cd C:\Dev\Projeto

# Executar script
.\GERAR-DOCUMENTOS.ps1

# Abrir navegador e salvar como PDF
```

---

## 🔧 Método 3: Comando Direto

```powershell
# Gerar apenas o Fluxograma
pandoc .\docs\FLUXOGRAMA_COMPLETO_SISTEMA.md -o .\docs\pdf\FLUXOGRAMA.html --standalone --toc

# Gerar apenas a Documentação Técnica
pandoc .\docs\DOCUMENTACAO_TECNICA_ESOCIAL.md -o .\docs\pdf\DOCUMENTACAO.html --standalone --toc

# Abrir no navegador
Start-Process .\docs\pdf\FLUXOGRAMA.html
```

---

## 📄 Salvar como PDF (No Navegador)

Depois que o HTML abrir:

1. **Ctrl + P** (ou Arquivo → Imprimir)
2. **Destino:** Selecione "Salvar como PDF"
3. **Layout:** Retrato
4. **Margens:** Padrão
5. **Opções:** 
   - ✓ Gráficos de fundo
   - ✓ Cabeçalhos e rodapés (opcional)
6. **Salvar** em: `C:\Dev\Projeto\docs\pdf\`

---

## 📂 Documentos Disponíveis

| Documento | Arquivo Fonte | HTML Gerado | Descrição |
|-----------|---------------|-------------|-----------|
| **Fluxograma Completo** | `FLUXOGRAMA_COMPLETO_SISTEMA.md` | `FLUXOGRAMA_SISTEMA.html` | Fluxos detalhados do sistema |
| **Documentação Técnica** | `DOCUMENTACAO_TECNICA_ESOCIAL.md` | `DOCUMENTACAO_TECNICA.html` | Documentação completa |

---

## 🎯 Adicionar Novo Documento

Para adicionar um novo documento à geração automática:

1. Abra: `GERAR-DOCUMENTOS.ps1`
2. Adicione na lista `$documentos`:

```powershell
@{
    Nome = "Meu Novo Documento"
    Entrada = ".\docs\MEU_DOCUMENTO.md"
    Saida = ".\docs\pdf\MEU_DOCUMENTO.html"
}
```

3. Salve e execute `.\GERAR-DOCUMENTOS.ps1`

---

## ❓ Troubleshooting

### Pandoc não encontrado
```powershell
# Reinstalar Pandoc
.\scripts\install-pandoc-safe.ps1

# Verificar instalação
pandoc --version
```

### HTML não abre
```powershell
# Abrir manualmente
Start-Process .\docs\pdf\FLUXOGRAMA_SISTEMA.html
```

### Erro de permissão
```powershell
# Executar PowerShell como Administrador
# Win + X → Terminal (Admin)
cd C:\Dev\Projeto
.\GERAR-DOCUMENTOS.ps1
```

---

## 📋 Estrutura de Pastas

```
C:\Dev\Projeto\
├── GERAR-DOCUMENTOS.ps1     ← Script PowerShell
├── GERAR-DOCUMENTOS.bat     ← Duplo clique
├── docs/
│   ├── FLUXOGRAMA_COMPLETO_SISTEMA.md
│   ├── DOCUMENTACAO_TECNICA_ESOCIAL.md
│   └── pdf/
│       ├── FLUXOGRAMA_SISTEMA.html    ← Gerado
│       ├── DOCUMENTACAO_TECNICA.html  ← Gerado
│       ├── FLUXOGRAMA_SISTEMA.pdf     ← Você salva aqui
│       └── DOCUMENTACAO_TECNICA.pdf   ← Você salva aqui
└── scripts/
    └── install-pandoc-safe.ps1
```

---

## ✅ Checklist Rápido

- [ ] Pandoc instalado (`pandoc --version`)
- [ ] Na pasta `C:\Dev\Projeto`
- [ ] Executar `GERAR-DOCUMENTOS.bat` ou `.\GERAR-DOCUMENTOS.ps1`
- [ ] Aguardar geração dos HTML
- [ ] Abrir no navegador
- [ ] Ctrl + P → Salvar como PDF
- [ ] Salvar em `docs\pdf\`

---

**Pronto para gerar documentação profissional! 🚀**
