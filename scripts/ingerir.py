import csv, json, duckdb
from constantes import ROOT, DB, TAX, SEM, SNAP, PARQ
from esquema import DDL
def main():
    tax=json.load(open(TAX)); segs=tax["segmentos"]; sist=tax["sistemas"]; segids={s["id"] for s in segs}
    enr={r["nombre"]:r for r in csv.DictReader(open(SEM/"enriquecido.csv",encoding="utf-8"))} if (SEM/"enriquecido.csv").exists() else {}
    con=duckdb.connect(str(DB)); con.execute("DROP TABLE IF EXISTS empresa_segmento"); con.execute("DROP TABLE IF EXISTS empresa"); con.execute("DROP TABLE IF EXISTS segmento"); con.execute(DDL)
    for s in segs: con.execute("INSERT INTO segmento VALUES (?,?,?,?,?)",[s["id"],s["nombre"],s["cnae"],s["sistema"],s.get("dependencia_exterior",False)])
    ids={}; n=0
    for f in sorted(SEM.glob("*.csv")):
        if f.name=="enriquecido.csv": continue
        for r in csv.DictReader(open(f,encoding="utf-8")):
            nm=r["nombre"].strip()
            if not nm: continue
            v=r.get("verificado","false")=="true"; es=r.get("espanola","true")=="true"
            e=enr.get(nm,{})
            if nm not in ids:
                eid=con.execute("SELECT nextval('seq_empresa')").fetchone()[0]
                con.execute("INSERT INTO empresa VALUES (?,?,?,?,?,?,?,?,?,?)",[eid,nm,e.get("sede") or r.get("sede",""),es,r.get("fuente",""),v,r.get("nota",""),e.get("web",""),e.get("web_verificado","false")=="true",e.get("aporte","")])
                ids[nm]=eid; n+=1
            else:
                eid=ids[nm]; cv,cf,cn,cs=con.execute("SELECT verificado,fuente,nota,sede FROM empresa WHERE id=?",[eid]).fetchone()
                fuentes=" | ".join(sorted(set(x for x in (cf or "").split(" | ") if x) | {r.get("fuente","")} - {""}))
                con.execute("UPDATE empresa SET verificado=?, fuente=?, nota=?, sede=? WHERE id=?",[cv or v,fuentes,cn or r.get("nota",""),cs or r.get("sede",""),eid])
            sg=r["segmento"].strip()
            if sg in segids: con.execute("INSERT OR IGNORE INTO empresa_segmento VALUES (?,?)",[ids[nm],sg])
    for t in ("empresa","empresa_segmento","segmento"): con.execute(f"COPY (SELECT * FROM {t}) TO ? (FORMAT PARQUET)",[str(PARQ/f"{t}.parquet")])
    rows=con.execute("""SELECT e.nombre,e.sede,e.espanola,e.verificado,e.fuente,e.nota,e.web,e.web_verificado,e.aporte,s.id
                        FROM empresa e JOIN empresa_segmento es ON es.empresa_id=e.id JOIN segmento s ON s.id=es.segmento_id""").fetchall()
    snap={"version":tax["version"],"sistemas":sist,"segmentos":segs,
          "empresas":[{"nombre":r[0],"sede":r[1],"espanola":r[2],"verificado":r[3],"fuente":r[4],"nota":r[5],"web":r[6],"web_verificado":r[7],"aporte":r[8],"segmento":r[9]} for r in rows],
          "totales":{"empresas":n,"segmentos":len(segs),"vinculos":len(rows),"webs":sum(1 for r in rows if r[6]),"webs_verificadas":sum(1 for r in rows if r[7])}}
    json.dump(snap,open(SNAP,"w"),ensure_ascii=False)
    print(f"INGESTA ok: empresas={n} vinculos={len(rows)} webs={snap['totales']['webs']} verificadas={snap['totales']['webs_verificadas']}")
    con.close()
if __name__=="__main__": main()
