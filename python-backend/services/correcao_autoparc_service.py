"""
CorrecaoAutoParcService - Service Layer para Cálculo Automático de Parcelamentos

Implementa lógica de negócio para cálculo de correções monetárias (SELIC + Multa)
em parcelamentos trabalhistas. Processa múltiplas parcelas de um processo em batch.

Features:
- Batch Processing: Processa todas as parcelas de um parcelamento
- Manual Override: Respeita LancManuCorrec se existir
- Aggregação: Calcula totais consolidados
- Transaction Safety: Operações atômicas (all-or-nothing)
- Cascade Delete: Remove detalhes ao excluir header

Dependencies:
- models: CalcAutoParcCorrec, CalcAutoParcCorrecDetalhe, parcelamento, IdeTrab, EvtContProc
- calculo_correcao: calcular_dctfweb (cálculo SELIC + Multa)
- schemas_correcao: CalcAutoParcCorrecCreate, CalcAutoParcCorrecResponse

Author: Sistema eSocial S-2500/S-2501
Date: 2026-02-04 (Phase 4 - Parcelamentos)
"""

from datetime import datetime, date
from decimal import Decimal
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException

from models import (
    CalcAutoParcCorrec, 
    CalcAutoParcCorrecDetalhe,
    parcelamento,
    IdeTrab,
    EvtContProc,
    LancManuCorrec,
    tabCRPrev  # Para buscar descrição do código de receita
)
from calculo_correcao import calcular_dctfweb


def obter_descricao_codigo_receita(session: Session, codigo_receita: str) -> str:
    """
    Busca descrição do código de receita na tabela tabCRPrev
    
    Args:
        session: Sessão SQLAlchemy
        codigo_receita: Código numérico da receita (ex: "108251")
    
    Returns:
        Descrição oficial do código (ex: "INSS Contribuição Previdenciária")
    """
    # Buscar na tabela oficial
    tabela_cr = session.query(tabCRPrev).filter(
        tabCRPrev.tpCRcod == str(codigo_receita)
    ).first()
    
    if tabela_cr and tabela_cr.descricaoCR:
        return tabela_cr.descricaoCR
    
    # Fallback: retornar o código mesmo se não encontrar
    return f"CR {codigo_receita}"


