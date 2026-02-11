"""
Testes de Integração - Cálculo Automático 100% (SELIC + Multa)

Testa o fluxo completo de processamento em lote:
1. Criar processo com múltiplos tributos
2. Calcular correções automaticamente
3. Validar totalizadores
4. Verificar detalhes
5. Recalcular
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
    TaxaSelicHistorico, CalcAuto100Correc, CalcAuto100CorrecDetalhe,
    LancManuCorrec
)
from services.correcao_auto100_service import CorrecaoAuto100Service


# Database de teste em arquivo temporário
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
def dados_teste_multiplos(test_db):
    """Cria dados de teste com MÚLTIPLOS tributos"""
    
    # 1. IdeEvento
    ide_evento = IdeEvento(indRetif=0)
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
        perApurPgto="09/2023",
        ide_evento_id=ide_evento.id,
        ide_proc_id=ide_proc.id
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
    
    # 6. Criar MÚLTIPLOS CalcTrib (simulando vários tributos)
    tributos = []
    
    for i in range(3):  # 3 tributos
        # CalcTrib
        calc_trib = CalcTrib(
            perRef=f"0{i+1}/2023",  # 01/2023, 02/2023, 03/2023
            vrBcCpMensal=Decimal(f"{1000 + i * 500}.00"),
            ide_trab_id=ide_trab.id
        )
        test_db.add(calc_trib)
        test_db.flush()
        
        # InfoCRContrib
        info_cr = InfoCRContrib(
            tpCR=109901,
            vrCR=Decimal(f"{100 + i * 50}.00"),  # R$ 100, R$ 150, R$ 200
            calc_trib_id=calc_trib.id
        )
        test_db.add(info_cr)
        test_db.flush()
        
        tributos.append({
            'calc_trib': calc_trib,
            'info_cr': info_cr
        })
    
    test_db.commit()
    
    return {
        'ide_evento': ide_evento,
        'ide_empregador': ide_empregador,
        'ide_proc': ide_proc,
        'evt_cont_proc': evt_cont_proc,
        'ide_trab': ide_trab,
        'tributos': tributos  # Lista de dicionários
    }


# ============================================================================
# TESTES DE API
# ============================================================================

class TestCorrecaoAuto100Integration:
    """Testes de integração para cálculo automático 100%"""
    
    def test_01_calcular_auto100_processo(self, test_client, dados_teste_multiplos):
        """Teste 1: Calcular correção automática para todos os tributos"""
        evt_cont_proc = dados_teste_multiplos['evt_cont_proc']
        
        response = test_client.post(
            "/api/correcoes/auto100",
            json={
                "evt_cont_proc_id": evt_cont_proc.id,
                "aplicar_multa": False,
                "forcar_recalculo": False
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        
        # Validar estrutura
        assert data["id"] > 0
        assert data["evt_cont_proc_id"] == evt_cont_proc.id
        assert data["total_tributos"] == 3  # 3 tributos criados
        
        # Validar totalizadores
        assert data["total_principal"] == 450.00  # 100 + 150 + 200
        assert data["total_juros"] > 0
        assert data["total_atualizado"] > 450.00
        
        # Validar detalhes
        assert len(data["detalhes"]) == 3
        
        # Verificar primeiro detalhe
        detalhe1 = data["detalhes"][0]
        assert detalhe1["vrCR_original"] == 100.00
        assert detalhe1["origem_calculo"] == "automatico"
        assert detalhe1["valor_juros"] > 0
    
    def test_02_buscar_auto100_existente(self, test_client, dados_teste_multiplos):
        """Teste 2: Buscar cálculo automático existente"""
        evt_cont_proc = dados_teste_multiplos['evt_cont_proc']
        
        # Primeiro criar
        test_client.post(
            "/api/correcoes/auto100",
            json={
                "evt_cont_proc_id": evt_cont_proc.id,
                "aplicar_multa": False
            }
        )
        
        # Depois buscar
        response = test_client.get(f"/api/correcoes/auto100/{evt_cont_proc.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["evt_cont_proc_id"] == evt_cont_proc.id
        assert data["total_tributos"] == 3
    
    def test_03_duplicacao_bloqueada(self, test_client, dados_teste_multiplos):
        """Teste 3: Não permite duplicar cálculo automático"""
        evt_cont_proc = dados_teste_multiplos['evt_cont_proc']
        
        # Primeiro cálculo
        response1 = test_client.post(
            "/api/correcoes/auto100",
            json={"evt_cont_proc_id": evt_cont_proc.id}
        )
        assert response1.status_code == 201
        
        # Tentar duplicar
        response2 = test_client.post(
            "/api/correcoes/auto100",
            json={
                "evt_cont_proc_id": evt_cont_proc.id,
                "forcar_recalculo": False
            }
        )
        
        assert response2.status_code == 400
        assert "já possui cálculo automático" in response2.json()["detail"]
    
    def test_04_forcar_recalculo(self, test_client, dados_teste_multiplos):
        """Teste 4: Forçar recálculo atualiza valores"""
        evt_cont_proc = dados_teste_multiplos['evt_cont_proc']
        
        # Primeiro cálculo
        response1 = test_client.post(
            "/api/correcoes/auto100",
            json={
                "evt_cont_proc_id": evt_cont_proc.id,
                "aplicar_multa": False
            }
        )
        assert response1.status_code == 201
        id_original = response1.json()["id"]
        
        # Forçar recálculo
        response2 = test_client.post(
            "/api/correcoes/auto100",
            json={
                "evt_cont_proc_id": evt_cont_proc.id,
                "aplicar_multa": True,  # Agora com multa
                "forcar_recalculo": True
            }
        )
        
        assert response2.status_code == 201
        data2 = response2.json()
        
        # Deve ser o mesmo registro (atualizado)
        assert data2["id"] == id_original
        assert data2["multa_aplicada"] == True
        assert data2["recalculado_em"] is not None
    
    def test_05_excluir_auto100(self, test_client, dados_teste_multiplos):
        """Teste 5: Excluir cálculo automático"""
        evt_cont_proc = dados_teste_multiplos['evt_cont_proc']
        
        # Criar
        test_client.post(
            "/api/correcoes/auto100",
            json={"evt_cont_proc_id": evt_cont_proc.id}
        )
        
        # Excluir
        response = test_client.delete(f"/api/correcoes/auto100/{evt_cont_proc.id}")
        
        assert response.status_code == 200
        assert "excluído com sucesso" in response.json()["message"]
        
        # Verificar que foi excluído
        response_busca = test_client.get(f"/api/correcoes/auto100/{evt_cont_proc.id}")
        assert response_busca.status_code == 404
    
    def test_06_processo_nao_encontrado(self, test_client):
        """Teste 6: Processo inexistente retorna 400"""
        response = test_client.post(
            "/api/correcoes/auto100",
            json={"evt_cont_proc_id": 99999}
        )
        
        assert response.status_code == 400
        assert "não encontrado" in response.json()["detail"]


# ============================================================================
# TESTES DE SERVICE
# ============================================================================

class TestCorrecaoAuto100Service:
    """Testes diretos do service (sem API)"""
    
    def test_service_calcula_multiplos_tributos(self, test_db, dados_teste_multiplos):
        """Teste: Service processa múltiplos tributos corretamente"""
        service = CorrecaoAuto100Service(test_db)
        evt_cont_proc = dados_teste_multiplos['evt_cont_proc']
        
        resultado = service.calcular_auto100_processo(
            evt_cont_proc_id=evt_cont_proc.id,
            aplicar_multa=False
        )
        
        # Validar header
        assert resultado.total_tributos == 3
        assert resultado.total_principal == Decimal("450.00")
        assert resultado.total_juros > 0
        assert resultado.total_atualizado > Decimal("450.00")
        
        # Validar detalhes
        test_db.refresh(resultado)
        assert len(resultado.detalhes) == 3
    
    def test_service_respeita_correcao_manual(self, test_db, dados_teste_multiplos):
        """Teste: Se tributo tem correção manual, usa esse valor"""
        service = CorrecaoAuto100Service(test_db)
        evt_cont_proc = dados_teste_multiplos['evt_cont_proc']
        
        # Criar correção manual para primeiro tributo
        primeiro_tributo = dados_teste_multiplos['tributos'][0]
        correcao_manual = LancManuCorrec(
            calc_trib_id=primeiro_tributo['calc_trib'].id,
            info_cr_contrib_id=primeiro_tributo['info_cr'].id,
            evt_cont_proc_id=evt_cont_proc.id,
            perRef="01/2023",
            perApurPgto="09/2023",
            vrCR_original=Decimal("100.00"),
            vencimento_original=date(2023, 2, 20),
            percentual_selic=Decimal("9.999999"),  # Valor manual customizado
            dias_atraso=200,
            multa_percentual=Decimal("0.00"),
            valor_juros=Decimal("50.00"),
            valor_multa=Decimal("0.00"),
            vrCR_atualizado=Decimal("150.00"),
            calculado_em=datetime.now()
        )
        test_db.add(correcao_manual)
        test_db.commit()
        
        # Calcular automático
        resultado = service.calcular_auto100_processo(
            evt_cont_proc_id=evt_cont_proc.id
        )
        
        # Verificar que usou a correção manual
        test_db.refresh(resultado)
        detalhe_manual = [d for d in resultado.detalhes if d.origem_calculo == 'manual'][0]
        
        assert detalhe_manual.percentual_selic == Decimal("9.999999")
        assert detalhe_manual.valor_juros == Decimal("50.00")
        assert detalhe_manual.vrCR_atualizado == Decimal("150.00")
    
    def test_service_processo_sem_tributos(self, test_db):
        """Teste: Processo sem tributos retorna erro"""
        service = CorrecaoAuto100Service(test_db)
        
        # Criar processo vazio
        ide_evento = IdeEvento(indRetif=0)
        test_db.add(ide_evento)
        test_db.flush()
        
        ide_proc = IdeProc(tpProc=1, nrProc="0000000-00.0000.0.00.0000")
        test_db.add(ide_proc)
        test_db.flush()
        
        evt_cont_proc = EvtContProc(
            perApurPgto="01/2023",
            ide_evento_id=ide_evento.id,
            ide_proc_id=ide_proc.id
        )
        test_db.add(evt_cont_proc)
        test_db.commit()
        
        # Tentar calcular
        with pytest.raises(ValueError, match="Nenhum IdeTrab encontrado"):
            service.calcular_auto100_processo(evt_cont_proc_id=evt_cont_proc.id)
