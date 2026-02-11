"""
Serviço de Correção Monetária (SELIC + Multa)

Responsável por:
- Calcular correções de lançamentos manuais
- Salvar correções no banco
- Buscar correções existentes
- Recalcular quando necessário
"""

from datetime import datetime, date
from decimal import Decimal
from typing import Optional, Dict, List
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from models import (
    CalcTrib, InfoCRContrib, EvtContProc, LancManuCorrec,
    IdeTrab
)
from calculo_correcao import calcular_dctfweb, validar_dados_calculo


class CorrecaoService:
    """
    Service para gerenciar correções monetárias (SELIC + Multa)
    """
    
    def __init__(self, session: Session):
        """
        Args:
            session: Sessão SQLAlchemy
        """
        self.session = session
    
    def calcular_correcao_lancamento_manual(
        self,
        calc_trib_id: int,
        info_cr_contrib_id: int,
        evt_cont_proc_id: int,
        aplicar_multa: bool = False
    ) -> Dict:
        """
        Calcula correção para um lançamento manual
        
        Args:
            calc_trib_id: ID do CalcTrib
            info_cr_contrib_id: ID do InfoCRContrib
            evt_cont_proc_id: ID do EvtContProc
            aplicar_multa: Se True, aplica multa no total
            
        Returns:
            Dict com resultado do cálculo e dados relacionados
            
        Raises:
            ValueError: Se dados inválidos ou faltantes
            SQLAlchemyError: Erro de banco de dados
        """
        # Buscar entidades relacionadas
        calc_trib = self.session.query(CalcTrib).filter(
            CalcTrib.id == calc_trib_id
        ).first()
        
        if not calc_trib:
            raise ValueError(f"CalcTrib {calc_trib_id} não encontrado")
        
        info_cr = self.session.query(InfoCRContrib).filter(
            InfoCRContrib.id == info_cr_contrib_id
        ).first()
        
        if not info_cr:
            raise ValueError(f"InfoCRContrib {info_cr_contrib_id} não encontrado")
        
        evt_cont_proc = self.session.query(EvtContProc).filter(
            EvtContProc.id == evt_cont_proc_id
        ).first()
        
        if not evt_cont_proc:
            raise ValueError(f"EvtContProc {evt_cont_proc_id} não encontrado")
        
        # Extrair dados para cálculo
        valor_principal = info_cr.vrCR
        
        # Converter perRef (string MM/YYYY) para date
        per_ref = calc_trib.perRef
        if isinstance(per_ref, str):
            mes, ano = per_ref.split('/')
            data_competencia = date(int(ano), int(mes), 1)
        else:
            data_competencia = per_ref
        
        # Converter perApurPgto (string MM/YYYY) para date
        per_apurpgto = evt_cont_proc.perApurPgto
        if isinstance(per_apurpgto, str):
            mes, ano = per_apurpgto.split('/')
            data_pagamento = date(int(ano), int(mes), 20)  # Dia 20 do mês
        else:
            data_pagamento = per_apurpgto
        
        # Validar dados antes de calcular
        valido, mensagem_erro = validar_dados_calculo(
            valor_principal,
            data_competencia,
            data_pagamento
        )
        
        if not valido:
            raise ValueError(f"Dados inválidos para cálculo: {mensagem_erro}")
        
        # Calcular correção
        resultado = calcular_dctfweb(
            valor_principal=valor_principal,
            data_competencia=data_competencia,
            data_pagamento=data_pagamento,
            session=self.session,
            aplicar_multa=aplicar_multa
        )
        
        # Adicionar IDs relacionados ao resultado
        resultado.update({
            'calc_trib_id': calc_trib_id,
            'info_cr_contrib_id': info_cr_contrib_id,
            'evt_cont_proc_id': evt_cont_proc_id,
            'data_competencia': data_competencia,
            'data_pagamento': data_pagamento
        })
        
        return resultado
    
    def salvar_correcao_lancamento_manual(
        self,
        calc_trib_id: int,
        info_cr_contrib_id: int,
        evt_cont_proc_id: int,
        aplicar_multa: bool = False,
        forcar_recalculo: bool = False
    ) -> LancManuCorrec:
        """
        Calcula e salva correção no banco de dados
        
        Args:
            calc_trib_id: ID do CalcTrib
            info_cr_contrib_id: ID do InfoCRContrib
            evt_cont_proc_id: ID do EvtContProc
            aplicar_multa: Se True, aplica multa no total
            forcar_recalculo: Se True, recalcula mesmo que já exista
            
        Returns:
            LancManuCorrec: Registro de correção salvo
            
        Raises:
            ValueError: Se dados inválidos
            SQLAlchemyError: Erro ao salvar
        """
        # Verificar se já existe correção
        correcao_existente = self.session.query(LancManuCorrec).filter(
            LancManuCorrec.calc_trib_id == calc_trib_id,
            LancManuCorrec.info_cr_contrib_id == info_cr_contrib_id
        ).first()
        
        if correcao_existente and not forcar_recalculo:
            # Retornar existente sem recalcular
            return correcao_existente
        
        # Calcular correção
        resultado = self.calcular_correcao_lancamento_manual(
            calc_trib_id=calc_trib_id,
            info_cr_contrib_id=info_cr_contrib_id,
            evt_cont_proc_id=evt_cont_proc_id,
            aplicar_multa=aplicar_multa
        )
        
        # Criar ou atualizar registro
        if correcao_existente:
            # Atualizar existente
            correcao_existente.perRef = resultado['data_competencia'].strftime('%m/%Y')
            correcao_existente.perApurPgto = resultado['data_pagamento'].strftime('%m/%Y')
            correcao_existente.vrCR = resultado['principal']
            correcao_existente.percentual_selic = resultado['percentual_selic']
            correcao_existente.dias_atraso = resultado['dias_atraso']
            correcao_existente.multa_percentual = resultado['multa_percentual']
            correcao_existente.vrCR_atualizado = resultado['total']
            correcao_existente.valor_juros = resultado['juros']
            correcao_existente.valor_multa = resultado['multa']
            correcao_existente.calculado_em = datetime.now()
            
            correcao = correcao_existente
        else:
            # Criar novo
            correcao = LancManuCorrec(
                calc_trib_id=calc_trib_id,
                info_cr_contrib_id=info_cr_contrib_id,
                evt_cont_proc_id=evt_cont_proc_id,
                perRef=resultado['data_competencia'].strftime('%m/%Y'),
                perApurPgto=resultado['data_pagamento'].strftime('%m/%Y'),
                vrCR_original=resultado['principal'],
                vencimento_original=resultado['vencimento_original'],
                percentual_selic=resultado['percentual_selic'],
                dias_atraso=resultado['dias_atraso'],
                multa_percentual=resultado['multa_percentual'],
                vrCR_atualizado=resultado['total'],
                valor_juros=resultado['juros'],
                valor_multa=resultado['multa'],
                calculado_em=datetime.now()
            )
            self.session.add(correcao)
        
        # Commit
        try:
            self.session.commit()
            self.session.refresh(correcao)
            return correcao
        except SQLAlchemyError as e:
            self.session.rollback()
            raise SQLAlchemyError(f"Erro ao salvar correção: {str(e)}")
    
    def buscar_correcao_lancamento_manual(
        self,
        calc_trib_id: int
    ) -> Optional[LancManuCorrec]:
        """
        Busca correção existente por CalcTrib ID
        
        Args:
            calc_trib_id: ID do CalcTrib
            
        Returns:
            LancManuCorrec ou None se não encontrado
        """
        return self.session.query(LancManuCorrec).filter(
            LancManuCorrec.calc_trib_id == calc_trib_id
        ).first()
    
    def listar_correcoes_por_processo(
        self,
        evt_cont_proc_id: int
    ) -> List[LancManuCorrec]:
        """
        Lista todas as correções de um processo
        
        Args:
            evt_cont_proc_id: ID do EvtContProc
            
        Returns:
            Lista de correções
        """
        return self.session.query(LancManuCorrec).filter(
            LancManuCorrec.evt_cont_proc_id == evt_cont_proc_id
        ).all()
    
    def excluir_correcoes_processo(
        self,
        evt_cont_proc_id: int
    ) -> int:
        """
        Exclui todas as correções de um processo
        
        Args:
            evt_cont_proc_id: ID do EvtContProc
            
        Returns:
            Quantidade de registros excluídos
        """
        try:
            qtd = self.session.query(LancManuCorrec).filter(
                LancManuCorrec.evt_cont_proc_id == evt_cont_proc_id
            ).delete()
            
            self.session.commit()
            return qtd
        except SQLAlchemyError as e:
            self.session.rollback()
            raise SQLAlchemyError(f"Erro ao excluir correções: {str(e)}")
    
    def recalcular_todas_correcoes_processo(
        self,
        evt_cont_proc_id: int,
        aplicar_multa: bool = False
    ) -> int:
        """
        Recalcula todas as correções de um processo
        
        Útil quando a data de pagamento é alterada
        
        Args:
            evt_cont_proc_id: ID do EvtContProc
            aplicar_multa: Se True, aplica multa
            
        Returns:
            Quantidade de correções recalculadas
        """
        correcoes = self.listar_correcoes_por_processo(evt_cont_proc_id)
        
        recalculadas = 0
        for correcao in correcoes:
            try:
                self.salvar_correcao_lancamento_manual(
                    calc_trib_id=correcao.calc_trib_id,
                    info_cr_contrib_id=correcao.info_cr_contrib_id,
                    evt_cont_proc_id=correcao.evt_cont_proc_id,
                    aplicar_multa=aplicar_multa,
                    forcar_recalculo=True
                )
                recalculadas += 1
            except Exception as e:
                # Log erro mas continua processando
                print(f"Erro ao recalcular correção {correcao.id}: {str(e)}")
        
        return recalculadas
    
    def obter_resumo_correcoes_processo(
        self,
        evt_cont_proc_id: int
    ) -> Dict:
        """
        Retorna resumo das correções de um processo
        
        Args:
            evt_cont_proc_id: ID do EvtContProc
            
        Returns:
            Dict com totalizadores
        """
        correcoes = self.listar_correcoes_por_processo(evt_cont_proc_id)
        
        if not correcoes:
            return {
                'quantidade': 0,
                'total_principal': Decimal('0.00'),
                'total_juros': Decimal('0.00'),
                'total_multa': Decimal('0.00'),
                'total_geral': Decimal('0.00'),
                'percentual_medio_selic': 0.0,
                'dias_medio_atraso': 0
            }
        
        total_principal = sum(c.vrCR_original for c in correcoes)
        total_juros = sum(c.valor_juros for c in correcoes)
        total_multa = sum(c.valor_multa for c in correcoes)
        total_geral = sum(c.vrCR_atualizado for c in correcoes)
        
        percentual_medio = sum(c.percentual_selic for c in correcoes) / len(correcoes)
        dias_medio = sum(c.dias_atraso for c in correcoes) // len(correcoes)
        
        return {
            'quantidade': len(correcoes),
            'total_principal': total_principal,
            'total_juros': total_juros,
            'total_multa': total_multa,
            'total_geral': total_geral,
            'percentual_medio_selic': float(percentual_medio),
            'dias_medio_atraso': dias_medio
        }
