# OpenBuildES

**Mapa abierto de capacidades industriales de España.** ¿Qué empresas españolas hay para construir un país —y qué nos falta para componentes clave de la cadena de valor de chips, infraestructuras y data centers?

Réplica abierta y extendida del mapa de la cadena de suministro de datacenters de IA (547 empresas, 9 sistemas, 132 segmentos) de [@__d_1ggin](https://x.com/__d_1ggin/status/2130251799319761181), aterrizada en España y cruzada con la cadena del chip.

## Veredicto de viabilidad (lo que esto es y lo que no es)

- **Sí viable** como mapa de capacidades curado: esqueleto estadístico (DIRCE por CNAE) + capa nominal de fuentes públicas + análisis de huecos por segmento.
- **No viable** como censo completo de "todas las empresas españolas" con nombre+CNAE+estado desde open data: DIRCE no difunde microdatos, el Registro Mercantil es de pago, OpenCorporates ES está congelado en 2011.
- Esto es un **mapa curado, no un censo**. Hermano de [OpenInfraES](https://github.com/Ntizar/OpenInfraES): allí los activos físicos, aquí las empresas que los construyen.

## Estructura

```
taxonomia/sistemas.json   10 sistemas · 70 segmentos (v0.1) con CNAE y flag de dependencia estructural
datos/semilla/*.csv       empresas por fuente (spaindc, chip, esios_owners, curado)
datos/parquet/*.parquet   export abierto de empresa / empresa_segmento / segmento
scripts/constantes.py     dueño único de rutas (DB fuera del repo)
scripts/esquema.py        DDL
scripts/ingerir.py        ingesta idempotente, fusiona por nombre, exporta parquet + snapshot
scripts/consultar.py      análisis de huecos → informe/ + augmenta el snapshot
scripts/verificar.py      gate: sin duplicados ni huérfanos, snapshot==DB, informe presente
visor/index.html          visor sin build (lee visor/datos.json)
informe/huecos.{json,md}  semáforo por segmento
```

## Correr

```bash
python scripts/ingerir.py     # construye ~/.openbuildes/openbuildes.db + parquet + snapshot
python scripts/consultar.py   # informe de huecos
python scripts/verificar.py   # VERDE/ROJO
# visor: servir visor/ por HTTP (python -m http.server -d visor)
```

## Semáforo

| Estado | Significado |
|---|---|
| cubierto | empresa española **verificada** en fuente pública |
| parcial | española de curaduría, pendiente de verificar |
| capacidad_local | filial/planta extranjera con producción en España |
| hueco | solo extranjeras sin planta local |
| sin_datos | segmento aún no curado (**no** es hueco confirmado) |
| dependencia_exterior | dependencia estructural (litografía, fab, GPU, EDA, obleas, packaging) |

## Fuentes (todas públicas, con atribución)

- **SpainDC** — socios públicos (logos). Los 308 completos tras área de socios.
- **PERTE Chip / IPCEI ME-TC / SETT / AMETIC** — mintur.gob.es, planderecupeacion.gob.es, ametic.es, octsi.es.
- **REE esios** vía OpenInfraES (`plantas.geojson`, campo electra con forma jurídica).
- **Curaduría** de conocimiento público (marcada `verificado=false`, pendiente de confirmar contra fuente).

## Licencia

Código **MIT** · datos **CC-BY 4.0** con atribución por fuente. Nombres corporativos OK; datos de personas físicas (autónomos) → RGPD. Sin scraping de registros de pago.

## Límites v0.1 y roadmap

- 70 de ~132 segmentos; 423 empresas (269 generación esios + 111 curado + 28 SpainDC + 16 chip, deduplicado).
- `espanola` = origen; las filiales con planta en ES se marcan en `nota` y cuentan como `capacidad_local`.
- Roadmap: completar 132 segmentos, DIRCE agregado por CNAE como esqueleto, CNMC/BOE/BORME, asociaciones (SEOPAN, OFICEMEN, AFEC, AOTEC), cron de refresco, T2 "país" (20-30 sistemas).

```mermaid
graph TD
  G[Generación] --> T[Transporte y red] --> E[Sist. eléctricos DC] --> R[Racks IA]
  C[Construcción] --> E
  TH[Gestión térmica] --> R
  O[Red óptica] --> R
  D[Demanda y offtake] --> G
  R -.-> CH[Cadena del chip]
```
