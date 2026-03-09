"""
ETAPA 0 — Script de Testes Baseline do Sistema S-2500
=====================================================
Executa todos os endpoints do S-2500 e captura o comportamento atual
(ANTES de qualquer modificação) para comparação pós-refactor.

Resultados salvos em: _baseline_results.json
"""
import requests
import json
import time
import os
import sqlite3
from datetime import datetime

BASE_URL = "http://localhost:8001"
RESULTS = {
    "timestamp": datetime.now().isoformat(),
    "phase": "BEFORE_REFACTOR",
    "tests": {}
}

# ============ HELPERS ============
def login():
    """Tenta fazer login com credenciais conhecidas"""
    for user, pwd in [("Xande", "1234"), ("Lobo", "123456"), ("teste_s2500", "teste")]:
        try:
            r = requests.post(f"{BASE_URL}/token", data={"username": user, "password": pwd})
            if r.status_code == 200:
                token = r.json()["access_token"]
                print(f"✅ Login OK: {user}")
                return token
        except:
            pass
    print("❌ Não conseguiu fazer login")
    return None

def api_get(endpoint, token, params=None):
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(f"{BASE_URL}{endpoint}", headers=headers, params=params, timeout=10)
        return {"status": r.status_code, "body": r.json() if r.headers.get("content-type","").startswith("application/json") else r.text[:500], "ok": r.status_code < 400}
    except Exception as e:
        return {"status": 0, "body": str(e), "ok": False}

def api_post(endpoint, token, data=None):
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    try:
        r = requests.post(f"{BASE_URL}{endpoint}", headers=headers, json=data, timeout=10)
        return {"status": r.status_code, "body": r.json() if r.headers.get("content-type","").startswith("application/json") else r.text[:500], "ok": r.status_code < 400}
    except Exception as e:
        return {"status": 0, "body": str(e), "ok": False}

def api_delete(endpoint, token):
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.delete(f"{BASE_URL}{endpoint}", headers=headers, timeout=10)
        return {"status": r.status_code, "body": r.json() if r.headers.get("content-type","").startswith("application/json") else r.text[:500], "ok": r.status_code < 400}
    except Exception as e:
        return {"status": 0, "body": str(e), "ok": False}


# ============ DATABASE DIRECT TESTS ============
def test_database_state():
    """Captura estado direto do banco para comparação"""
    db_path = os.path.join(os.path.dirname(__file__), "s2501.db")
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    results = {}
    
    # Contagem de registros por tabela
    tables = [
        "s2500_ide_evento", "s2500_ide_empregador", "s2500_info_processo",
        "s2500_ide_trab", "s2500_info_contr", "s2500_ide_estab",
        "s2500_ide_periodo", "s2500_remuneracao", "s2500_worker_cache"
    ]
    
    for t in tables:
        try:
            c.execute(f"SELECT COUNT(*) FROM [{t}]")
            count = c.fetchone()[0]
            results[t] = {"exists": True, "count": count}
        except Exception as e:
            results[t] = {"exists": False, "error": str(e)}
    
    # Dados da tabela s2500_drafts
    try:
        c.execute("SELECT COUNT(*) FROM s2500_drafts")
        results["s2500_drafts"] = {"exists": True, "count": c.fetchone()[0]}
    except Exception as e:
        results["s2500_drafts"] = {"exists": False, "error": str(e)}
    
    # Dados normalizados detalhados
    try:
        c.execute("""
            SELECT t.processo_id, t.cpfTrab, t.nmTrab, 
                   p.nrProcTrab, p.origem,
                   e.tpInsc as emp_tpInsc, e.nrInsc as emp_nrInsc,
                   c.tpContr, c.indContr, c.codCateg, c.matricula
            FROM s2500_ide_trab t
            LEFT JOIN s2500_info_processo p ON p.processo_id = t.processo_id
            LEFT JOIN s2500_ide_empregador e ON e.processo_id = t.processo_id
            LEFT JOIN s2500_info_contr c ON c.processo_id = t.processo_id
            ORDER BY t.processo_id
        """)
        cols = [d[0] for d in c.description]
        rows = [dict(zip(cols, row)) for row in c.fetchall()]
        results["normalized_data"] = rows
    except Exception as e:
        results["normalized_data_error"] = str(e)
    
    # Integrity check
    try:
        c.execute("PRAGMA integrity_check")
        results["integrity"] = c.fetchone()[0]
    except Exception as e:
        results["integrity"] = f"ERROR: {e}"
    
    conn.close()
    return results


