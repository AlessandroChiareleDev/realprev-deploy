"""
Service para Cálculo Automático 100% - Correção Monetária (SELIC + Multa)

Processa TODOS os CalcTrib de um processo de uma vez após S-2501.
"""

from typing import List, Optional, Dict
from datetime import datetime, date
from decimal import Decimal
from sqlalchemy.orm import Session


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


from sqlalchemy.exc import SQLAlchemyError

from models import (
    CalcTrib, InfoCRContrib, EvtContProc,
    CalcAuto100Correc, CalcAuto100CorrecDetalhe,
    LancManuCorrec,  # Para evitar duplicação
    IdeTrab,  # Para buscar CalcTrib através do processo
    tabCRPrev  # Para buscar descrição do código de receita
)
from calculo_correcao import calcular_dctfweb, validar_dados_calculo
from datetime import date


class CorrecaoAuto100Service:
    """Service para cálculo automático de correções (processamento em lote)"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def calcular_auto100_processo(
        self,
        evt_cont_proc_id: int,
        aplicar_multa: bool = False,
        forcar_recalculo: bool = False
    ) -> CalcAuto100Correc:
        """
        Calcula correção automática para TODOS os tributos de um processo
        
        Args:
            evt_cont_proc_id: ID do EvtContProc
            aplicar_multa: Se True, aplica multa no total de cada tributo
            forcar_recalculo: Se True, recalcula mesmo que já exista
            
        Returns:
            CalcAuto100Correc: Registro de cálculo automático com detalhes
            
        Raises:
            ValueError: Se processo não encontrado ou já calculado
            SQLAlchemyError: Erro ao salvar
        """
        # Verificar se processo existe
        evt_cont_proc = self.session.query(EvtContProc).filter(
            EvtContProc.id == evt_cont_proc_id
        ).first()
        
        if not evt_cont_proc:
            raise ValueError(f"EvtContProc {evt_cont_proc_id} não encontrado")
        
        # Verificar se já foi calculado
        calc_existente = self.session.query(CalcAuto100Correc).filter(
            CalcAuto100Correc.evt_cont_proc_id == evt_cont_proc_id
        ).first()
        
        if calc_existente and not forcar_recalculo:
            raise ValueError(
                f"Processo {evt_cont_proc_id} já possui cálculo automático. "
                f"Use forcar_recalculo=True para recalcular."
            )
        
        # Buscar todos IdeTrab do processo
        ide_trabs = self.session.query(IdeTrab).filter(
            IdeTrab.evt_cont_proc_id == evt_cont_proc_id
        ).all()
        
        if not ide_trabs:
            raise ValueError(f"Nenhum IdeTrab encontrado para o processo {evt_cont_proc_id}")
        
        # Buscar todos CalcTrib dos IdeTrab (ORDENADO CRONOLOGICAMENTE!)
        ide_trab_ids = [it.id for it in ide_trabs]
        
        # Subconsulta para converter MM/YYYY em YYYY-MM para ordenação correta
        from sqlalchemy import func, case
        
        calc_tribs = self.session.query(CalcTrib).filter(
            CalcTrib.ide_trab_id.in_(ide_trab_ids)
        ).order_by(
            # Converter "MM/YYYY" para "YYYY-MM" para ordenação cronológica
            # Exemplo: "12/2023" vira "2023-12", "01/2024" vira "2024-01"
            func.substr(CalcTrib.perRef, 4, 4) + '-' + func.substr(CalcTrib.perRef, 1, 2)
        ).all()
        
        if not calc_tribs:
            raise ValueError(f"Nenhum CalcTrib encontrado para o processo {evt_cont_proc_id}")
        
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"🔄 Iniciando cálculo Auto 100% para {len(calc_tribs)} CalcTrib")
        logger.info(f"📅 Período Apuração/Pgto: {evt_cont_proc.perApurPgto}")
        logger.info(f"⚙️ Aplicar Multa: {aplicar_multa}")
        
        # Processar cada CalcTrib e CADA InfoCRContrib separadamente
        detalhes = []
        total_principal = Decimal("0.00")
        total_juros = Decimal("0.00")
        total_multa = Decimal("0.00")
        total_atualizado = Decimal("0.00")
        
        erros_validacao = []
        
        for calc_trib in calc_tribs:
            # Buscar TODOS os InfoCRContrib associados (INSS, GILRAT, Terceiros, etc)
            info_crs = self.session.query(InfoCRContrib).filter(
                InfoCRContrib.calc_trib_id == calc_trib.id
            ).all()
            
            if not info_crs:
                erros_validacao.append(f"CalcTrib {calc_trib.id} sem InfoCRContrib")
                continue
            
            # Processar CADA tipo de contribuição SEPARADAMENTE (mantém códigos de receita distintos)
            for info_cr in info_crs:
                # Verificar se já tem correção manual (não recalcular)
                correcao_manual = self.session.query(LancManuCorrec).filter(
                    LancManuCorrec.calc_trib_id == calc_trib.id
                ).first()
                
                if correcao_manual:
                    # Usa valores da correção manual
                    detalhe = CalcAuto100CorrecDetalhe(
                        calc_trib_id=calc_trib.id,
                        info_cr_contrib_id=info_cr.id,
                        perRef=correcao_manual.perRef,
                        perApurPgto=correcao_manual.perApurPgto,
                        vrCR_original=correcao_manual.vrCR_original,
                        vencimento_original=correcao_manual.vencimento_original,
                        percentual_selic=correcao_manual.percentual_selic,
                        dias_atraso=correcao_manual.dias_atraso,
                        multa_percentual=correcao_manual.multa_percentual,
                        valor_juros=correcao_manual.valor_juros,
                        valor_multa=correcao_manual.valor_multa,
                        vrCR_atualizado=correcao_manual.vrCR_atualizado,
                        origem_calculo='manual'
                    )
                else:
                    # Calcular correção sobre CADA contribuição individualmente
                    try:
                        # Usar valor individual da contribuição
                        valor_principal = info_cr.vrCR
                        
                        # Converter perRef para date
                        per_ref = calc_trib.perRef
                        if isinstance(per_ref, str):
                            mes, ano = per_ref.split('/')
                            data_competencia = date(int(ano), int(mes), 1)
                        else:
                            data_competencia = per_ref
                        
                        # Converter perApurPgto para date
                        per_apurpgto = evt_cont_proc.perApurPgto
                        if isinstance(per_apurpgto, str):
                            mes, ano = per_apurpgto.split('/')
                            data_pagamento = date(int(ano), int(mes), 1)
                        else:
                            data_pagamento = per_apurpgto
                        
                        # Validar
                        valido, mensagem_erro = validar_dados_calculo(
                            valor_principal,
                            data_competencia,
                            data_pagamento
                        )
                        
                        if not valido:
                            erros_validacao.append(
                                f"CalcTrib {calc_trib.id}: {mensagem_erro}"
                            )
                            continue
                        
                        # Log de entrada
                        import logging
                        logger = logging.getLogger(__name__)
                        logger.info(f"📊 [CALC] Período {per_ref} - tpCR {info_cr.tpCR}")
                        logger.info(f"  💰 Valor Original: R$ {valor_principal}")
                        logger.info(f"  📅 Competência: {data_competencia.strftime('%d/%m/%Y')}")
                        logger.info(f"  💳 Pagamento: {data_pagamento.strftime('%d/%m/%Y')}")
                        
                        # Calcular
                        resultado = calcular_dctfweb(
                            valor_principal=valor_principal,
                            data_competencia=data_competencia,
                            data_pagamento=data_pagamento,
                            session=self.session,
                            aplicar_multa=aplicar_multa
                        )
                        
                        # Log do resultado
                        logger.info(f"  ✅ Resultado DCTFWeb:")
                        logger.info(f"     Principal: R$ {resultado['principal']}")
                        logger.info(f"     Juros SELIC: R$ {resultado['juros']} ({resultado['percentual_selic']}%)")
                        logger.info(f"     Multa: R$ {resultado['multa']} ({resultado['multa_percentual']}%)")
                        logger.info(f"     Total Atualizado: R$ {resultado['total']}")
                        logger.info(f"     Dias Atraso: {resultado['dias_atraso']}")
                        
                        # Criar detalhe individual por código de receita
                        detalhe = CalcAuto100CorrecDetalhe(
                            calc_trib_id=calc_trib.id,
                            info_cr_contrib_id=info_cr.id,
                            tipo_contribuicao=obter_descricao_codigo_receita(self.session, info_cr.tpCR),
                            codigo_receita=str(info_cr.tpCR),
                            valor_base=valor_principal,
                            perRef=data_competencia.strftime('%m/%Y'),
                            perApurPgto=data_pagamento.strftime('%m/%Y'),
                            vrCR_original=resultado['principal'],
                            vencimento_original=resultado['vencimento_original'],
                            percentual_selic=resultado['percentual_selic'],
                            dias_atraso=resultado['dias_atraso'],
                            multa_percentual=resultado['multa_percentual'],
                            valor_juros=resultado['juros'],
                            valor_multa=resultado['multa'],
                            vrCR_atualizado=resultado['total'],
                            origem_calculo='automatico'
                        )
                        
                        logger.info(f"  💾 Salvando no banco: vrCR_atualizado = R$ {detalhe.vrCR_atualizado}")
                        
                    except Exception as e:
                        erros_validacao.append(f"CalcTrib {calc_trib.id}: Erro ao calcular - {str(e)}")
                        continue
                
                # Acumular totais
                total_principal += detalhe.vrCR_original
                total_juros += detalhe.valor_juros
                total_multa += detalhe.valor_multa
                total_atualizado += detalhe.vrCR_atualizado
                
                # Adicionar detalhe à lista
                detalhes.append(detalhe)
        
        # Validar se conseguiu processar algo
        if not detalhes:
            raise ValueError(
                f"Nenhum tributo pôde ser processado. Erros: {'; '.join(erros_validacao)}"
            )
        
        # Criar ou atualizar registro principal
        if calc_existente:
            # Atualizar existente
            calc_existente.total_tributos = len(detalhes)
            calc_existente.total_principal = total_principal
            calc_existente.total_juros = total_juros
            calc_existente.total_multa = total_multa
            calc_existente.total_atualizado = total_atualizado
            calc_existente.multa_aplicada = aplicar_multa
            calc_existente.recalculado_em = datetime.now()
            calc_existente.observacoes = f"Recalculado automaticamente. Erros: {len(erros_validacao)}"
            
            # Deletar detalhes antigos
            self.session.query(CalcAuto100CorrecDetalhe).filter(
                CalcAuto100CorrecDetalhe.calc_auto100_correc_id == calc_existente.id
            ).delete()
            
            registro_principal = calc_existente
        else:
            # Criar novo
            # Extrair primeiro IdeTrab para pegar CPF
            primeiro_ide_trab = ide_trabs[0] if ide_trabs else None
            cpf_trab = primeiro_ide_trab.cpfTrab if primeiro_ide_trab else None
            
            # Extrair primeiro CalcTrib para pegar período
            primeiro_calc = calc_tribs[0] if calc_tribs else None
            periodo_ref = None
            if primeiro_calc and primeiro_calc.perRef:
                primeiro_periodo = primeiro_calc.perRef
                if isinstance(primeiro_periodo, str):
                    mes, ano = primeiro_periodo.split('/')
                    periodo_ref = date(int(ano), int(mes), 1)
                else:
                    periodo_ref = primeiro_periodo
            
            # Extrair data de vencimento do primeiro cálculo
            vencimento = detalhes[0].vencimento_original if detalhes else None
            
            registro_principal = CalcAuto100Correc(
                evt_cont_proc_id=evt_cont_proc_id,
                cpf=cpf_trab,
                proceso=evt_cont_proc.nrProcTrab,
                periodo=periodo_ref,
                perApurPgto=evt_cont_proc.perApurPgto,
                vencimento_original=vencimento,
                total_tributos=len(detalhes),
                total_principal=total_principal,
                total_juros=total_juros,
                total_multa=total_multa,
                total_atualizado=total_atualizado,
                multa_aplicada=aplicar_multa,
                calculado_em=datetime.now(),
                observacoes=f"Cálculo automático. Erros: {len(erros_validacao)}" if erros_validacao else "Cálculo automático completo"
            )
        
        logger.info(f"📊 RESUMO FINAL:")
        logger.info(f"   Total Tributos: {len(detalhes)}")
        logger.info(f"   Total Principal: R$ {total_principal}")
        logger.info(f"   Total Juros: R$ {total_juros}")
        logger.info(f"   Total Multa: R$ {total_multa}")
        logger.info(f"   Total Atualizado: R$ {total_atualizado}")
        logger.info(f"   Erros: {len(erros_validacao)}")
        
        # Associar detalhes ao registro principal via relacionamento
        # (SQLAlchemy gerencia o cascade automaticamente)
        registro_principal.detalhes = detalhes
        
        # Adicionar registro principal (detalhes via cascade)
        self.session.add(registro_principal)
        
        # Commit final
        try:
            self.session.commit()
            self.session.refresh(registro_principal)
            
            return registro_principal
            
        except SQLAlchemyError as e:
            self.session.rollback()
            raise SQLAlchemyError(f"Erro ao salvar cálculo automático: {str(e)}")
    
    def buscar_auto100_processo(
        self,
        evt_cont_proc_id: int
    ) -> Optional[CalcAuto100Correc]:
        """
        Busca cálculo automático existente
        
        Args:
            evt_cont_proc_id: ID do EvtContProc
            
        Returns:
            CalcAuto100Correc ou None
        """
        return self.session.query(CalcAuto100Correc).filter(
            CalcAuto100Correc.evt_cont_proc_id == evt_cont_proc_id
        ).first()
    
    def excluir_auto100_processo(
        self,
        evt_cont_proc_id: int
    ) -> bool:
        """
        Exclui cálculo automático (cascade deleta detalhes)
        
        Args:
            evt_cont_proc_id: ID do EvtContProc
            
        Returns:
            True se excluiu, False se não existia
        """
        registro = self.buscar_auto100_processo(evt_cont_proc_id)
        
        if not registro:
            return False
        
        try:
            self.session.delete(registro)
            self.session.commit()
            return True
        except SQLAlchemyError as e:
            self.session.rollback()
            raise SQLAlchemyError(f"Erro ao excluir cálculo automático: {str(e)}")
