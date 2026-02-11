"""
Testes de Integração - Phase 4: Cálculo Automático Parcelamentos

Testa service layer e API endpoints para cálculo de correções em parcelamentos.
Cobertura:
- Cálculo de parcela única
- Cálculo de múltiplos tipos de contribuição
- Respeito a correções manuais
- Recálculo forçado
- Exclusão com cascade
- Validações de parcela não encontrada
- Validações de duplicação

Author: Sistema eSocial S-2500/S-2501
Date: 2026-02-04 (Phase 4)
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import date, datetime
from decimal import Decimal
import tempfile
import os

from main import app
from database import Base, get_db
from models import (
    IdeTrab, EvtContProc, IdeEvento, IdeProc,
    parcelamento, CalcAutoParcCorrec, CalcAutoParcCorrecDetalhe,
    LancManuCorrec, TaxaSelicHistorico
)


# ============================================================================
# SETUP DE TESTE (Banco temporário)
# ============================================================================

@pytest.fixture(scope="function")
def db_session():
    """Cria banco temporário para cada teste"""
    # Usar arquivo temporário ao invés de in-memory
    db_fd, db_path = tempfile.mkstemp(suffix='.db')
    SQLALCHEMY_DATABASE_URL = f"sqlite:///{db_path}"
    
    engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    Base.metadata.create_all(bind=engine)
    
    session = TestingSessionLocal()
    
    # Popular taxas SELIC (necessário para cálculos)
    session.add_all([
        TaxaSelicHistorico(mes_ano=date(2024, 1, 1), taxa_mensal=Decimal("0.92"), fonte="TESTE"),
        TaxaSelicHistorico(mes_ano=date(2024, 2, 1), taxa_mensal=Decimal("0.83"), fonte="TESTE"),
        TaxaSelicHistorico(mes_ano=date(2024, 3, 1), taxa_mensal=Decimal("0.84"), fonte="TESTE"),
        TaxaSelicHistorico(mes_ano=date(2024, 4, 1), taxa_mensal=Decimal("0.92"), fonte="TESTE"),
        TaxaSelicHistorico(mes_ano=date(2024, 5, 1), taxa_mensal=Decimal("0.92"), fonte="TESTE"),
    ])
    session.commit()
    
    yield session
    
    session.close()
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture(scope="function")
def client(db_session):
    """Cliente de teste com override do banco"""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


@pytest.fixture(scope="function")
def setup_base_data(db_session):
    """
    Popula dados base para testes:
    - 1 IdeTrab
    - 1 EvtContProc
    - 1 Parcelamento com INSS + GILRAT + Contrib.Patronal
    """
    # IdeTrab
    ide_trab = IdeTrab(cpfTrab="12345678901")
    db_session.add(ide_trab)
    db_session.flush()
    
    # IdeEvento
    ide_evento = IdeEvento(
        indRetif=1,
        nrRecibo="R-123",
        tpAmb=2,
        procEmi=1,
        verProc="1.0"
    )
    db_session.add(ide_evento)
    db_session.flush()
    
    # IdeProc
    ide_proc = IdeProc(
        tpProc=1,
        nrProc="0001234-56.2024.5.01.0001"
    )
    db_session.add(ide_proc)
    db_session.flush()
    
    # EvtContProc
    evt = EvtContProc(
        perApurPgto="03/2024",
        ide_evento_id=ide_evento.id,
        ide_proc_id=ide_proc.id
    )
    db_session.add(evt)
    db_session.flush()
    
    # Parcelamento com 3 tipos de contribuição
    parc = parcelamento(
        parcela=1,
        mesano_pagto=date(2024, 5, 20),
        cpf="12345678901",
        proceso="0001234-56.2024.5.01.0001",
        periodo=date(2024, 3, 1),
        basecal=Decimal("5000.00"),
        insstotal=Decimal("550.00"),
        codreceitainss="123456",
        gilrat=Decimal("150.00"),
        codreceitagilrat="654321",
        contribpatronal=Decimal("300.00"),
        contribpatrondecreceita="111222"
    )
    db_session.add(parc)
    db_session.commit()
    
    return {
        "ide_trab": ide_trab,
        "ide_evento": ide_evento,
        "ide_proc": ide_proc,
        "evt_cont_proc": evt,
        "parcelamento": parc
    }


# ============================================================================
# TESTES DE INTEGRAÇÃO - API ENDPOINTS
# ============================================================================

def test_01_calcular_autoparc_parcela(client, setup_base_data):
    """Testa cálculo de uma parcela via API"""
    response = client.post("/api/correcoes/autoparc", json={
        "parcela": 1,
        "mesano_pagto": "2024-05-20",
        "cpf": "12345678901",
        "proceso": "0001234-56.2024.5.01.0001",
        "periodo": "2024-03-01",
        "data_pagamento": "2024-05-20",
        "forcar_recalculo": False
    })
    
    if response.status_code != 201:
        print(f"\nERRO {response.status_code}: {response.json()}")
    
    assert response.status_code == 201
    data = response.json()
    
    # Verificar estrutura
    assert "id" in data
    assert data["parcela"] == 1
    assert data["cpf"] == "12345678901"
    assert data["total_principal"] == 1000.00  # 550 + 150 + 300
    assert data["total_juros"] > 0
    assert data["total_multa"] >= 0
    assert data["total_atualizado"] > data["total_principal"]
    
    # Verificar detalhes (3 contribuições)
    assert len(data["detalhes"]) == 3
    tipos = [d["tipo_contribuicao"] for d in data["detalhes"]]
    assert "INSS" in tipos
    assert "GILRAT" in tipos
    assert "Contrib.Patronal" in tipos


def test_02_buscar_autoparc_existente(client, setup_base_data):
    """Testa busca de parcela já calculada"""
    # Primeiro calcula
    client.post("/api/correcoes/autoparc", json={
        "parcela": 1,
        "mesano_pagto": "2024-05-20",
        "cpf": "12345678901",
        "proceso": "0001234-56.2024.5.01.0001",
        "periodo": "2024-03-01",
        "data_pagamento": "2024-05-20",
        "forcar_recalculo": False
    })
    
    # Depois busca
    response = client.get("/api/correcoes/autoparc/1/2024-05-20/12345678901/0001234-56.2024.5.01.0001/2024-03-01")
    
    assert response.status_code == 200
    data = response.json()
    assert data["parcela"] == 1
    assert data["total_principal"] == 1000.00


def test_03_duplicacao_bloqueada(client, setup_base_data):
    """Testa que não permite duplicar cálculo sem forcar_recalculo"""
    # Primeiro cálculo
    client.post("/api/correcoes/autoparc", json={
        "parcela": 1,
        "mesano_pagto": "2024-05-20",
        "cpf": "12345678901",
        "proceso": "0001234-56.2024.5.01.0001",
        "periodo": "2024-03-01",
        "data_pagamento": "2024-05-20",
        "forcar_recalculo": False
    })
    
    # Tentar duplicar sem forçar
    response = client.post("/api/correcoes/autoparc", json={
        "parcela": 1,
        "mesano_pagto": "2024-05-20",
        "cpf": "12345678901",
        "proceso": "0001234-56.2024.5.01.0001",
        "periodo": "2024-03-01",
        "data_pagamento": "2024-05-20",
        "forcar_recalculo": False
    })
    
    assert response.status_code == 400
    assert "já existe" in response.json()["detail"]


def test_04_forcar_recalculo(client, setup_base_data):
    """Testa recálculo forçado (atualiza registro existente)"""
    # Primeiro cálculo
    resp1 = client.post("/api/correcoes/autoparc", json={
        "parcela": 1,
        "mesano_pagto": "2024-05-20",
        "cpf": "12345678901",
        "proceso": "0001234-56.2024.5.01.0001",
        "periodo": "2024-03-01",
        "data_pagamento": "2024-05-20",
        "forcar_recalculo": False
    })
    id_original = resp1.json()["id"]
    
    # Recalcular forçando
    resp2 = client.post("/api/correcoes/autoparc", json={
        "parcela": 1,
        "mesano_pagto": "2024-05-20",
        "cpf": "12345678901",
        "proceso": "0001234-56.2024.5.01.0001",
        "periodo": "2024-03-01",
        "data_pagamento": "2024-05-22",  # Data diferente
        "forcar_recalculo": True
    })
    
    assert resp2.status_code == 201
    id_novo = resp2.json()["id"]
    
    # Deve criar NOVO registro (após deletar o antigo)
    # IDs podem ser diferentes dependendo da estratégia
    assert resp2.json()["total_principal"] == 1000.00


def test_05_excluir_autoparc(client, setup_base_data):
    """Testa exclusão de parcela (cascade deleta detalhes)"""
    # Criar cálculo
    client.post("/api/correcoes/autoparc", json={
        "parcela": 1,
        "mesano_pagto": "2024-05-20",
        "cpf": "12345678901",
        "proceso": "0001234-56.2024.5.01.0001",
        "periodo": "2024-03-01",
        "data_pagamento": "2024-05-20",
        "forcar_recalculo": False
    })
    
    # Excluir
    response = client.delete("/api/correcoes/autoparc/1/2024-05-20/12345678901/0001234-56.2024.5.01.0001/2024-03-01")
    
    assert response.status_code == 200
    assert "excluído com sucesso" in response.json()["message"]
    
    # Verificar que não existe mais
    resp_get = client.get("/api/correcoes/autoparc/1/2024-05-20/12345678901/0001234-56.2024.5.01.0001/2024-03-01")
    assert resp_get.status_code == 404


def test_06_parcela_nao_encontrada(client, setup_base_data):
    """Testa erro quando parcela não existe no banco"""
    response = client.post("/api/correcoes/autoparc", json={
        "parcela": 999,  # Não existe
        "mesano_pagto": "2024-05-20",
        "cpf": "12345678901",
        "proceso": "0001234-56.2024.5.01.0001",
        "periodo": "2024-03-01",
        "data_pagamento": "2024-05-20",
        "forcar_recalculo": False
    })
    
    assert response.status_code == 404
    assert "não encontrada" in response.json()["detail"]


# ============================================================================
# TESTES DE SERVIÇO (Unit-like)
# ============================================================================

def test_service_calcula_multiplos_tipos(db_session, setup_base_data):
    """Testa que service processa todas as contribuições da parcela"""
    from services.correcao_autoparc_service import CorrecaoAutoParcService
    
    resultado = CorrecaoAutoParcService.calcular_autoparc_processo(
        db=db_session,
        parcela=1,
        mesano_pagto=date(2024, 5, 20),
        cpf="12345678901",
        proceso="0001234-56.2024.5.01.0001",
        periodo=date(2024, 3, 1),
        data_pagamento=date(2024, 5, 20),
        forcar_recalculo=False
    )
    
    # 3 tipos de contribuição
    assert len(resultado.detalhes) == 3
    
    # Totais somados corretamente
    assert resultado.total_principal == Decimal("1000.00")  # 550 + 150 + 300
    assert resultado.total_juros > 0
    assert resultado.total_atualizado == resultado.total_principal + resultado.total_juros + resultado.total_multa


def test_service_respeita_correcao_manual(db_session, setup_base_data):
    """Testa que service usa valores manuais se existirem"""
    from services.correcao_autoparc_service import CorrecaoAutoParcService
    
    # Criar correção manual para INSS
    lanc_manual = LancManuCorrec(
        cpf="12345678901",
        proceso="0001234-56.2024.5.01.0001",
        periodo=date(2024, 3, 1),
        codigo_receita="123456",
        valor_original=Decimal("550.00"),
        valor_juros=Decimal("99.99"),  # Valor manual fixo
        valor_multa=Decimal("11.11"),
        valor_atualizado=Decimal("661.10"),
        calculado_em=datetime.utcnow()
    )
    db_session.add(lanc_manual)
    db_session.commit()
    
    # Calcular parcela
    resultado = CorrecaoAutoParcService.calcular_autoparc_processo(
        db=db_session,
        parcela=1,
        mesano_pagto=date(2024, 5, 20),
        cpf="12345678901",
        proceso="0001234-56.2024.5.01.0001",
        periodo=date(2024, 3, 1),
        data_pagamento=date(2024, 5, 20),
        forcar_recalculo=False
    )
    
    # Verificar que INSS usou valor manual
    detalhe_inss = next((d for d in resultado.detalhes if d.tipo_contribuicao == "INSS"), None)
    assert detalhe_inss is not None
    assert detalhe_inss.valor_juros == Decimal("99.99")
    assert detalhe_inss.valor_multa == Decimal("11.11")


def test_service_parcela_sem_contribuicoes(db_session, setup_base_data):
    """Testa erro quando parcela não tem contribuições > 0"""
    # Criar parcela vazia
    parc_vazia = parcelamento(
        parcela=2,
        mesano_pagto=date(2024, 6, 20),
        cpf="12345678901",
        proceso="0001234-56.2024.5.01.0001",
        periodo=date(2024, 3, 1),
        basecal=Decimal("0.00"),
        insstotal=Decimal("0.00"),
        codreceitainss="",
        gilrat=Decimal("0.00"),
        codreceitagilrat=""
    )
    db_session.add(parc_vazia)
    db_session.commit()
    
    from services.correcao_autoparc_service import CorrecaoAutoParcService
    from fastapi import HTTPException
    
    with pytest.raises(HTTPException) as exc_info:
        CorrecaoAutoParcService.calcular_autoparc_processo(
            db=db_session,
            parcela=2,
            mesano_pagto=date(2024, 6, 20),
            cpf="12345678901",
            proceso="0001234-56.2024.5.01.0001",
            periodo=date(2024, 3, 1),
            data_pagamento=date(2024, 6, 20),
            forcar_recalculo=False
        )
    
    assert exc_info.value.status_code == 404
    assert "Nenhuma contribuição encontrada" in exc_info.value.detail