# ============ API TESTS ============
def run_api_tests(token):
    """Testa todos os endpoints S-2500 e registra resultados"""
    tests = {}
    
    # T01 - GET /api/s2500/drafts (lista todos)
    print("\n📋 T01: GET /api/s2500/drafts")
    r = api_get("/api/s2500/drafts", token)
    tests["T01_list_all_drafts"] = r
    print(f"  Status: {r['status']} | OK: {r['ok']}")
    if not r['ok']:
        print(f"  Error: {str(r['body'])[:200]}")
    
    # T02 - GET /api/s2500/drafts?company_id=3 (filtro por empresa)
    print("\n📋 T02: GET /api/s2500/drafts?company_id=3")
    r = api_get("/api/s2500/drafts", token, {"company_id": 3})
    tests["T02_list_by_company"] = r
    print(f"  Status: {r['status']} | OK: {r['ok']}")
    
    # T03 - GET /api/s2500/draft/1 (draft existente)
    print("\n📋 T03: GET /api/s2500/draft/1")
    r = api_get("/api/s2500/draft/1", token)
    tests["T03_get_draft_1"] = r
    print(f"  Status: {r['status']} | OK: {r['ok']}")
    if r['ok']:
        fd = r['body'].get('formData', {})
        print(f"  ideEvento keys: {list(fd.get('ideEvento', {}).keys())}")
        print(f"  ideTrab.cpfTrab: {fd.get('ideTrab', {}).get('cpfTrab', 'N/A')}")
        print(f"  infoContr.tpContr: {fd.get('infoContr', {}).get('tpContr', 'N/A')}")
    
    # T04 - GET /api/s2500/draft/999 (inexistente)
    print("\n📋 T04: GET /api/s2500/draft/999")
    r = api_get("/api/s2500/draft/999", token)
    tests["T04_get_draft_nonexistent"] = r
    print(f"  Status: {r['status']} | OK: {r['ok']}")
    
    # T05 - GET /api/s2500/draft/by-cpf/17610623873 (busca por CPF)
    print("\n📋 T05: GET /api/s2500/draft/by-cpf/17610623873")
    r = api_get("/api/s2500/draft/by-cpf/17610623873", token)
    tests["T05_get_by_cpf"] = r
    print(f"  Status: {r['status']} | OK: {r['ok']}")
    
    # T06 - POST /api/s2500/draft (criar novo)
    print("\n📋 T06: POST /api/s2500/draft (criar novo)")
    test_data = {
        "company_id": "999",
        "employee_id": "999",
        "formData": {
            "ideEvento": {"indRetif": "1", "tpAmb": "2", "procEmi": "1", "verProc": "1.0"},
            "ideEmpregador": {"tpInsc": "1", "nrInsc": "00000000000000"},
            "infoProcesso": {
                "origem": "1",
                "nrProcTrab": "9999999-99.9999.5.99.9999",
                "dadosCompl": {
                    "infoProcJud": {"dtSent": "2025-01-01", "ufVara": "SP", "codMunic": "3550308", "idVara": "0001"}
                }
            },
            "ideTrab": {"cpfTrab": "99999999999", "nmTrab": "TESTE BASELINE ETAPA0", "dtNascto": "1990-01-01"},
            "infoContr": {
                "tpContr": "1", "indContr": "N", "codCateg": "101",
                "infoCompl": {"codCBO": "123456", "remuneracao": [], "infoVinc": {"tpRegTrab": "1", "tpRegPrev": "1", "dtAdm": "2020-01-01"}},
                "ideEstab": {
                    "tpInsc": "1", "nrInsc": "00000000000000",
                    "infoVlr": {"compIni": "2020-01", "compFim": "2025-01", "indReperc": "1", "idePeriodo": [
                        {"perRef": "2024-01", "baseCalculo": {"vrBcCpMensal": "1500.00", "vrInss": "120.00"}}
                    ]}
                }
            },
            "infoBaseTrib": {"periodos": [{"perRef": "2024-01", "baseCalculo": {"vrBcCpMensal": "1500.00"}}]},
            "validacao": {"errors": [], "warnings": [], "isValid": True},
            "xmlGerado": ""
        },
        "status": "draft"
    }
    r = api_post("/api/s2500/draft", token, test_data)
    tests["T06_create_draft"] = r
    print(f"  Status: {r['status']} | OK: {r['ok']}")
    if r['ok']:
        created_id = r['body'].get('draft_id') or r['body'].get('id')
        print(f"  Draft ID criado: {created_id}")
        
        # T07 - Ler o que acabou de criar
        print(f"\n📋 T07: GET /api/s2500/draft/{created_id} (ler o que criou)")
        r2 = api_get(f"/api/s2500/draft/{created_id}", token)
        tests["T07_read_created"] = r2
        print(f"  Status: {r2['status']} | OK: {r2['ok']}")
        if r2['ok']:
            fd = r2['body'].get('formData', {})
            print(f"  cpfTrab: {fd.get('ideTrab', {}).get('cpfTrab', 'N/A')}")
            print(f"  nmTrab: {fd.get('ideTrab', {}).get('nmTrab', 'N/A')}")
            print(f"  nrProcTrab: {fd.get('infoProcesso', {}).get('nrProcTrab', 'N/A')}")
            periodos = fd.get('infoContr', {}).get('ideEstab', {}).get('infoVlr', {}).get('idePeriodo', [])
            print(f"  Periodos: {len(periodos)}")
            if periodos:
                print(f"  1st perRef: {periodos[0].get('perRef', 'N/A')}")
        
        # T08 - Atualizar o draft criado (update via POST)
        print(f"\n📋 T08: POST /api/s2500/draft (atualizar draft {created_id})")
        test_data["formData"]["ideTrab"]["nmTrab"] = "TESTE BASELINE ATUALIZADO"
        test_data["formData"]["infoContr"]["ideEstab"]["infoVlr"]["idePeriodo"].append(
            {"perRef": "2024-02", "baseCalculo": {"vrBcCpMensal": "2000.00", "vrInss": "160.00"}}
        )
        r3 = api_post("/api/s2500/draft", token, test_data)
        tests["T08_update_draft"] = r3
        print(f"  Status: {r3['status']} | OK: {r3['ok']}")
        
        # T09 - Verificar se update funcionou
        print(f"\n📋 T09: GET /api/s2500/draft/{created_id} (verificar update)")
        r4 = api_get(f"/api/s2500/draft/{created_id}", token)
        tests["T09_verify_update"] = r4
        print(f"  Status: {r4['status']} | OK: {r4['ok']}")
        if r4['ok']:
            fd = r4['body'].get('formData', {})
            print(f"  nmTrab atualizado: {fd.get('ideTrab', {}).get('nmTrab', 'N/A')}")
            periodos = fd.get('infoContr', {}).get('ideEstab', {}).get('infoVlr', {}).get('idePeriodo', [])
            print(f"  Periodos apos update: {len(periodos)}")

        # T10 - Gerar XML
        print(f"\n📋 T10: POST /api/s2500/generate/{created_id}")
        r5 = api_post(f"/api/s2500/generate/{created_id}", token, {})
        tests["T10_generate_xml"] = r5
        print(f"  Status: {r5['status']} | OK: {r5['ok']}")
        if r5['ok']:
            xml = r5['body'].get('xml', '')
            print(f"  XML length: {len(xml)}")
            print(f"  Contains eSocial: {'eSocial' in xml}")
        else:
            print(f"  Error: {str(r5['body'])[:300]}")
        
        # T11 - Deletar o draft de teste
        print(f"\n📋 T11: DELETE /api/s2500/draft/{created_id}")
        r6 = api_delete(f"/api/s2500/draft/{created_id}", token)
        tests["T11_delete_draft"] = r6
        print(f"  Status: {r6['status']} | OK: {r6['ok']}")
        
        # T12 - Verificar que foi deletado
        print(f"\n📋 T12: GET /api/s2500/draft/{created_id} (verificar deleção)")
        r7 = api_get(f"/api/s2500/draft/{created_id}", token)
        tests["T12_verify_delete"] = r7
        print(f"  Status: {r7['status']} (esperado: 404)")
    else:
        print(f"  Erro ao criar: {str(r['body'])[:300]}")
    
    return tests


