from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DB = Path.home()/".openbuildes"/"openbuildes.db"   # fuera del repo (gobierno-del-dato)
TAX = ROOT/"taxonomia"/"sistemas.json"
SEM = ROOT/"datos"/"semilla"
SNAP = ROOT/"visor"/"datos.json"
PARQ = ROOT/"datos"/"parquet"
INF = ROOT/"informe"
for p in (DB.parent, PARQ, INF): p.mkdir(parents=True, exist_ok=True)
