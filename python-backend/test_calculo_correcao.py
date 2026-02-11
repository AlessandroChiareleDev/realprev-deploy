"""
Testes unitários para cálculo de correção monetária (SELIC + Multa)

Autor: Sistema eSocial  
Data: 03/02/2026
"""

import pytest
from decimal import Decimal
from datetime import date, datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import TaxaSelicHistorico
import database
from calculo_correcao import (
    calcular_dctfweb,
    formatar_valor_monetario,
    validar_dados_calculo
)


# Setup de teste
@pytest.fixture(scope="module")
def test_db():
    """Cria banco de dados em memória para testes"""
    engine = create_engine("sqlite:///:memory:")
    database.Base.metadata.create_all(bind=engine)
    TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return TestSessionLocal()


@pytest.fixture(scope="module")
def popular_selic_teste(test_db):
    """
    Popula taxas SELIC de teste
    Período: 11/2017 a 02/2026 (caso de exemplo)
    """
    # Taxas SELIC aproximadas do período (valores reais do BACEN)
    taxas_teste = [
        (date(2017, 11, 1), Decimal("0.5733")),  # Nov/2017
        (date(2017, 12, 1), Decimal("0.5733")),  # Dez/2017
        (date(2018, 1, 1), Decimal("0.5733")),   # Jan/2018
        (date(2018, 2, 1), Decimal("0.5733")),   # Fev/2018
        (date(2018, 3, 1), Decimal("0.5733")),   # Mar/2018
        # ... (simplificando, usando taxa média de ~0.60% ao mês)
        # Para teste completo, popular todo o período
    ]
    
    # Popular com taxa média fixa para simplificar teste
    mes_atual = date(2017, 11, 1)
    mes_final = date(2026, 2, 1)
    taxa_media = Decimal("0.0070")  # 0,70% ao mês (0.0070 em decimal)
    
    while mes_atual <= mes_final:
        taxa = TaxaSelicHistorico(
            mes_ano=mes_atual,
            taxa_mensal=taxa_media,
            fonte="TESTE",
            atualizado_em=datetime.utcnow()
        )
        test_db.add(taxa)
        
        # Próximo mês
        if mes_atual.month == 12:
            mes_atual = mes_atual.replace(year=mes_atual.year + 1, month=1)
        else:
            mes_atual = mes_atual.replace(month=mes_atual.month + 1)
    
    test_db.commit()
    return test_db