# ============ MAIN ============
def main():
    print("=" * 60)
    print("ETAPA 0 — TESTES BASELINE S-2500")
    print("=" * 60)
    print(f"Timestamp: {datetime.now().isoformat()}")
    print(f"Base URL: {BASE_URL}")
    
    # 1. Database State
    print("\n" + "=" * 40)
    print("FASE 1: ESTADO DO BANCO DE DADOS")
    print("=" * 40)
    db_state = test_database_state()
    RESULTS["tests"]["database_state"] = db_state
    
    for table, info in db_state.items():
        if isinstance(info, dict) and "exists" in info:
            status = "✅" if info["exists"] else "❌"
            count = info.get("count", "N/A")
            print(f"  {status} {table}: {count} records" + (f" | ERROR: {info.get('error','')}" if not info["exists"] else ""))
        elif table == "integrity":
            print(f"  🔍 Integrity: {info}")
        elif table == "normalized_data":
            print(f"  📊 Normalized records: {len(info)}")
    
    # 2. API Tests
    print("\n" + "=" * 40)
    print("FASE 2: TESTES DE API")
    print("=" * 40)
    
    token = login()
    if not token:
        print("❌ ABORTADO: Sem token de autenticação")
        RESULTS["tests"]["api_error"] = "No valid credentials found"
    else:
        api_tests = run_api_tests(token)
        RESULTS["tests"]["api"] = api_tests
    
    # 3. Resumo
    print("\n" + "=" * 40)
    print("FASE 3: RESUMO")
    print("=" * 40)
    
    api_tests = RESULTS["tests"].get("api", {})
    total = len(api_tests)
    passed = sum(1 for t in api_tests.values() if t.get("ok"))
    failed = total - passed
    
    print(f"  Total testes API: {total}")
    print(f"  ✅ Sucesso: {passed}")
    print(f"  ❌ Falha: {failed}")
    
    missing_tables = [t for t, info in db_state.items() if isinstance(info, dict) and not info.get("exists")]
    if missing_tables:
        print(f"\n  ⚠️  Tabelas faltantes: {', '.join(missing_tables)}")
    
    # Salvar resultados
    output_path = os.path.join(os.path.dirname(__file__), "_baseline_results.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(RESULTS, f, ensure_ascii=False, indent=2, default=str)
    print(f"\n  📁 Resultados salvos em: {output_path}")

if __name__ == "__main__":
    main()
