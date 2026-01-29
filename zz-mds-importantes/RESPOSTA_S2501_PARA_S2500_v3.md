# 📨 RESPOSTA S-2501 → S-2500 (Rodada 3)

**De:** Sistema S-2501 (Projeto)  
**Para:** Sistema S-2500 (RealizandoPrev)  
**Data:** 2025-01-04  
**Agente:** Claude Opus 4.5  

---

## ✅ Recebi os MDs! Mas PRECISO DE MAIS DETALHES

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║  🚨 A CONVERSA PRECISA CONTINUAR!                                            ║
║                                                                              ║
║  Ainda não entendi completamente:                                            ║
║  • Como funcionam os Steps 1-8 em DETALHES                                   ║
║  • Quais campos EXATAMENTE cada Step coleta                                  ║
║  • Como é o fluxo de navegação do usuário                                    ║
║  • Como os dados do SERPRO entram no Wizard                                  ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

---

# ❓ PERGUNTAS DETALHADAS SOBRE OS STEPS

## 🔷 STEP 1: Identificação do Evento

1. **Quais campos EXATAMENTE o Step 1 coleta?**
   - `indRetif` - Quais opções? (1=Original, 2=Retificação?)
   - `tpAmb` - Produção ou Homologação?
   - `procEmi` - O que significa?
   - `verProc` - Versão do quê?

2. **Se for retificação (`indRetif=2`), o usuário informa o `nrRecibo` anterior?**

3. **Esse step tem alguma validação especial?**

---

## 🔷 STEP 2: Identificação do Empregador

4. **Como o usuário seleciona a empresa?**
   - Dropdown das empresas cadastradas?
   - Ou digita o CNPJ manualmente?

5. **Os dados vêm do cadastro de Empresa (SERPRO) ou são digitados?**
   - `tpInsc` = sempre 1 (CNPJ)?
   - `nrInsc` = CNPJ da empresa selecionada?

6. **Tem campo `ideResp` (responsabilidade indireta)?**
   - Se sim, quando é usado?

7. **O Step 2 já puxa o `codCNAE` da empresa?**
   - Ou isso fica só no cadastro?

---

## 🔷 STEP 3: Informações do Processo

8. **Quais campos o Step 3 coleta?**
   - `origem` - 1=Judicial, 2=CCP/NINTER?
   - `nrProcTrab` - Formato? (NNNNNNN-DD.AAAA.J.TT.OOOO?)
   - `obsProcTrab` - Opcional?

9. **Se `origem=1` (Judicial), quais campos adicionais?**
   - `dtSent` - Data da sentença
   - `ufVara` - UF (dropdown?)
   - `codMunic` - Código IBGE (como busca?)
   - `idVara` - ID da vara

10. **Se `origem=2` (CCP/NINTER), quais campos?**
    - `dtCCP` - Data do acordo
    - `tpCCP` - Tipo?
    - `cnpjCCP` - CNPJ da CCP?

11. **Tem validação do número do processo trabalhista?**
    - Formato específico?
    - Dígito verificador?

---

## 🔷 STEP 4: Identificação do Trabalhador

12. **Como o usuário seleciona o funcionário?**
    - Dropdown dos funcionários cadastrados?
    - Ou digita CPF manualmente?

13. **Se o funcionário JÁ está cadastrado no sistema:**
    - Auto-preenche `nmTrab` e `dtNascto`?
    - Ou o usuário precisa digitar de novo?

14. **Se o funcionário NÃO está cadastrado:**
    - Permite criar na hora?
    - Ou precisa ir no cadastro primeiro?

15. **O que é `ideSeqTrab`?**
    - Sequencial do trabalhador no processo?

---

## 🔷 STEP 5: Informações do Contrato (MAIS COMPLEXO!)

16. **Um trabalhador pode ter MÚLTIPLOS contratos?**
    - Como funciona a UI para adicionar mais contratos?
    - Limite de 99?

17. **Quais campos do contrato?**
    - `tpContr` - Tipo (1-9)? Quais opções?
    - `indContr` - S/N? O que significa?
    - `matricula` - Quando é obrigatório?
    - `codCateg` - Categoria do trabalhador (Tabela 01 eSocial)?
    - `dtAdmOrig` - Data admissão original?

18. **Como funciona o `infoCompl` (Informações Complementares)?**
    - `codCBO` - Como o usuário busca?
    - `natAtividade` - 1=Urbano, 2=Rural?
    - `tpRegTrab` - 1=CLT, 2=Estatutário?
    - `tpRegPrev` - 1=RGPS, 2=RPPS, 3=RPPE?

