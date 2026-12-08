import json, duckdb
from constantes import DB, SNAP, INF, TAX
def gap():
    con=duckdb.connect(str(DB),read_only=True)
    tax=json.load(open(TAX)); segs=tax["segmentos"]; sist=tax["sistemas"]
    q="""SELECT s.id,
        SUM(CASE WHEN e.espanola AND e.verificado THEN 1 ELSE 0 END),
        SUM(CASE WHEN e.espanola AND NOT e.verificado THEN 1 ELSE 0 END),
        SUM(CASE WHEN NOT e.espanola AND (lower(e.nota) LIKE '%planta%' OR lower(e.nota) LIKE '%filial%') THEN 1 ELSE 0 END),
        SUM(CASE WHEN NOT e.espanola THEN 1 ELSE 0 END),
        COUNT(e.id)
        FROM segmento s LEFT JOIN empresa_segmento es ON es.segmento_id=s.id LEFT JOIN empresa e ON e.id=es.empresa_id
        GROUP BY s.id"""
    g={r[0]:dict(esp_verif=r[1],esp_curada=r[2],extr_planta=r[3],extr=r[4],total=r[5]) for r in con.execute(q).fetchall()}
    out=[]
    for s in segs:
        d=g.get(s["id"],dict(esp_verif=0,esp_curada=0,extr_planta=0,extr=0,total=0))
        if d["esp_verif"]>=1: sem="cubierto"
        elif d["extr_planta"]>=1: sem="capacidad_local"
        elif d["esp_curada"]>=1: sem="parcial"
        elif d["total"]>=1: sem="hueco"
        else: sem="sin_datos"
        if s.get("dependencia_exterior") and d["esp_verif"]==0: sem="dependencia_exterior"
        out.append({**s,**d,"semaforo":sem})
    con.close(); return out, sist
def main():
    out,sist=gap()
    json.dump(out,open(INF/"huecos.json","w"),ensure_ascii=False,indent=1)
    # augment snapshot
    snap=json.load(open(SNAP)); gm={o["id"]:o for o in out}
    for s in snap["segmentos"]:
        s["gap"]=gm[s["id"]]; s["semaforo"]=gm[s["id"]]["semaforo"]
    from collections import Counter
    snap["resumen"]=dict(Counter(o["semaforo"] for o in out))
    json.dump(snap,open(SNAP,"w"),ensure_ascii=False)
    # markdown
    L=["# OpenBuildES · informe de huecos v0.1","",
       f"Segmentos: {len(out)} · Empresas: {snap['totales']['empresas']}","",
       "Semáforo: cubierto (española verificada) · capacidad_local (filial/planta extranjera en ES) · parcial (española sin verificar) · hueco (solo extranjeras) · sin_datos · dependencia_exterior (estructural).",""]
    for sid,nombre in sist.items():
        ss=[o for o in out if o["sistema"]==sid]
        L.append(f"## {nombre}")
        L.append("| Segmento | CNAE | Esp.verif | Esp.cur | Extr.planta | Total | Semáforo |")
        L.append("|---|---|---|---|---|---|---|")
        for o in ss:
            L.append(f"| {o['nombre']} | {o['cnae']} | {o['esp_verif']} | {o['esp_curada']} | {o['extr_planta']} | {o['total']} | {o['semaforo']} |")
        L.append("")
    huecos=[o for o in out if o["semaforo"] in ("hueco","sin_datos","dependencia_exterior")]
    L.append(f"## Dónde nos falta ({len(huecos)} segmentos)")
    for o in huecos: L.append(f"- **{o['nombre']}** ({sist[o['sistema']]}) → {o['semaforo']}")
    (INF/"huecos.md").write_text("\n".join(L),encoding="utf-8")
    from collections import Counter
    print("GAP ok:", dict(Counter(o["semaforo"] for o in out)))
    print("huecos/sin_datos/dependencia:", len(huecos))
if __name__=="__main__": main()
