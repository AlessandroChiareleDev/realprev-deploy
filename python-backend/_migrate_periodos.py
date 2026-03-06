"""
Migração: Popular s2500_ide_estab, s2500_ide_periodo, s2500_remuneracao
a partir do form_data JSON dos drafts existentes.

Contexto: Essas 3 tabelas não existiam no banco até o servidor reiniciar.
O _sync_s2500_draft_to_tables() criava registros nas 5 tabelas existentes
mas falhava silenciosamente para as 3 faltantes. Agora as tabelas existem
mas estão vazias.
"""
import sqlite3
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "s2501.db")

print("=" * 60)
print("MIGRAÇÃO: Popular tabelas normalizadas faltantes")
print("=" * 60)

conn = sqlite3.connect(DB_PATH)
c = conn.cursor()

# Verificar estado atual
for t in ["s2500_ide_estab", "s2500_ide_periodo", "s2500_remuneracao"]:
    c.execute(f"SELECT COUNT(*) FROM [{t}]")
    print(f"  {t} ANTES: {c.fetchone()[0]} registros")

# Buscar info_contr IDs para cada draft
c.execute("SELECT id, draft_id FROM s2500_info_contr ORDER BY draft_id")
contr_map = {row[1]: row[0] for row in c.fetchall()}  # draft_id -> info_contr_id
print(f"\n  info_contr_map: {contr_map}")

# Buscar drafts com form_data
c.execute("SELECT id, form_data FROM s2500_drafts WHERE form_data IS NOT NULL ORDER BY id")
drafts = c.fetchall()

total_estab = 0
total_periodo = 0
total_remun = 0

for draft_id, form_data_str in drafts:
    if not form_data_str:
        continue
    
    fd = json.loads(form_data_str)
    info_contr = fd.get("infoContr", {})
    if not info_contr:
        continue
    
    info_contr_id = contr_map.get(draft_id)
    if not info_contr_id:
        print(f"  ⚠️ Draft {draft_id}: sem info_contr_id no mapa")
        continue
    
    # ideEstab
    ide_estab = info_contr.get("ideEstab", {})
    info_vlr = ide_estab.get("infoVlr", {}) or {}
    ide_empregador = fd.get("ideEmpregador", {})
    
    if ide_estab:
        estab_nr_insc = (ide_estab.get("nrInsc") or "").replace(".", "").replace("/", "").replace("-", "")
        if not estab_nr_insc:
            estab_nr_insc = (ide_empregador.get("nrInsc") or "").replace(".", "").replace("/", "").replace("-", "")
        
        estab_tp_insc = ide_estab.get("tpInsc") or ide_empregador.get("tpInsc")
        if estab_tp_insc == "2":
            estab_tp_insc = "3"
            if len(estab_nr_insc) == 11:
                estab_nr_insc = estab_nr_insc[:9] + "00000"
        
        abono_data = info_vlr.get("abono", [])
        
        c.execute("""
            INSERT INTO s2500_ide_estab (info_contr_id, tpInsc, nrInsc, compIni, compFim, indReperc, indenSD, indenAbono, abono)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            info_contr_id,
            estab_tp_insc,
            estab_nr_insc,
            info_vlr.get("compIni"),
            info_vlr.get("compFim"),
            info_vlr.get("indReperc"),
            info_vlr.get("indenSD"),
            info_vlr.get("indenAbono"),
            json.dumps(abono_data) if abono_data else None,
        ))
        total_estab += 1
    
    # idePeriodo
    periodos = info_vlr.get("idePeriodo", []) or []
    for per in periodos:
        if not per:
            continue
        base_calc = per.get("baseCalculo", {}) or {}
        info_fgts = per.get("infoFGTS", {}) or {}
        base_mud = per.get("baseMudCateg", {}) or {}
        
        # grauExp handling
        info_ag_nocivo = base_calc.get("infoAgNocivo")
        grau_exp = None
        if info_ag_nocivo:
            if isinstance(info_ag_nocivo, dict):
                grau_exp = str(info_ag_nocivo.get("grauExp", "")) or None
            else:
                grau_exp = str(info_ag_nocivo)
        
        c.execute("""
            INSERT INTO s2500_ide_periodo (draft_id, info_contr_id, perRef, vrBcCpMensal, vrInss, vrBcCp13, vrInss13, 
                infoAgNocivo, vrBcFGTSProcTrab, vrBcFGTSSefip, vrBcFGTSDecAnt, vrBcCPrev, infoInterm)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            draft_id,
            info_contr_id,
            per.get("perRef"),
            base_calc.get("vrBcCpMensal") or None,
            base_calc.get("vrInss") or None,
            base_calc.get("vrBcCp13") or None,
            base_calc.get("vrInss13") or None,
            grau_exp,
            info_fgts.get("vrBcFGTSProcTrab") if info_fgts else None,
            info_fgts.get("vrBcFGTSSefip") if info_fgts else None,
            info_fgts.get("vrBcFGTSDecAnt") if info_fgts else None,
            base_mud.get("vrBcCPrev") if base_mud else None,
            json.dumps(per.get("infoInterm") or []) if per.get("infoInterm") else None,
        ))
        total_periodo += 1
    
    # remuneracao
    info_compl = info_contr.get("infoCompl", {}) or {}
    remun_list = info_compl.get("remuneracao", []) or []
    for remun in remun_list:
        if not remun or not remun.get("dtRemun"):
            continue
        c.execute("""
            INSERT INTO s2500_remuneracao (info_contr_id, dtRemun, vrSalFx, undSalFixo, dscSalVar)
            VALUES (?, ?, ?, ?, ?)
        """, (
            info_contr_id,
            remun.get("dtRemun") or "",
            remun.get("vrSalFx") or "0",
            remun.get("undSalFixo") or "5",
            remun.get("dscSalVar") or None,
        ))
        total_remun += 1
    
    print(f"  Draft {draft_id}: {1 if ide_estab else 0} estab, {len(periodos)} periodos, {len(remun_list)} remun")

conn.commit()

# Verificar resultado
print(f"\n{'=' * 40}")
print(f"RESULTADO:")
for t in ["s2500_ide_estab", "s2500_ide_periodo", "s2500_remuneracao"]:
    c.execute(f"SELECT COUNT(*) FROM [{t}]")
    print(f"  {t} DEPOIS: {c.fetchone()[0]} registros")

print(f"\n  Total inserido: {total_estab} estab + {total_periodo} periodos + {total_remun} remun")

conn.close()
print("\n✅ Migração concluída!")
