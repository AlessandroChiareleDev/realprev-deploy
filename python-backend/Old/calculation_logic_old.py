
import os
from sqlalchemy.orm import sessionmaker
from sqlalchemy import distinct
from decimal import Decimal, ROUND_HALF_UP

from . import models
from .database import SessionLocal, engine
from datetime import datetime
from sqlalchemy import distinct

# Import models
from .models import Cnae, Fpas, Gilrat, Fae, AjusteGilrat, CodReceitaINSS

# ... (código existente)

        # Get FAE (Fator Acidentário de Prevenção)
        # Assuming ide_empregador has a fae_id
        fae_data = db.query(models.Fae).filter(models.Fae.id == ide_empregador.fae_id).first()
        aliquota_fae = fae_data.aliquota if fae_data else Decimal("0.0000")

        # Get all periods for the worker from the InfoCRIRRFs table
        # Assuming perRef in InfoCRIRRFs corresponds to the periods
        periods_raw = db.query(distinct(models.InfoCRIRRF.perRef)).filter(models.InfoCRIRRF.ide_trab_id == ide_trab.id).all()
        
        # This will be a list of strings like "YYYY-MM"
        if not periods_raw:
            return {"message": "No periods found for this worker to calculate."}
        
        # Convert periods to datetime.date objects for comparison
        periods = [datetime.strptime(p[0], "%Y-%m").date() for p in periods_raw]

        # Extract unique years from periods
        years_to_calculate = {period.year for period in periods}

        percentual_gilrat_ajustado_por_ano = {}
        for year in years_to_calculate:
            ajuste_gilrat_data = db.query(models.AjusteGilrat).filter(
                models.AjusteGilrat.ano == year,
                models.AjusteGilrat.cpffuncionario == cleaned_cpf
            ).first()
            percentual_ajuste = ajuste_gilrat_data.percentual if ajuste_gilrat_data else Decimal('1.0000')
            gilrat_percentual_final = (percentual_ajuste * rat_original) + aliquota_fae
            percentual_gilrat_ajustado_por_ano[year] = gilrat_percentual_final.quantize(Decimal("0.000000"), rounding=ROUND_HALF_UP)
        
        # Get FPAS contributions
        # Assuming 'coop', 'op_port', 'se_pf', 'pj', 'agro' are attributes of IdeEmpregador
        # If not, these need to be passed as arguments to the function or retrieved differently.
        # For now, using hardcoded 'N' as in the old project's main.py if not available from ide_empregador
        coop = getattr(ide_empregador, 'coop', 'N')
        op_port = getattr(ide_empregador, 'op_port', 'N')
        se_pf = getattr(ide_empregador, 'se_pf', 'N')
        pj = getattr(ide_empregador, 'pj', 'N')
        agro = getattr(ide_empregador, 'agro', 'N')

        fpas_contribuicoes = db.query(models.Fpas).filter(
            models.Fpas.codfpas == cod_fpas,
            models.Fpas.coop == coop,
            models.Fpas.op_port == op_port,
            models.Fpas.se_pf == se_pf,
            models.Fpas.pj == pj,
            models.Fpas.agro == agro
        ).all()
        if not fpas_contribuicoes:
            raise ValueError(f"No FPAS contributions found for code {cod_fpas} with provided criteria.")

        # Mapeamento de contribuições para tpCR
        mapeamento_contribuicoes_tpcr = {
            'PREV. SOCIAL': 113851,
            'SALÁRIO- EDUCAÇÃO': 117051,
            'INCRA': 117651,
            'SENAI': 118151,
            'SESI': 118451,
            'SEBRAE': 120051,
            'SENAC': 119151,
            'SESC': 119651,
            'FUNDAEROV': 120951,
            'SEST': 121851,
            'SENAT': 122151,
            'SENAR': 121353,
            'SESCOOP': 122551
        }

        for period in periods:
            period_str = period.strftime("%Y-%m")
            
            info_crirrf_period = db.query(models.InfoCRIRRF).filter(
                models.InfoCRIRRF.ide_trab_id == ide_trab.id,
                models.InfoCRIRRF.perRef == period_str
            ).all()

            if not info_crirrf_period:
                continue

            vr_bc_cp_mensal = sum(i.vrCR for i in info_crirrf_period)
            vr_bc_cp_13 = sum(i.vrCR13 for i in info_crirrf_period)

            calc_trib = models.CalcTrib(
                perRef=period_str,
                vrBcCpMensal=vr_bc_cp_mensal,
                vrBcCp13=vr_bc_cp_13,
                ideTrab=ide_trab
            )
            db.add(calc_trib)
            db.flush() # Flush to get calc_trib.id

            total_base_calculo = vr_bc_cp_mensal + vr_bc_cp_13
            ano_periodo = period.year
            
            # GILRAT
            gilrat_percentual_final = percentual_gilrat_ajustado_por_ano.get(ano_periodo, Decimal("0.0000"))
            gilrat_valor = total_base_calculo * gilrat_percentual_final
            
            info_cr_contrib_gilrat = models.InfoCRContrib(
                tpCR=164651,  # Corresponds to CP GILRAT
                vrCR=gilrat_valor.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
                calcTrib=calc_trib
            )
            db.add(info_cr_contrib_gilrat)

            # Other contributions based on fpas_contribuicoes
            for contribuicao in fpas_contribuicoes:
                nome_contribuicao = contribuicao.tipo_contribuicao.strip().upper()
                percentual = contribuicao.percentual # Already Decimal
                percentual_decimal = percentual / Decimal('100')

                # Check for validity period if applicable
                # For now, assuming always valid as the 'current_period' logic in old file was complex
                # and would require more context on how current_period is derived.

                if nome_contribuicao in mapeamento_contribuicoes_tpcr:
                    tpcr_code = mapeamento_contribuicoes_tpcr[nome_contribuicao]
                    valor_calculado = total_base_calculo * percentual_decimal
                    
                    info_cr_contrib_other = models.InfoCRContrib(
                        tpCR=tpcr_code,
                        vrCR=valor_calculado.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
                        descrRec=contribuicao.cod_receita, # Using cod_receita as descrRec
                        calcTrib=calc_trib
                    )
                    db.add(info_cr_contrib_other)


        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()