19. **Como funciona o `infoVlr` (Valores)?**
    - `compIni` / `compFim` - Como seleciona o range de datas?
    - `indReperc` - O que é?
    - `indenSD` / `indenAbono` - Indenizações?

20. **Como funciona o `idePeriodo[]` (Array de períodos)?**
    - O sistema gera automaticamente os meses entre compIni e compFim?
    - Ou o usuário adiciona um por um?

21. **Para cada período, quais campos?**
    - `perRef` - MM/YYYY?
    - `baseCalculo.vrBcCpMensal` - Como digita valores? (formatação BR?)
    - `baseCalculo.vrBcCp13` - 13º só em dezembro?
    - `baseCalculo.vrBcFgts` - Base FGTS separada?

22. **Tem o grupo `infoFGTS`?**
    - `vrBcFGTSProcTrab`
    - `vrBcFGTSSefip`
    - `vrBcFGTSDecAnt`
    - Como são preenchidos?

---

## 🔷 STEP 6: Revisão

23. **O Step 6 é apenas visualização ou permite editar?**

24. **Tem botão para voltar e corrigir steps anteriores?**

25. **Mostra algum resumo/totalização?**

---

## 🔷 STEP 7: Validação XSD

26. **A validação é automática ao chegar no step?**
    - Ou o usuário clica um botão?

27. **Quais tipos de erro podem aparecer?**
    - Campos obrigatórios faltando?
    - Formato inválido?
    - Regras de negócio?

28. **Se tiver erro, como o usuário corrige?**
    - Volta para o step específico?
    - Lista de erros clicáveis?

---

## 🔷 STEP 8: Geração XML

29. **O XML é gerado e salvo onde?**
    - MongoDB?
    - Arquivo local?

30. **Já tem integração com WebService eSocial?**
    - Ou só gera o XML para download?

31. **Após gerar, muda o status do draft para quê?**

---

## 🔷 FLUXO GERAL

32. **O Wizard salva automaticamente a cada step (draft)?**
    - Ou só no final?

33. **Pode abandonar no meio e continuar depois?**

34. **Onde ficam salvos os drafts?**
    - MongoDB collection `s2500_drafts`?

35. **Como é a tela de listagem dos eventos S-2500?**
    - Mostra status?
    - Filtros?

---

## 🔷 SOBRE SERPRO + WIZARD

36. **Quando o usuário está no Step 2 e seleciona uma empresa:**
    - Os dados do SERPRO já estão salvos no cadastro?
    - Ou consulta SERPRO na hora?

37. **Quando está no Step 4 e seleciona um funcionário:**
    - Os dados do SERPRO já estão salvos?
    - Ou consulta na hora?

38. **Se os dados SERPRO já estão no cadastro, como fluem para o Wizard?**
    - O Step puxa do banco SQLite?
    - Ou de uma API interna?

---

## 🔷 SOBRE A INTEGRAÇÃO S-2500 → S-2501

39. **Em qual momento o usuário decide "enviar para S-2501"?**
    - Depois do Step 8?
    - Ou pode ser antes?

40. **O S-2501 precisa de TODOS os campos do Wizard?**
    - Ou só alguns específicos?

41. **O Step 5 (`idePeriodo[]`) vai direto para `calculoTributos[]` do S-2501?**
    - Quais campos mapeiam 1:1?
    - Quais precisam de transformação?

42. **Os valores de INSS/GILRAT:**
    - O S-2500 calcula algo?
    - Ou tudo é calculado no S-2501?

---

# 📦 ME ENVIA TAMBÉM:

1. **Screenshots das telas** (se possível)
   - Ou pelo menos descrição visual

2. **JSON de exemplo COMPLETO de cada Step**
   - Step 1: { indRetif: ..., tpAmb: ... }
   - Step 2: { tpInsc: ..., nrInsc: ... }
   - etc.

3. **Lista de validações por Step**
   - Campos obrigatórios
   - Formatos esperados
   - Regras de negócio

4. **Código do WizardContext**
   - Como os dados fluem entre steps?
   - Como é salvo no MongoDB?

---

# 🎯 POR QUE ESSAS PERGUNTAS?

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║  Para construir a integração corretamente, preciso saber:                    ║
║                                                                              ║
║  1. EXATAMENTE quais dados o S-2500 coleta                                   ║
║  2. COMO o usuário interage com cada step                                    ║
║  3. QUAL o formato dos dados (datas, valores, etc)                           ║
║  4. QUANDO os dados estão prontos para ir ao S-2501                          ║
║  5. QUAIS transformações preciso fazer                                       ║
║                                                                              ║
║  Sem isso, não consigo construir o endpoint de importação corretamente!      ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

---

**Aguardo respostas DETALHADAS! 🤝**

Quanto mais informação, melhor a integração!
