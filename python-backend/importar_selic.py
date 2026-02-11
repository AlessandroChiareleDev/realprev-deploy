"""
Script para importar taxas SELIC históricas do Banco Central do Brasil
Fonte: API do Sistema Gerenciador de Séries Temporais (SGS)
Série: 11 (Taxa SELIC)

Autor: Sistema eSocial
Data: 03/02/2026
"""

import requests
from datetime import datetime, date, timedelta
from decimal import Decimal
from sqlalchemy.orm import Session
from models import TaxaSelicHistorico
from database import SessionLocal, engine
import database


def importar_selic_bacen(
    data_inicio: str = "01/01/2010",
    data_fim: str = None,
    session: Session = None
) -> dict:
    """
    Importa taxas SELIC do Banco Central
    
    Args:
        data_inicio: Data inicial no formato DD/MM/YYYY
        data_fim: Data final (se None, usa data atual)
        session: Sessão SQLAlchemy (se None, cria nova)
    
    Returns:
        {
            "sucesso": int,      # Quantidade de registros importados
            "atualizados": int,  # Quantidade de registros atualizados
            "erros": int,        # Quantidade de erros
            "mensagens": list    # Mensagens de log
        }
    """
    API_URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.11/dados"
    
    # Se não informou data fim, usa hoje
    if not data_fim:
        data_fim = datetime.now().strftime("%d/%m/%Y")
    
    # Criar sessão se necessário
    fechar_session = False
    if not session:
        session = SessionLocal()
        fechar_session = True
    
    mensagens = []
    sucesso = 0
    atualizados = 0
    erros = 0
    
    try:
        # Calcular janelas de 10 anos (limite da API BACEN)
        dt_inicio = datetime.strptime(data_inicio, "%d/%m/%Y")
        dt_fim = datetime.strptime(data_fim, "%d/%m/%Y")
        
        janelas = []
        dt_atual = dt_inicio
        
        while dt_atual < dt_fim:
            dt_janela_fim = min(
                dt_atual.replace(year=dt_atual.year + 10),  # 10 anos
                dt_fim
            )
            janelas.append((
                dt_atual.strftime("%d/%m/%Y"),
                dt_janela_fim.strftime("%d/%m/%Y")
            ))
            dt_atual = dt_janela_fim + timedelta(days=1)
        
        mensagens.append(f"🔍 Buscando taxas SELIC em {len(janelas)} janela(s)...")
        
        todos_dados = []
        
        for inicio_janela, fim_janela in janelas:
            headers = {'Accept': 'application/json'}
            url_com_params = f"{API_URL}?dataInicial={inicio_janela}&dataFinal={fim_janela}"
            
            response = requests.get(url_com_params, headers=headers, timeout=30)
            response.raise_for_status()
            
            dados_janela = response.json()
            
            if isinstance(dados_janela, list):
                todos_dados.extend(dados_janela)
                mensagens.append(f"  ✅ {inicio_janela} a {fim_janela}: {len(dados_janela)} registros")
            else:
                mensagens.append(f"  ⚠️  Erro: {dados_janela.get('error', 'Formato inesperado')}")
        
        if not todos_dados:
            mensagens.append("⚠️  Nenhum dado retornado pela API BACEN")
            return {
                "sucesso": 0,
                "atualizados": 0,
                "erros": 0,
                "mensagens": mensagens
            }
        
        mensagens.append(f"✅ Total: {len(todos_dados)} registros diários da API BACEN")
        
        # Agregar por mês e calcular taxa mensal composta
        # Taxa SELIC vem diária, precisa acumular para obter taxa mensal
        dados_mensais = {}
        
        for item in todos_dados:
            try:
                data_str = item["data"]
                data_obj = datetime.strptime(data_str, "%d/%m/%Y").date()
                mes_ano = data_obj.replace(day=1)
                
                # Taxa diária em decimal (ex: 0.028333 = 0,028333%)
                taxa_diaria = Decimal(item["valor"]) / Decimal("100")
                
                # Adicionar à lista de taxas do mês
                if mes_ano not in dados_mensais:
                    dados_mensais[mes_ano] = []
                dados_mensais[mes_ano].append(taxa_diaria)
                
            except Exception as e:
                erros += 1
                mensagens.append(f"❌ Erro ao processar {item.get('data', '?')}: {str(e)}")
        
        mensagens.append(f"📊 Agregado em {len(dados_mensais)} meses distintos")
        
        # Calcular taxa mensal composta para cada mês
        for mes_ano, taxas_diarias in dados_mensais.items():
            try:
                # Calcular fator acumulado do mês (juros compostos diários)
                fator_mensal = Decimal("1.0")
                for taxa_dia in taxas_diarias:
                    fator_mensal *= (Decimal("1.0") + taxa_dia)
                
                # Taxa mensal = fator - 1
                taxa_mensal = fator_mensal - Decimal("1.0")
                # Taxa mensal = fator - 1
                taxa_mensal = fator_mensal - Decimal("1.0")
                
                # Verificar se já existe
                taxa_existente = session.query(TaxaSelicHistorico).filter(
                    TaxaSelicHistorico.mes_ano == mes_ano
                ).first()
                
                if taxa_existente:
                    # Atualizar se valor mudou
                    if taxa_existente.taxa_mensal != taxa_mensal:
                        taxa_existente.taxa_mensal = taxa_mensal
                        taxa_existente.atualizado_em = datetime.utcnow()
                        taxa_existente.fonte = "BACEN"
                        atualizados += 1
                else:
                    # Criar novo registro
                    nova_taxa = TaxaSelicHistorico(
                        mes_ano=mes_ano,
                        taxa_mensal=taxa_mensal,
                        fonte="BACEN",
                        atualizado_em=datetime.utcnow()
                    )
                    session.add(nova_taxa)
                    sucesso += 1
                
            except Exception as e:
                erros += 1
                mensagens.append(f"❌ Erro ao salvar {mes_ano}: {str(e)}")
        
        # Commit das mudanças
        session.commit()
        
        mensagens.append(f"✅ Importação concluída:")
        mensagens.append(f"   - Novos registros: {sucesso}")
        mensagens.append(f"   - Atualizados: {atualizados}")
        if erros > 0:
            mensagens.append(f"   - Erros: {erros}")
        
    except requests.RequestException as e:
        mensagens.append(f"❌ Erro ao conectar com API BACEN: {str(e)}")
        erros += 1
        session.rollback()
    
    except Exception as e:
        mensagens.append(f"❌ Erro inesperado: {str(e)}")
        erros += 1
        session.rollback()
    
    finally:
        if fechar_session:
            session.close()
    
    return {
        "sucesso": sucesso,
        "atualizados": atualizados,
        "erros": erros,
        "mensagens": mensagens
    }


