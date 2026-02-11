"""
Testes de Integração - Correção Monetária (SELIC + Multa)

Testa o fluxo completo:
1. Criar lançamento manual
2. Calcular correção
3. Salvar correção
4. Buscar correção
5. Validar valores
6. Excluir
"""

import pytest
from datetime import datetime, date
from decimal import Decimal
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Setup de teste
from database import Base, SessionLocal, get_db
from main import app
from models import (
    IdeEvento, IdeEmpregador, IdeProc, EvtContProc,
    IdeTrab, CalcTrib, InfoCRContrib,
    TaxaSelicHistorico, LancManuCorrec
)
from services.correcao_service import CorrecaoService


# Database de teste em arquivo temporário (não in-memory para evitar problemas de isolation)
import tempfile
import os

TEMP_DB_FILE = tempfile.mktemp(suffix=".db")
SQLALCHEMY_DATABASE_URL = f"sqlite:///{TEMP_DB_FILE}"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture
def test_db():
    """Cria banco de dados de teste"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    
    # DEBUG: Verificar tabelas criadas
    print("\\n=== TABELAS CRIADAS ===")
    for table in Base.metadata.tables.keys():
        print(f"  - {table}")
    print("=======================\\n")
    
    # Popular taxas SELIC de teste
    for ano in range(2020, 2027):
        for mes in range(1, 13):
            if ano == 2026 and mes > 2:
                break
            taxa = TaxaSelicHistorico(
                mes_ano=date(ano, mes, 1),
                taxa_mensal=Decimal("0.0070"),  # 0,70% ao mês
                fonte="TESTE",
                atualizado_em=datetime.now()
            )
            db.add(taxa)
    
    db.commit()
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine)
    
    # Limpar arquivo temporário
    try:
        if os.path.exists(TEMP_DB_FILE):
            os.remove(TEMP_DB_FILE)
    except:
        pass


@pytest.fixture
def test_client(test_db):
    """Cliente de teste FastAPI"""
    def override_get_db():
        try:
            yield test_db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


@pytest.fixture
def dados_teste(test_db):
    """Cria dados de teste completos"""
    # 1. IdeEvento
    ide_evento = IdeEvento(
        indRetif=0,
        tpAmb=2,
        procEmi=1,
        verProc="1.0"
    )
    test_db.add(ide_evento)
    test_db.flush()
    
    # 2. IdeEmpregador
    ide_empregador = IdeEmpregador(
        tplnsc="1",
        nrinsc="12345678000190",
        codCNAE="6201500",
        natJur="2062",
        nome="Empresa Teste LTDA",
        razao_social="Empresa Teste LTDA",
        coop="N",
        ccp="N",
        agro="N"
    )
    test_db.add(ide_empregador)
    test_db.flush()
    
    # 3. IdeProc
    ide_proc = IdeProc(
        tpProc=1,
        nrProc="0001234-56.2020.5.01.0001"
    )
    test_db.add(ide_proc)
    test_db.flush()
    
    # 4. EvtContProc
    evt_cont_proc = EvtContProc(
        tpProc=1,
        nrProcTrab="0001234-56.2020.5.01.0001",
        perApurPgto="02/2026",  # Pagamento em fev/2026
        ideSeqProc="1",
        ide_empregador_id=ide_empregador.id,
        ide_proc_id=ide_proc.id,
        ide_evento_id=ide_evento.id
    )
    test_db.add(evt_cont_proc)
    test_db.flush()
    
    # 5. IdeTrab
    ide_trab = IdeTrab(
        cpfTrab="12345678901",
        evt_cont_proc_id=evt_cont_proc.id
    )
    test_db.add(ide_trab)
    test_db.flush()
    
    # 6. CalcTrib
    calc_trib = CalcTrib(
        perRef="01/2023",  # Competência jan/2023
        vrBcCpMensal=Decimal("1000.00"),
        vrBcCp13=Decimal("0.00"),
        vrinss=Decimal("0.00"),
        vrinss13=Decimal("0.00"),
        ide_trab_id=ide_trab.id
    )
    test_db.add(calc_trib)
    test_db.flush()
    
    # 7. InfoCRContrib
    info_cr = InfoCRContrib(
        tpCR=109901,
        vrCR=Decimal("100.00"),  # Valor principal R$ 100,00
        calc_trib_id=calc_trib.id
    )
    test_db.add(info_cr)
    test_db.flush()
    
    test_db.commit()
    
    return {
        'calc_trib': calc_trib,
        'info_cr': info_cr,
        'evt_cont_proc': evt_cont_proc,
        'ide_trab': ide_trab
    }


class TestCorrecaoIntegration:
    """Testes de integração do fluxo completo"""
    
    def test_01_calcular_correcao_simples(self, test_client):
        """Teste 1: Calcular correção sem salvar (preview)"""
        response = test_client.post(
            "/api/correcoes/manual/calcular",
            json={
                "valor_principal": 100.00,
                "data_competencia": "01/2023",
                "data_pagamento": "02/2026",
                "aplicar_multa": False
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Validar estrutura da resposta
        assert "principal" in data
        assert "juros" in data
        assert "multa" in data
        assert "total" in data
        assert "percentual_selic" in data
        assert "dias_atraso" in data
        
        # Validar valores
        assert data["principal"] == 100.00
        assert data["juros"] > 0  # Deve ter juros
        assert data["total"] > 100.00  # Total > principal
        assert data["dias_atraso"] > 1000  # ~3 anos = ~1095 dias
    
    def test_02_salvar_correcao_lancamento_manual(self, test_client, dados_teste):
        """Teste 2: Salvar correção de lançamento manual"""
        calc_trib = dados_teste['calc_trib']
        info_cr = dados_teste['info_cr']
        evt_cont_proc = dados_teste['evt_cont_proc']
        
        response = test_client.post(
            "/api/correcoes/manual",
            json={
                "calc_trib_id": calc_trib.id,
                "info_cr_contrib_id": info_cr.id,
                "evt_cont_proc_id": evt_cont_proc.id,
                "aplicar_multa": False
            }
        )
        
        if response.status_code != 201:
            print(f"ERRO {response.status_code}: {response.json()}")
        
        assert response.status_code == 201
        data = response.json()
        
        # Validar resposta
        assert data["id"] > 0
        assert data["calc_trib_id"] == calc_trib.id
        assert data["info_cr_contrib_id"] == info_cr.id
        assert data["evt_cont_proc_id"] == evt_cont_proc.id
        assert data["vrCR_original"] == 100.00
        assert data["valor_juros"] > 0
        assert data["vrCR_atualizado"] > 100.00
    
    def test_03_buscar_correcao_existente(self, test_client, dados_teste):
        """Teste 3: Buscar correção já salva"""
        calc_trib = dados_teste['calc_trib']
        
        # Primeiro salvar
        test_client.post(
            "/api/correcoes/manual",
            json={
                "calc_trib_id": calc_trib.id,
                "info_cr_contrib_id": dados_teste['info_cr'].id,
                "evt_cont_proc_id": dados_teste['evt_cont_proc'].id,
                "aplicar_multa": False
            }
        )
        
        # Depois buscar
        response = test_client.get(f"/api/correcoes/manual/{calc_trib.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["calc_trib_id"] == calc_trib.id
    
    def test_04_listar_correcoes_processo(self, test_client, dados_teste):
        """Teste 4: Listar correções de um processo"""
        evt_cont_proc = dados_teste['evt_cont_proc']
        
        # Salvar correção
        test_client.post(
            "/api/correcoes/manual",
            json={
                "calc_trib_id": dados_teste['calc_trib'].id,
                "info_cr_contrib_id": dados_teste['info_cr'].id,
                "evt_cont_proc_id": evt_cont_proc.id,
                "aplicar_multa": False
            }
        )
        
        # Listar
        response = test_client.get(f"/api/correcoes/processo/{evt_cont_proc.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
    
    def test_05_resumo_correcoes_processo(self, test_client, dados_teste):
        """Teste 5: Obter resumo das correções de um processo"""
        evt_cont_proc = dados_teste['evt_cont_proc']
        
        # Salvar correção
        test_client.post(
            "/api/correcoes/manual",
            json={
                "calc_trib_id": dados_teste['calc_trib'].id,
                "info_cr_contrib_id": dados_teste['info_cr'].id,
                "evt_cont_proc_id": evt_cont_proc.id,
                "aplicar_multa": False
            }
        )
        
        # Buscar resumo
        response = test_client.get(
            f"/api/correcoes/processo/{evt_cont_proc.id}/resumo"
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Validar estrutura
        assert "quantidade" in data
        assert "total_principal" in data
        assert "total_juros" in data
        assert "total_multa" in data
        assert "total_geral" in data
        assert "percentual_medio_selic" in data
        assert "dias_medio_atraso" in data
        
        # Validar valores
        assert data["quantidade"] >= 1
        assert data["total_principal"] == 100.00
        assert data["total_juros"] > 0
    
    def test_06_recalcular_correcao(self, test_client, dados_teste):
        """Teste 6: Recalcular correção existente"""
        calc_trib = dados_teste['calc_trib']
        
        # Salvar correção inicial
        response1 = test_client.post(
            "/api/correcoes/manual",
            json={
                "calc_trib_id": calc_trib.id,
                "info_cr_contrib_id": dados_teste['info_cr'].id,
                "evt_cont_proc_id": dados_teste['evt_cont_proc'].id,
                "aplicar_multa": False
            }
        )
        assert response1.status_code == 201
        valor_inicial = response1.json()["vrCR_atualizado"]
        
        # Recalcular
        response2 = test_client.put(
            f"/api/correcoes/manual/{calc_trib.id}/recalcular",
            params={"aplicar_multa": False}
        )
        
        assert response2.status_code == 200
        valor_recalculado = response2.json()["vrCR_atualizado"]
        
        # Valores devem ser iguais (mesmos parâmetros)
        assert abs(valor_inicial - valor_recalculado) < 0.01
    
    def test_07_excluir_correcoes_processo(self, test_client, dados_teste):
        """Teste 7: Excluir todas as correções de um processo"""
        evt_cont_proc = dados_teste['evt_cont_proc']
        
        # Salvar correção
        test_client.post(
            "/api/correcoes/manual",
            json={
                "calc_trib_id": dados_teste['calc_trib'].id,
                "info_cr_contrib_id": dados_teste['info_cr'].id,
                "evt_cont_proc_id": evt_cont_proc.id,
                "aplicar_multa": False
            }
        )
        
        # Excluir
        response = test_client.delete(
            f"/api/correcoes/processo/{evt_cont_proc.id}"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["quantidade"] >= 1
    
    def test_08_validacao_valor_negativo(self, test_client):
        """Teste 8: Validação de valor negativo"""
        response = test_client.post(
            "/api/correcoes/manual/calcular",
            json={
                "valor_principal": -100.00,
                "data_competencia": "01/2023",
                "data_pagamento": "02/2026",
                "aplicar_multa": False
            }
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_09_correcao_nao_encontrada(self, test_client):
        """Teste 9: Buscar correção inexistente"""
        response = test_client.get("/api/correcoes/manual/99999")
        
        assert response.status_code == 404
        assert "não encontrada" in response.json()["detail"].lower()


class TestCorrecaoService:
    """Testes diretos do CorrecaoService"""
    
    def test_service_calcular_correcao(self, test_db, dados_teste):
        """Teste do método calcular_correcao_lancamento_manual"""
        service = CorrecaoService(test_db)
        
        resultado = service.calcular_correcao_lancamento_manual(
            calc_trib_id=dados_teste['calc_trib'].id,
            info_cr_contrib_id=dados_teste['info_cr'].id,
            evt_cont_proc_id=dados_teste['evt_cont_proc'].id,
            aplicar_multa=False
        )
        
        # Validar resultado
        assert resultado['principal'] == Decimal("100.00")
        assert resultado['juros'] > Decimal("0")
        assert resultado['total'] > Decimal("100.00")
        assert resultado['dias_atraso'] > 1000
    
    def test_service_salvar_correcao(self, test_db, dados_teste):
        """Teste do método salvar_correcao_lancamento_manual"""
        service = CorrecaoService(test_db)
        
        correcao = service.salvar_correcao_lancamento_manual(
            calc_trib_id=dados_teste['calc_trib'].id,
            info_cr_contrib_id=dados_teste['info_cr'].id,
            evt_cont_proc_id=dados_teste['evt_cont_proc'].id,
            aplicar_multa=False
        )
        
        # Validar que foi salvo
        assert correcao.id > 0
        assert correcao.vrCR_original == Decimal("100.00")
        assert correcao.valor_juros > Decimal("0")
    
    def test_service_nao_duplicar(self, test_db, dados_teste):
        """Teste que não duplica correção"""
        service = CorrecaoService(test_db)
        
        # Salvar primeira vez
        correcao1 = service.salvar_correcao_lancamento_manual(
            calc_trib_id=dados_teste['calc_trib'].id,
            info_cr_contrib_id=dados_teste['info_cr'].id,
            evt_cont_proc_id=dados_teste['evt_cont_proc'].id,
            aplicar_multa=False,
            forcar_recalculo=False
        )
        
        # Tentar salvar novamente
        correcao2 = service.salvar_correcao_lancamento_manual(
            calc_trib_id=dados_teste['calc_trib'].id,
            info_cr_contrib_id=dados_teste['info_cr'].id,
            evt_cont_proc_id=dados_teste['evt_cont_proc'].id,
            aplicar_multa=False,
            forcar_recalculo=False
        )
        
        # Deve retornar o mesmo registro
        assert correcao1.id == correcao2.id
