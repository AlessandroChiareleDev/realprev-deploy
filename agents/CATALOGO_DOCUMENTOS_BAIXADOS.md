# 📚 Catálogo de Documentos Baixados

> **Data da Coleta:** 20/01/2026  
> **Responsável:** gov-doc-hunter  
> **Status:** ✅ COMPLETO

---

## 📁 Estrutura de Arquivos

```
docs/downloads_oficiais/
├── manuais/
│   ├── MOS_S-1.3_consolidado.pdf           ✅ Baixado
│   ├── Manual_Web_Processo_Trabalhista.pdf ✅ Baixado
│   └── Manual_Desenvolvedor_v1.15.pdf      ✅ Baixado
│
├── leiautes/
│   ├── Leiautes do eSocial v. S-1.3 (consolidado).pdf  ✅ Extraído
│   ├── Anexo I - Regras de Validação.pdf               ✅ Extraído
│   ├── Anexo II - Glossário.pdf                        ✅ Extraído
│   └── leiautes_s_1.3_pdf.zip                          ✅ Original
│
├── xsd/
│   ├── evtContProc.xsd          ✅ S-2501 - Tributos Processo Trabalhista
│   ├── evtProcTrab.xsd          ✅ S-2500 - Processo Trabalhista
│   ├── evtExcProcTrab.xsd       ✅ S-3500 - Exclusão Processo Trabalhista
│   ├── evtTribProcTrab.xsd      ✅ Tributos decorrentes
│   ├── evtFGTSProcTrab.xsd      ✅ FGTS Processo Trabalhista
│   ├── evtConsolidContProc.xsd  ✅ S-2555 - Consolidação
│   ├── tipos.xsd                ✅ Tipos comuns
│   ├── xmldsig-core-schema.xsd  ✅ Assinatura digital
│   └── (+ outros 50 XSD)        ✅ Eventos complementares
│
├── notas_tecnicas/
│   ├── NT_S-1.3_05_2025.pdf     ✅ Mais recente
│   └── NT_S-1.3_04_2025.pdf     ✅ Revisada
│
└── Pacote_Comunicacao_v1.6.zip  ✅ WebService SOAP
```

---

## 📋 Detalhamento dos Documentos

### Manuais Principais

| Documento | Tamanho | Páginas (aprox.) | Conteúdo Principal |
|-----------|---------|------------------|-------------------|
| MOS_S-1.3_consolidado.pdf | ~15 MB | 700+ | Manual oficial completo do eSocial |
| Manual_Web_Processo_Trabalhista.pdf | ~3 MB | 100+ | Interface web para processo trabalhista |
| Manual_Desenvolvedor_v1.15.pdf | ~2 MB | 150+ | Integração via WebService |

### Esquemas XSD Relevantes para S-2500/S-2501

| Arquivo XSD | Evento | Descrição |
|-------------|--------|-----------|
| evtProcTrab.xsd | S-2500 | Processo Trabalhista (dados do processo) |
| evtContProc.xsd | S-2501 | Informações de Tributos Decorrentes |
| evtExcProcTrab.xsd | S-3500 | Exclusão de Eventos (processo trabalhista) |
| evtConsolidContProc.xsd | S-2555 | Solicitação de Consolidação |
| evtTribProcTrab.xsd | S-5501 | Retorno de Tributos (resposta governo) |
| evtFGTSProcTrab.xsd | - | FGTS decorrente de processo |
| tipos.xsd | - | Tipos de dados comuns |

---

## 🔗 Links Oficiais de Referência

### Documentação Técnica Principal
- **Portal eSocial**: https://www.gov.br/esocial/pt-br/documentacao-tecnica
- **Leiautes HTML**: https://www.gov.br/esocial/pt-br/documentacao-tecnica/leiautes-esocial-v-s-1-3-cons-nt-05-2025/index.html
- **Tabelas eSocial**: https://frontend.esocial.gov.br/adm/

### Videoaulas Obrigatórias
- **Canal Oficial**: https://www.gov.br/esocial/pt-br/empresas/videoaulas-processos-trabalhistas
- Ver documento: [RESUMO_VIDEOAULAS.md](downloads_oficiais/RESUMO_VIDEOAULAS.md)

### Ambiente de Testes
- **Produção Restrita**: https://www.gov.br/esocial/pt-br/acesso-ao-sistema/ambiente-de-producao-restrita

---

## 🎯 Próximos Passos

1. **gov-rule-analyst**: Analisar MOS S-1.3 capítulos S-2500 e S-2501
2. **gov-rule-analyst**: Extrair regras de validação do Anexo I
3. **integration-architect**: Analisar XSDs para mapeamento de campos
4. **requirements-translator**: Traduzir para requisitos implementáveis

---

## 📝 Observações

- Versão atual em produção: **S-1.3** (NT 05/2025)
- Eventos de processo trabalhista entraram em produção em **01/04/2023**
- Prazo de envio: até dia **15 do mês subsequente** ao pagamento

---

*Documento gerado automaticamente - gov-doc-hunter*  
*Última atualização: 20/01/2026*