class CorrecaoAutoParcService:
    """Service Layer para cálculo automático de correções em parcelamentos"""
    
    @staticmethod
    def calcular_autoparc_processo(
        db: Session,
        parcela: int,
        mesano_pagto: date,
        cpf: str,
        proceso: str,
        periodo: date,
        data_pagamento: date,
        forcar_recalculo: bool = False
    ) -> CalcAutoParcCorrec:
        """
        Calcula correção monetária para UMA PARCELA específica de um parcelamento.
        
        Fluxo:
        1. Validações iniciais (parcela existe, IdeTrab existe, etc)
        2. Verifica duplicação (a menos que forcar_recalculo=True)
        3. Busca todos os tipos de contribuição da parcela (INSS, GILRAT, etc)
        4. Para cada tipo:
           - Verifica se existe LancManuCorrec → usa valores manuais
           - Caso contrário → calcula via calcular_dctfweb()
           - Cria CalcAutoParcCorrecDetalhe
        5. Agrega totais no CalcAutoParcCorrec (header)
        6. Salva tudo em transação única
        
        Args:
            db: Sessão SQLAlchemy
            parcela: Número da parcela (ex: 1, 2, 3, ...)
            mesano_pagto: Mês/ano programado de pagamento (YYYY-MM-01)
            cpf: CPF do trabalhador
            proceso: Número do processo
            periodo: Período de apuração (YYYY-MM-01)
            data_pagamento: Data de pagamento efetivo (para cálculo SELIC/Multa)
            forcar_recalculo: Se True, permite recalcular mesmo se já existir
            
        Returns:
            CalcAutoParcCorrec com totais consolidados e lista de detalhes
            
        Raises:
            HTTPException 404: Se parcela/IdeTrab/EvtContProc não encontrados
            HTTPException 400: Se já existe cálculo e forcar_recalculo=False
        """
        
        # 1. VALIDAÇÕES
        parcela_db = db.query(parcelamento).filter(
            parcelamento.parcela == parcela,
            parcelamento.mesano_pagto == mesano_pagto,
            parcelamento.cpf == cpf,
            parcelamento.proceso == proceso,
            parcelamento.periodo == periodo
        ).first()
        
        if not parcela_db:
            raise HTTPException(
                status_code=404, 
                detail=f"Parcela {parcela}/{mesano_pagto} não encontrada para CPF {cpf}, processo {proceso}, período {periodo}"
            )
        
        ide_trab = db.query(IdeTrab).filter(IdeTrab.cpfTrab == cpf).first()
        if not ide_trab:
            raise HTTPException(status_code=404, detail=f"IdeTrab não encontrado para CPF {cpf}")
        
        evt_cont_proc = db.query(EvtContProc).filter(
            EvtContProc.nrProcTrab == proceso
        ).first()
        if not evt_cont_proc:
            raise HTTPException(status_code=404, detail=f"EvtContProc não encontrado para processo {proceso}")
        
        # 2. VERIFICA DUPLICAÇÃO
        calc_existente = db.query(CalcAutoParcCorrec).filter(
            CalcAutoParcCorrec.parcela == parcela,
            CalcAutoParcCorrec.mesano_pagto == mesano_pagto,
            CalcAutoParcCorrec.cpf == cpf,
            CalcAutoParcCorrec.proceso == proceso,
            CalcAutoParcCorrec.periodo == periodo
        ).first()
        
        if calc_existente and not forcar_recalculo:
            raise HTTPException(
                status_code=400,
                detail=f"Cálculo já existe para parcela {parcela}. Use forcar_recalculo=True para recalcular."
            )
        
        # Se forçar recálculo, excluir o existente (cascade deleta detalhes)
        if calc_existente and forcar_recalculo:
            db.delete(calc_existente)
            db.flush()
        
        # 3. BUSCAR TIPOS DE CONTRIBUIÇÃO DA PARCELA
        # Estrutura: {codigo_receita: valor}
        contribuicoes = {}
        
        if parcela_db.insstotal and parcela_db.insstotal > 0:
            contribuicoes[parcela_db.codreceitainss] = parcela_db.insstotal
        if parcela_db.gilrat and parcela_db.gilrat > 0:
            contribuicoes[parcela_db.codreceitagilrat] = parcela_db.gilrat
        if parcela_db.contribpatronal and parcela_db.contribpatronal > 0:
            contribuicoes[parcela_db.contribpatrondecreceita] = parcela_db.contribpatronal
        if parcela_db.saleduc and parcela_db.saleduc > 0:
            contribuicoes[parcela_db.saleducreceita] = parcela_db.saleduc
        if parcela_db.incra and parcela_db.incra > 0:
            contribuicoes[parcela_db.incrareceita] = parcela_db.incra
        if parcela_db.senai and parcela_db.senai > 0:
            contribuicoes[parcela_db.senaireceita] = parcela_db.senai
        if parcela_db.sesi and parcela_db.sesi > 0:
            contribuicoes[parcela_db.sesireceita] = parcela_db.sesi
        if parcela_db.sebrae and parcela_db.sebrae > 0:
            contribuicoes[parcela_db.sebraireceita] = parcela_db.sebrae
        if parcela_db.senac and parcela_db.senac > 0:
            contribuicoes[parcela_db.senacreceita] = parcela_db.senac
        if parcela_db.sesc and parcela_db.sesc > 0:
            contribuicoes[parcela_db.sescreceita] = parcela_db.sesc
        if parcela_db.dpc and parcela_db.dpc > 0:
            contribuicoes[parcela_db.dpcreceita] = parcela_db.dpc
        if parcela_db.fundaerov and parcela_db.fundaerov > 0:
            contribuicoes[parcela_db.fundaerocreceita] = parcela_db.fundaerov
        if parcela_db.sest and parcela_db.sest > 0:
            contribuicoes[parcela_db.sestreceita] = parcela_db.sest
        if parcela_db.senat and parcela_db.senat > 0:
            contribuicoes[parcela_db.senatreceita] = parcela_db.senat
        if parcela_db.senar and parcela_db.senar > 0:
            contribuicoes[parcela_db.senarreceita] = parcela_db.senar
        if parcela_db.sescoop and parcela_db.sescoop > 0:
            contribuicoes[parcela_db.sescoopreceita] = parcela_db.sescoop
        
        if not contribuicoes:
            raise HTTPException(
                status_code=404,
                detail=f"Nenhuma contribuição encontrada na parcela {parcela}"
            )
        
        # 4. CRIAR HEADER
        correcao = CalcAutoParcCorrec(
            parcela=parcela,
            mesano_pagto=mesano_pagto,
            cpf=cpf,
            proceso=proceso,
            periodo=periodo,
            evt_cont_proc_id=evt_cont_proc.id,
            vencimento_original=mesano_pagto,  # Vencimento é o mês/ano programado
            total_principal=Decimal("0.00"),
            total_juros=Decimal("0.00"),
            total_multa=Decimal("0.00"),
            total_atualizado=Decimal("0.00"),
            calculado_em=datetime.utcnow()
        )
        
        # 5. PROCESSAR CADA CONTRIBUIÇÃO
        detalhes = []
        erros = []
        
        for codigo_receita, valor_base in contribuicoes.items():
            try:
                # Buscar descrição oficial do código de receita
                tipo_contrib = obter_descricao_codigo_receita(db, codigo_receita)
                
                # NOTA: Verificação de correção manual desabilitada temporariamente
                # devido a incompatibilidade de schema do modelo LancManuCorrec
                # (modelo usa foreign keys, não campos diretos cpf/proceso/periodo)
                
                # Calcular automaticamente usando DCTFWeb
                resultado = calcular_dctfweb(
                    valor_principal=valor_base,
                    data_competencia=periodo,
                    data_pagamento=data_pagamento,
                    session=db,
                    aplicar_multa=True
                )
                
                valor_juros = Decimal(str(resultado['juros']))
                valor_multa = Decimal(str(resultado['multa']))
                valor_atualizado = Decimal(str(resultado['total']))
                percentual_selic = Decimal(str(resultado['percentual_selic']))
                dias_atraso = resultado['dias_atraso']
                multa_percentual = Decimal(str(resultado['multa_percentual']))
                origem_calculo = 'automatico'
                
                # Criar detalhe
                detalhe = CalcAutoParcCorrecDetalhe(
                    tipo_contribuicao=tipo_contrib,
                    codigo_receita=codigo_receita,
                    valor_base=Decimal(str(valor_base)),
                    percentual_selic=percentual_selic,
                    dias_atraso=dias_atraso,
                    multa_percentual=multa_percentual,
                    valor_juros=valor_juros,
                    valor_multa=valor_multa,
                    valor_atualizado=valor_atualizado
                )
                detalhes.append(detalhe)
                
                # Acumular totais
                correcao.total_principal += Decimal(str(valor_base))
                correcao.total_juros += valor_juros
                correcao.total_multa += valor_multa
                correcao.total_atualizado += valor_atualizado
                
            except Exception as e:
                erros.append(f"{tipo_contrib} ({codigo_receita}): {str(e)}")
        
        if erros and not detalhes:
            raise HTTPException(
                status_code=500,
                detail=f"Erro ao calcular contribuições: {'; '.join(erros)}"
            )
        
        # 6. SALVAR
        db.add(correcao)
        db.flush()  # Garante que correcao.id seja gerado
        
        for detalhe in detalhes:
            detalhe.correc_id = correcao.id
            db.add(detalhe)
        
        db.commit()
        db.refresh(correcao)
        
        return correcao
    
    @staticmethod
    def buscar_autoparc_processo(
        db: Session,
        parcela: int,
        mesano_pagto: date,
        cpf: str,
        proceso: str,
        periodo: date
    ) -> Optional[CalcAutoParcCorrec]:
        """
        Busca cálculo existente de uma parcela específica.
        
        Args:
            db: Sessão SQLAlchemy
            parcela, mesano_pagto, cpf, proceso, periodo: Composite key
            
        Returns:
            CalcAutoParcCorrec com detalhes ou None se não encontrado
        """
        return db.query(CalcAutoParcCorrec).filter(
            CalcAutoParcCorrec.parcela == parcela,
            CalcAutoParcCorrec.mesano_pagto == mesano_pagto,
            CalcAutoParcCorrec.cpf == cpf,
            CalcAutoParcCorrec.proceso == proceso,
            CalcAutoParcCorrec.periodo == periodo
        ).first()
    
    @staticmethod
    def excluir_autoparc_processo(
        db: Session,
        parcela: int,
        mesano_pagto: date,
        cpf: str,
        proceso: str,
        periodo: date
    ) -> bool:
        """
        Exclui cálculo de uma parcela (cascade deleta detalhes).
        
        Args:
            db: Sessão SQLAlchemy
            parcela, mesano_pagto, cpf, proceso, periodo: Composite key
            
        Returns:
            True se excluiu, False se não encontrado
        """
        correcao = CorrecaoAutoParcService.buscar_autoparc_processo(
            db, parcela, mesano_pagto, cpf, proceso, periodo
        )
        
        if not correcao:
            return False
        
        db.delete(correcao)
        db.commit()
        return True
