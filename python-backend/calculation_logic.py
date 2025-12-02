import os
import logging
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy import distinct
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime

from . import models
from .database import SessionLocal, engine

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def calculate_and_store(cpf: str, db: Session):
    """
    Calculates and stores the tributary contributions for a given CPF.
    This function will read the necessary data, perform calculations,
    and save the results into the ResultCalc table.
    """
    logging.info(f"Starting calculation for CPF: {cpf}")
    cleaned_cpf = "".join(filter(str.isdigit, cpf))
    if not cleaned_cpf:
        logging.error("Invalid CPF provided.")
        raise ValueError("Invalid CPF provided")

    try:
        logging.info(f"Querying for worker (IdeTrab) with CPF: {cleaned_cpf}")
        ide_trab = db.query(models.IdeTrab).filter(models.IdeTrab.cpfTrab == cleaned_cpf).first()
        if not ide_trab:
            logging.error(f"No worker found with CPF {cleaned_cpf}")
            raise ValueError(f"No worker found with CPF {cleaned_cpf}")
        logging.info("Worker found.")

        evt_cont_proc = ide_trab.evtContProc
        if not evt_cont_proc:
            logging.error(f"No process event found for worker with CPF {cleaned_cpf}")
            raise ValueError(f"No process event found for worker with CPF {cleaned_cpf}")
        logging.info("Process event found.")

        ide_empregador = evt_cont_proc.ideEmpregador
        if not ide_empregador:
            logging.error(f"No employer found for worker with CPF {cleaned_cpf}")
            raise ValueError(f"No employer found for worker with CPF {cleaned_cpf}")
        logging.info(f"Employer found. CNAE code: {ide_empregador.codCNAE}")
        
        ide_proc = evt_cont_proc.ideProc
        if not ide_proc:
            logging.error(f"No process found for worker with CPF {cleaned_cpf}")
            raise ValueError(f"No process found for worker with CPF {cleaned_cpf}")
        logging.info("Process found.")

        # Get CNAE and FPAS data
        cleaned_cnae = "".join(filter(str.isdigit, ide_empregador.codCNAE))
        logging.info(f"Querying for CNAE data with cleaned code: {cleaned_cnae}")
        cnae_data = db.query(models.Cnae).filter(models.Cnae.codcnae == cleaned_cnae).first()
        if not cnae_data:
            logging.error(f"CNAE data not found for code {cleaned_cnae}")
            raise ValueError(f"CNAE data not found for code {cleaned_cnae}")
        logging.info("CNAE data found.")
        
        cod_fpas = cnae_data.codfpas
        rat_original = cnae_data.rat

        # Get FAE
        logging.info(f"Querying for FAE with id: {ide_empregador.fae_id}")
        fae_data = db.query(models.Fae).filter(models.Fae.id == ide_empregador.fae_id).first()
        aliquota_fae = fae_data.aliquota if fae_data else Decimal("0.0000")
        logging.info(f"FAE aliquota: {aliquota_fae}")

        # Get all periods for the worker
        logging.info("Querying for calculation periods.")
        periods_raw = db.query(distinct(models.CalcTrib.perRef)).filter(models.CalcTrib.ide_trab_id == ide_trab.id).all()
        if not periods_raw:
            logging.warning("No periods found for this worker to calculate.")
            return
        logging.info(f"Found {len(periods_raw)} periods to calculate.")

        periods = [datetime.strptime(p[0], "%m/%Y").date() for p in periods_raw]
        years_to_calculate = {period.year for period in periods}

        percentual_gilrat_ajustado_por_ano = {}
        for year in years_to_calculate:
            ajuste_gilrat_data = db.query(models.AjusteGilrat).filter(
                models.AjusteGilrat.ano == year,
                models.AjusteGilrat.cpffuncionario == cleaned_cpf
            ).first()
            percentual_ajuste = ajuste_gilrat_data.percentual if ajuste_gilrat_data else Decimal('1.0000')
            gilrat_percentual_final = (percentual_ajuste * rat_original)
            percentual_gilrat_ajustado_por_ano[year] = gilrat_percentual_final.quantize(Decimal("0.000000"), rounding=ROUND_HALF_UP)
        
        # Get FPAS contributions
        logging.info(f"Querying for FPAS contributions with code: {cod_fpas}")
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
            logging.error(f"No FPAS contributions found for code {cod_fpas} with provided criteria.")
            raise ValueError(f"No FPAS contributions found for code {cod_fpas} with provided criteria.")
        logging.info(f"Found {len(fpas_contribuicoes)} FPAS contributions.")
        
        # Delete existing calculation results for this CPF and process to avoid duplicates
        logging.info(f"Deleting existing calculation results for CPF {cleaned_cpf} and process {ide_proc.nrProc}")
        db.query(models.ResultCalc).filter(
            models.ResultCalc.cpf == cleaned_cpf,
            models.ResultCalc.proceso == ide_proc.nrProc
        ).delete(synchronize_session=False)

        for period in periods:
            period_str = period.strftime("%Y-%m")            
            logging.info(f"Calculating for period: {period_str}")
            
            calc_trib_period = db.query(models.CalcTrib).filter(
                models.CalcTrib.ide_trab_id == ide_trab.id,
                models.CalcTrib.perRef == period_str
            ).first()

            if not calc_trib_period:
                logging.warning(f"No CalcTrib found for period {period_str}. Skipping.")
                continue

            vr_bc_cp_mensal = calc_trib_period.vrBcCpMensal or Decimal("0.00")
            vr_bc_cp_13 = calc_trib_period.vrBcCp13 or Decimal("0.00")
            
            # Get INSS contribution for the period
            info_cr_contrib_inss = db.query(models.InfoCRContrib).filter(
                models.InfoCRContrib.calc_trib_id == calc_trib_period.id,
                models.InfoCRContrib.tpCR == 108201 # Assuming 108201 is for INSS
            ).first()
            inss_valor = info_cr_contrib_inss.vrCR if info_cr_contrib_inss else Decimal("0.00")
            cod_receita_inss = info_cr_contrib_inss.descrRec if info_cr_contrib_inss else ''

            # Initialize ResultCalc with base values
            result = models.ResultCalc(
                cpf=cleaned_cpf,
                proceso=ide_proc.nrProc,
                periodo=datetime.strptime(f"{period_str}-01", "%Y-%m-%d").date(),
                basecal=vr_bc_cp_mensal,
                basecaldec=vr_bc_cp_13,
                insscal=inss_valor, # Assuming insscal is the monthly value. Needs clarification.
                inssdec=Decimal("0.00"), # Needs clarification on how to calculate 13th salary INSS
                insstotal=inss_valor, # Sum of monthly and 13th, for now just monthly
                codreceitainss=cod_receita_inss
            )

            # GILRAT calculation
            ano_periodo = period.year
            gilrat_percentual_final = percentual_gilrat_ajustado_por_ano.get(ano_periodo, Decimal("0.0000"))
            gilrat_valor = (vr_bc_cp_mensal * gilrat_percentual_final) + (vr_bc_cp_13 * gilrat_percentual_final)
            result.gilrat = gilrat_percentual_final

            gilrat_tpcr = 113851 # Sample from old logic, might need adjustment
            gilrat_info = db.query(models.InfoCRContrib).filter(
                models.InfoCRContrib.calc_trib_id == calc_trib_period.id,
                models.InfoCRContrib.tpCR == gilrat_tpcr
            ).first()
            result.codreceitagilrat = gilrat_info.descrRec if gilrat_info else ''
            
            # Other contributions
            for contribuicao in fpas_contribuicoes:
                percentual = contribuicao.percentual / Decimal('100')
                valor_calculado = (vr_bc_cp_mensal * percentual) + (vr_bc_cp_13 * percentual)
                
                # Mapping contribution type to ResultCalc field
                mapping = {
                    'Contribuição Patronal': 'contribpatronal',
                    'Salário-Educação': 'saleduc',
                    'INCRA': 'incra',
                    'SENAI': 'senai',
                    'SESI': 'sesi',
                    'SEBRAE': 'sebrae',
                    'SENAC': 'senac',
                    'SESC': 'sesc',
                    'DPC': 'dpc',
                    'Fundaerov': 'fundaerov',
                    'SEST': 'sest',
                    'SENAT': 'senat',
                    'SENAR': 'senar',
                    'SESCOOP': 'sescoop'
                }
                
                receita_mapping = {
                    'Contribuição Patronal': 'contribpatrondecreceita',
                    'Salário-Educação': 'saleducreceita',
                    'INCRA': 'incrareceita',
                    'SENAI': 'senaireceita',
                    'SESI': 'sesireceita',
                    'SEBRAE': 'sebraireceita',
                    'SENAC': 'senacreceita',
                    'SESC': 'sescreceita',
                    'DPC': 'dpcreceita',
                    'Fundaerov': 'fundaerocreceita',
                    'SEST': 'sestreceita',
                    'SENAT': 'senatreceita',
                    'SENAR': 'senarreceita',
                    'SESCOOP': 'sescoopreceita'
                }

                field_name = mapping.get(contribuicao.tipo_contribuicao.strip())
                receita_field_name = receita_mapping.get(contribuicao.tipo_contribuicao.strip())

                if field_name:
                    setattr(result, field_name, percentual)
                if receita_field_name:
                    setattr(result, receita_field_name, contribuicao.cod_receita)

            db.add(result)
            logging.info(f"Finished calculation for period: {period_str}")

        db.commit()
        logging.info(f"Calculation completed and stored for CPF {cleaned_cpf}")

    except Exception as e:
        db.rollback()
        logging.error(f"An error occurred during calculation for CPF {cleaned_cpf}: {e}")
        raise e

def run_calculation_for_cpf(cpf: str):
    db = next(get_db())
    calculate_and_store(cpf, db)

if __name__ == '__main__':
    # Example of how to run the calculation directly for testing
    # Replace '83833447915' with a valid CPF from your database
    run_calculation_for_cpf('83833447915')