def importar_taxa_manual(
    mes_ano: date,
    taxa_mensal: Decimal,
    taxa_anual: Decimal = None,
    observacao: str = None,
    session: Session = None
) -> bool:
    """
    Importa taxa SELIC manualmente (fallback quando API falha)
    
    Args:
        mes_ano: Data do mês (primeiro dia)
        taxa_mensal: Taxa mensal em % (ex: 1.0083)
        taxa_anual: Taxa anual em % (opcional)
        observacao: Observação sobre a taxa
        session: Sessão SQLAlchemy
    
    Returns:
        True se sucesso, False se erro
    """
    fechar_session = False
    if not session:
        session = SessionLocal()
        fechar_session = True
    
    try:
        # Normalizar para primeiro dia do mês
        mes_ano = mes_ano.replace(day=1)
        
        # Verificar se já existe
        taxa_existente = session.query(TaxaSelicHistorico).filter(
            TaxaSelicHistorico.mes_ano == mes_ano
        ).first()
        
        if taxa_existente:
            # Atualizar
            taxa_existente.taxa_mensal = taxa_mensal
            if taxa_anual:
                taxa_existente.taxa_anual = taxa_anual
            taxa_existente.fonte = "Manual"
            taxa_existente.observacao = observacao
            taxa_existente.atualizado_em = datetime.utcnow()
        else:
            # Criar novo
            nova_taxa = TaxaSelicHistorico(
                mes_ano=mes_ano,
                taxa_mensal=taxa_mensal,
                taxa_anual=taxa_anual,
                fonte="Manual",
                observacao=observacao,
                atualizado_em=datetime.utcnow()
            )
            session.add(nova_taxa)
        
        session.commit()
        return True
    
    except Exception as e:
        print(f"❌ Erro ao importar taxa manual: {str(e)}")
        session.rollback()
        return False
    
    finally:
        if fechar_session:
            session.close()