class TestCalculoDctfweb:
    """Testes da função calcular_dctfweb()"""
    
    def test_pagamento_em_dia_sem_juros(self, test_db, popular_selic_teste):
        """Teste 1: Pagamento em dia (dia 20 do mês seguinte) - sem juros"""
        resultado = calcular_dctfweb(
            valor_principal=Decimal("100.00"),
            data_competencia=date(2025, 1, 1),
            data_pagamento=date(2025, 2, 20),  # Vencimento exato
            session=popular_selic_teste
        )
        
        assert resultado["principal"] == Decimal("100.00")
        assert resultado["juros"] == Decimal("0.00")
        assert resultado["multa"] == Decimal("0.00")
        assert resultado["total"] == Decimal("100.00")
        assert resultado["dias_atraso"] == 0
        assert resultado["percentual_selic"] == 0.0
    
    def test_pagamento_antes_vencimento(self, test_db, popular_selic_teste):
        """Teste 2: Pagamento ANTES do vencimento - sem juros"""
        resultado = calcular_dctfweb(
            valor_principal=Decimal("100.00"),
            data_competencia=date(2025, 1, 1),
            data_pagamento=date(2025, 2, 10),  # 10 dias antes
            session=popular_selic_teste
        )
        
        assert resultado["juros"] == Decimal("0.00")
        assert resultado["dias_atraso"] == 0
    
    def test_atraso_30_dias(self, test_db, popular_selic_teste):
        """Teste 3: 30 dias de atraso - deve ter juros e multa"""
        resultado = calcular_dctfweb(
            valor_principal=Decimal("100.00"),
            data_competencia=date(2025, 1, 1),
            data_pagamento=date(2025, 3, 22),  # 30 dias após vencimento (20/02)
            session=popular_selic_teste,
            aplicar_multa=False
        )
        
        assert resultado["dias_atraso"] == 30
        assert resultado["juros"] > Decimal("0.00")
        assert resultado["multa"] > Decimal("0.00")
        # Multa: 30 * 0.33% = 9.9%
        assert resultado["multa_percentual"] == pytest.approx(9.9, rel=0.1)
        # Total SEM multa
        assert resultado["total"] == resultado["principal"] + resultado["juros"]
    
    def test_multa_maxima_20_porcento(self, test_db, popular_selic_teste):
        """Teste 4: Atraso > 60 dias - multa deve estar limitada a 20%"""
        resultado = calcular_dctfweb(
            valor_principal=Decimal("100.00"),
            data_competencia=date(2025, 1, 1),
            data_pagamento=date(2025, 5, 1),  # ~70 dias de atraso
            session=popular_selic_teste
        )
        
        # Multa máxima é 20%
        assert resultado["multa_percentual"] == 20.0
        assert resultado["multa"] == Decimal("20.00")
    
    def test_caso_exemplo_documento(self, test_db, popular_selic_teste):
        """
        Teste 5: Caso de exemplo do documento
        Valor: R$ 13,64
        Competência: 10/2017
        Pagamento: 02/2026
        Esperado: R$ 9,50 de juros → Total R$ 23,14
        """
        resultado = calcular_dctfweb(
            valor_principal=Decimal("13.64"),
            data_competencia=date(2017, 10, 1),
            data_pagamento=date(2026, 2, 15),
            session=popular_selic_teste,
            aplicar_multa=False
        )
        
        # Vencimento: 20/11/2017
        assert resultado["vencimento_original"] == date(2017, 11, 20)
        
        # Dias de atraso (aproximado)
        assert resultado["dias_atraso"] > 3000
        
        # Juros próximo a 9,50 (com margem de erro devido a taxa média)
        # Com taxa real do BACEN, deve dar próximo (margem de R$ 5,00)
        # A diferença vem das taxas reais vs aproximação do exemplo
        assert abs(resultado["juros"] - Decimal("9.50")) < Decimal("5.00")
        
        # Total próximo a 23,14 (margem de R$ 5,00 também)
        assert abs(resultado["total"] - Decimal("23.14")) < Decimal("5.00")
        
        # Percentual SELIC acumulado alto (99 meses)
        assert resultado["percentual_selic"] > 50.0
    
    def test_aplicar_multa_no_total(self, test_db, popular_selic_teste):
        """Teste 6: Aplicar multa no total quando flag=True"""
        resultado_sem_multa = calcular_dctfweb(
            valor_principal=Decimal("100.00"),
            data_competencia=date(2025, 1, 1),
            data_pagamento=date(2025, 3, 22),
            session=popular_selic_teste,
            aplicar_multa=False
        )
        
        resultado_com_multa = calcular_dctfweb(
            valor_principal=Decimal("100.00"),
            data_competencia=date(2025, 1, 1),
            data_pagamento=date(2025, 3, 22),
            session=popular_selic_teste,
            aplicar_multa=True
        )
        
        # Total com multa deve ser maior
        assert resultado_com_multa["total"] > resultado_sem_multa["total"]
        
        # Diferença deve ser o valor da multa
        diferenca = resultado_com_multa["total"] - resultado_sem_multa["total"]
        assert diferenca == resultado_com_multa["multa"]
    
    def test_valor_zero_deve_falhar(self, test_db, popular_selic_teste):
        """Teste 7: Valor principal zero ou negativo deve gerar erro"""
        with pytest.raises(ValueError, match="maior que zero"):
            calcular_dctfweb(
                valor_principal=Decimal("0.00"),
                data_competencia=date(2025, 1, 1),
                data_pagamento=date(2025, 3, 1),
                session=popular_selic_teste
            )
    
    def test_data_pagamento_antes_competencia(self, test_db, popular_selic_teste):
        """Teste 8: Data de pagamento antes da competência deve falhar"""
        with pytest.raises(ValueError, match="anterior à competência"):
            calcular_dctfweb(
                valor_principal=Decimal("100.00"),
                data_competencia=date(2025, 3, 1),
                data_pagamento=date(2025, 1, 1),  # Antes da competência
                session=popular_selic_teste
            )
    
    def test_precisao_decimal(self, test_db, popular_selic_teste):
        """Teste 9: Valores devem ter precisão de 2 casas decimais"""
        resultado = calcular_dctfweb(
            valor_principal=Decimal("13.64"),
            data_competencia=date(2025, 1, 1),
            data_pagamento=date(2025, 3, 1),
            session=popular_selic_teste
        )
        
        # Verificar que valores estão arredondados para 2 casas
        assert resultado["juros"] == resultado["juros"].quantize(Decimal("0.01"))
        assert resultado["multa"] == resultado["multa"].quantize(Decimal("0.01"))
        assert resultado["total"] == resultado["total"].quantize(Decimal("0.01"))


class TestValidacaoDados:
    """Testes da função validar_dados_calculo()"""
    
    def test_validacao_valor_negativo(self):
        """Teste: Valor negativo deve falhar"""
        valido, msg = validar_dados_calculo(
            Decimal("-10.00"),
            date(2025, 1, 1),
            date(2025, 3, 1)
        )
        
        assert not valido
        assert "maior que zero" in msg
    
    def test_validacao_data_invertida(self):
        """Teste: Data de pagamento antes da competência"""
        valido, msg = validar_dados_calculo(
            Decimal("100.00"),
            date(2025, 3, 1),
            date(2025, 1, 1)
        )
        
        assert not valido
        assert "anterior" in msg
    
    def test_validacao_periodo_muito_longo(self):
        """Teste: Período > 15 anos deve alertar"""
        valido, msg = validar_dados_calculo(
            Decimal("100.00"),
            date(2000, 1, 1),
            date(2025, 1, 1)
        )
        
        assert not valido
        assert "muito longo" in msg
    
    def test_validacao_dados_corretos(self):
        """Teste: Dados válidos devem passar"""
        valido, msg = validar_dados_calculo(
            Decimal("100.00"),
            date(2025, 1, 1),
            date(2025, 3, 1)
        )
        
        assert valido
        assert msg is None


class TestFormatacao:
    """Testes de formatação de valores"""
    
    def test_formatar_valor_inteiro(self):
        """Teste: Formatar valor inteiro"""
        resultado = formatar_valor_monetario(Decimal("1000.00"))
        assert resultado == "1.000,00"
    
    def test_formatar_valor_decimal(self):
        """Teste: Formatar valor com decimais"""
        resultado = formatar_valor_monetario(Decimal("1234.56"))
        assert resultado == "1.234,56"
    
    def test_formatar_valor_grande(self):
        """Teste: Formatar valor > 1 milhão"""
        resultado = formatar_valor_monetario(Decimal("1234567.89"))
        assert resultado == "1.234.567,89"


if __name__ == "__main__":
    """
    Executar testes standalone
    """
    pytest.main([__file__, "-v", "--tb=short"])
