# Mapeamento Completo de Códigos de Receita - eSocial S-2501

## Códigos Atualmente Mapeados

✅ **INSS - Contribuição Previdenciária:**
- 108251 (corrigido) - INSS Segurado Empregado
- 115808 - INSS
- 164651 - INSS

✅ **GILRAT (SAT/RAT):**
- 113851 - GILRAT
- 113859 - GILRAT

✅ **Terceiros:**
- 117051, 117659, 120051, 121851, 122151, 115851

## Códigos Pendentes de Mapeamento

### 📋 Fonte: Tabela RFB e XSD eSocial

**INSS Adicional:**
- 108203 - INSS Contribuinte Individual
- 108253 - INSS Entidade Filantrópica
- 130651 - INSS Simples Nacional - MEI

**GILRAT/SAT Adicional:**
- 113803 - SAT/RAT

**Terceiros Adicional:**
- 117659 - SENAR
- 120051 - Salário Educação
- 121851 - INCRA
- 122151 - Sistema S (SESI, SENAI, etc)
- 115851 - Outras entidades

**Seguro Desemprego:**
- 129051 - Seguro Desemprego

**Contribuição Sindical:**
- 122653 - Contribuição Sindical Laboral

## ✅ Ação Necessária

Atualizar função `obter_tipo_contribuicao()` em:
- `python-backend/services/correcao_auto100_service.py`

Com todos os códigos acima.