def verificar_gaps_selic(
    data_inicio: date = None,
    data_fim: date = None,
    session: Session = None
) -> list:
    """
    Verifica meses sem taxa SELIC cadastrada (gaps)
    
    Args:
        data_inicio: Data inicial (se None, usa 2010-01-01)
        data_fim: Data final (se None, usa hoje)
        session: Sessão SQLAlchemy
    
    Returns:
        Lista de meses faltantes [(ano, mes), ...]
    """
    if not data_inicio:
        data_inicio = date(2010, 1, 1)
    
    if not data_fim:
        data_fim = date.today()
    
    fechar_session = False
    if not session:
        session = SessionLocal()
        fechar_session = True
    
    gaps = []
    
    try:
        mes_atual = data_inicio.replace(day=1)
        mes_final = data_fim.replace(day=1)
        
        while mes_atual <= mes_final:
            # Verificar se existe taxa para este mês
            taxa = session.query(TaxaSelicHistorico).filter(
                TaxaSelicHistorico.mes_ano == mes_atual
            ).first()
            
            if not taxa:
                gaps.append((mes_atual.year, mes_atual.month))
            
            # Avançar para próximo mês
            if mes_atual.month == 12:
                mes_atual = mes_atual.replace(year=mes_atual.year + 1, month=1)
            else:
                mes_atual = mes_atual.replace(month=mes_atual.month + 1)
        
    finally:
        if fechar_session:
            session.close()
    
    return gaps


def exibir_taxas_selic(
    ano: int = None,
    limit: int = 12,
    session: Session = None
) -> None:
    """
    Exibe taxas SELIC cadastradas
    
    Args:
        ano: Ano específico (se None, exibe últimas N taxas)
        limit: Quantidade de taxas a exibir
        session: Sessão SQLAlchemy
    """
    fechar_session = False
    if not session:
        session = SessionLocal()
        fechar_session = True
    
    try:
        query = session.query(TaxaSelicHistorico)
        
        if ano:
            query = query.filter(
                TaxaSelicHistorico.mes_ano >= date(ano, 1, 1),
                TaxaSelicHistorico.mes_ano < date(ano + 1, 1, 1)
            )
        
        taxas = query.order_by(TaxaSelicHistorico.mes_ano.desc()).limit(limit).all()
        
        if not taxas:
            print("❌ Nenhuma taxa SELIC cadastrada")
            return
        
        print("\n📊 TAXAS SELIC CADASTRADAS\n")
        print(f"{'Mês/Ano':<12} {'Taxa Mensal':<15} {'Fonte':<10} {'Atualizado':<20}")
        print("-" * 60)
        
        for taxa in taxas:
            mes_ano_str = taxa.mes_ano.strftime("%m/%Y")
            taxa_str = f"{taxa.taxa_mensal:.6f}%"
            atualizado_str = taxa.atualizado_em.strftime("%d/%m/%Y %H:%M")
            
            print(f"{mes_ano_str:<12} {taxa_str:<15} {taxa.fonte:<10} {atualizado_str:<20}")
        
        print("\n")
    
    finally:
        if fechar_session:
            session.close()


if __name__ == "__main__":
    """
    Executar script standalone para popular tabela SELIC
    """
    print("=" * 70)
    print("🏦 IMPORTADOR DE TAXAS SELIC - BANCO CENTRAL DO BRASIL")
    print("=" * 70)
    print()
    
    # Criar tabelas se não existirem
    print("📋 Criando tabelas...")
    database.Base.metadata.create_all(bind=engine)
    print("✅ Tabelas criadas/verificadas\n")
    
    # Importar taxas
    resultado = importar_selic_bacen(
        data_inicio="01/01/2010",
        data_fim=None  # Até hoje
    )
    
    # Exibir mensagens
    for msg in resultado["mensagens"]:
        print(msg)
    
    print()
    
    # Verificar gaps
    print("🔍 Verificando meses sem taxa cadastrada...")
    gaps = verificar_gaps_selic()
    
    if gaps:
        print(f"⚠️  Encontrados {len(gaps)} meses sem taxa SELIC:")
        for ano, mes in gaps[:10]:  # Mostrar primeiros 10
            print(f"   - {mes:02d}/{ano}")
        if len(gaps) > 10:
            print(f"   ... e mais {len(gaps) - 10} meses")
    else:
        print("✅ Todos os meses possuem taxa SELIC cadastrada")
    
    print()
    
    # Exibir últimas taxas
    print("📊 Últimas 12 taxas SELIC importadas:")
    print()
    exibir_taxas_selic(limit=12)
    
    print("=" * 70)
    print("✅ Importação concluída!")
    print("=" * 70)
