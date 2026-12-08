import json, duckdb, sys
from constantes import DB, SNAP, TAX, INF
def main():
    errs=[]
    tax=json.load(open(TAX)); segids={s["id"] for s in tax["segmentos"]}
    con=duckdb.connect(str(DB),read_only=True)
    ne=con.execute("SELECT COUNT(*) FROM empresa").fetchone()[0]
    dup=con.execute("SELECT nombre,COUNT(*) c FROM empresa GROUP BY nombre HAVING c>1").fetchall()
    if dup: errs.append(f"duplicados: {dup}")
    huerf=con.execute("SELECT COUNT(*) FROM empresa_segmento es LEFT JOIN segmento s ON s.id=es.segmento_id WHERE s.id IS NULL").fetchone()[0]
    if huerf: errs.append(f"vinculos huerfanos: {huerf}")
    dbseg={r[0] for r in con.execute("SELECT id FROM segmento").fetchall()}
    if dbseg!=segids: errs.append(f"segmentos DB!=taxonomia: {dbseg^segids}")
    snap=json.load(open(SNAP))
    if snap["totales"]["empresas"]!=ne: errs.append(f"snapshot empresas {snap['totales']['empresas']} != DB {ne}")
    if not all("semaforo" in s for s in snap["segmentos"]): errs.append("segmentos sin semaforo en snapshot")
    if not (INF/"huecos.json").exists(): errs.append("falta informe/huecos.json")
    con.close()
    if errs:
        print("VERIFICAR ROJO:"); [print(" -",e) for e in errs]; sys.exit(1)
    print(f"VERIFICAR VERDE: empresas={ne} segmentos={len(segids)} snapshot+informe ok, sin duplicados ni huérfanos")
if __name__=="__main__": main()
