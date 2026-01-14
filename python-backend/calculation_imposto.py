import os
import logging
import calendar
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy import distinct
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, date
from typing import Optional
import sqlite3

from . import models
from database import SessionLocal, engine

 #--- Initial Setup ---

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

from database import SessionLocal
import models

def calcular_parcelas(valor_total) -> list:
    valor_total = float(valor_total)
    if valor_total <= 0:
        return [0.0] * 7

    primeira = round(valor_total * 0.30, 2)
    restantes = round((valor_total - primeira) / 6, 2)

    parcelas = [primeira] + [restantes] * 5
    ultima = round(valor_total - sum(parcelas), 2)
    parcelas.append(ultima)

    return parcelas

def calcular_parcelas_judicial(valor_total, num_parcelas: int) -> list:
    """
    Calcula parcelas judiciais dividindo o valor total igualmente.    
    """
    valor_total = float(valor_total)
    if valor_total <= 0 or num_parcelas <= 0:
        return [0.0] * num_parcelas

    valor_parcela = round(valor_total / num_parcelas, 2)
    parcelas = [valor_parcela] * (num_parcelas - 1)
    
    # A última parcela é a diferença para fechar o valor total
    ultima = round(valor_total - sum(parcelas), 2)
    parcelas.append(ultima)

    return parcelas

# --- Uso prático ---
db = SessionLocal()

# Defina o id do registro que você quer calcular
id_registro = 6 # Seleção do registro existente no frontend
tipo_parcelamento =  "art916"  # ou "judicial" --> Incluir a opção existente no frontend
num_parcelas_judicial = 12 # número de parcelas para judicial --> Incluir a opção existente no frontend

registro = db.query(models.InfoIR).filter(models.InfoIR.info_crirrf_id == id_registro).first()

evt_cont_proc = db.query(models.EvtContProc).filter(models.EvtContProc.ide_evento_id == id_registro).first()
per_apur_pgto = evt_cont_proc.perApurPgto if evt_cont_proc else None

if registro:
    if tipo_parcelamento == "judicial":
        parcelas_rend_trib = calcular_parcelas_judicial(registro.vrRendTrib, num_parcelas_judicial)
        parcelas_rend_trib13 = calcular_parcelas_judicial(registro.vrRendTrib13, num_parcelas_judicial)
        parcelas_rend_molegrave = calcular_parcelas_judicial(registro.vrRendMoleGrave, num_parcelas_judicial)
        parcelas_rend_molegrave13 = calcular_parcelas_judicial(registro.vrRendMoleGrave13, num_parcelas_judicial)
        parcelas_rend_isen65 = calcular_parcelas_judicial(registro.vrRendIsen65, num_parcelas_judicial)
        parcelas_rend_isen65Dec = calcular_parcelas_judicial(registro.vrRendIsen65Dec, num_parcelas_judicial)
        parcelas_rend_jurosMora = calcular_parcelas_judicial(registro.vrJurosMora, num_parcelas_judicial)
        parcelas_rend_jurosMora13 = calcular_parcelas_judicial(registro.vrJurosMora13, num_parcelas_judicial)
        parcelas_rend_rendIsenNTrib = calcular_parcelas_judicial(registro.vlrRendIsenNTrib, num_parcelas_judicial)
        parcelas_rend_prevOficial = calcular_parcelas_judicial(registro.vrPrevOficial, num_parcelas_judicial)
        parcelas_rend_prevOficial13 = calcular_parcelas_judicial(registro.vrPrevOficial13, num_parcelas_judicial)
    else: # parcelamento art. 916 CPC
        parcelas_rend_trib = calcular_parcelas(registro.vrRendTrib)
        parcelas_rend_trib13 = calcular_parcelas(registro.vrRendTrib13)
        parcelas_rend_molegrave = calcular_parcelas(registro.vrRendMoleGrave)
        parcelas_rend_molegrave13 = calcular_parcelas(registro.vrRendMoleGrave13)
        parcelas_rend_isen65 = calcular_parcelas(registro.vrRendIsen65)
        parcelas_rend_isen65Dec = calcular_parcelas(registro.vrRendIsen65Dec)
        parcelas_rend_jurosMora = calcular_parcelas(registro.vrJurosMora)
        parcelas_rend_jurosMora13 = calcular_parcelas(registro.vrJurosMora13)
        parcelas_rend_rendIsenNTrib = calcular_parcelas(registro.vlrRendIsenNTrib)
        parcelas_rend_prevOficial = calcular_parcelas(registro.vrPrevOficial)
        parcelas_rend_prevOficial13 = calcular_parcelas(registro.vrPrevOficial13)
    
    dados_destino = []
    num_parcelas = max(
        len(parcelas_rend_trib), 
        len(parcelas_rend_trib13), 
        len(parcelas_rend_molegrave),
        len(parcelas_rend_molegrave13),
        len(parcelas_rend_isen65),
        len(parcelas_rend_isen65Dec),
        len(parcelas_rend_jurosMora),
        len(parcelas_rend_jurosMora13),
        len(parcelas_rend_rendIsenNTrib),
        len(parcelas_rend_prevOficial),
        len(parcelas_rend_prevOficial13))
    for i in range(num_parcelas):
        valor_isen_ntrib = parcelas_rend_rendIsenNTrib[i] if i < len(parcelas_rend_rendIsenNTrib) else 0.0
        dados_destino.append({
            "id": registro.id,
            "nroparc": i+1,
            "per_apur_pgto": per_apur_pgto,   # Relacionamento com a tabela EvtContProc
            "vrRendTrib": parcelas_rend_trib[i] if i < len(parcelas_rend_trib) else 0.0,
            "vrRendTrib13": parcelas_rend_trib13[i] if i < len(parcelas_rend_trib13) else 0.0,
            "vrRendMoleGrave": parcelas_rend_molegrave[i] if i < len(parcelas_rend_molegrave) else 0.0,
            "vrRendMoleGrave13": parcelas_rend_molegrave13[i] if i < len(parcelas_rend_molegrave13) else 0.0,
            "vrRendIsen65": parcelas_rend_isen65[i] if i < len(parcelas_rend_isen65) else 0.0,
            "vrRendIsen65Dec": parcelas_rend_isen65Dec[i] if i < len(parcelas_rend_isen65Dec) else 0.0,
            "vrRendJurosMora": parcelas_rend_jurosMora[i] if i < len(parcelas_rend_jurosMora) else 0.0,
            "vrRendJurosMora13": parcelas_rend_jurosMora13[i] if i < len(parcelas_rend_jurosMora13) else 0.0,
            "vrRendIsenNTrib": parcelas_rend_rendIsenNTrib[i] if i < len(parcelas_rend_rendIsenNTrib) else 0.0,
            "descRendimentoIsenNTrib": registro.descRedimentolsenNTrib if registro.vlrRendIsenNTrib > 0 else None,
            "vrRendPrevOficial": parcelas_rend_prevOficial[i] if i < len(parcelas_rend_prevOficial) else 0.0,
            "vrRendPrevOficial13": parcelas_rend_prevOficial13[i] if i < len(parcelas_rend_prevOficial13) else 0.0,                
        })
    for linha in dados_destino:
        print(linha)
else:
    print(f"Nenhum registro encontrado com id={id_registro}")

# InfoCRIRFS
registro_crirfs = db.query(models.InfoCRIRRF).filter(models.InfoCRIRRF.id == id_registro).first()
if registro_crirfs:
    if tipo_parcelamento == "judicial":
        parcelas_vrCR = calcular_parcelas_judicial(registro_crirfs.vrCR, num_parcelas_judicial)
        parcelas_vrCR13 = calcular_parcelas_judicial(registro_crirfs.vrCR13, num_parcelas_judicial)
    else:
        parcelas_vrCR = calcular_parcelas(registro_crirfs.vrCR)
        parcelas_vrCR13 = calcular_parcelas(registro_crirfs.vrCR13)

    dados_destino_crirfs = []
    num_parcelas = max(len(parcelas_vrCR), len(parcelas_vrCR13))
    for i in range(num_parcelas):
        dados_destino_crirfs.append({
            "id": registro_crirfs.id,
            "nroparc": i+1,
            "per_apur_pgto": per_apur_pgto,
            "tpCR": registro_crirfs.tpCR,
            "vrCR": parcelas_vrCR[i] if i < len(parcelas_vrCR) else 0.0,
            "vrCR13": parcelas_vrCR13[i] if i < len(parcelas_vrCR13) else 0.0,
        })
    for linha in dados_destino_crirfs:
        print(linha)
else:
    print(f"Nenhum registro InfoCRIRFS encontrado com ide_trab_id={id_registro}")

db.close()


