DDL = """
CREATE TABLE IF NOT EXISTS segmento(id VARCHAR PRIMARY KEY, nombre VARCHAR, cnae VARCHAR, sistema VARCHAR, dependencia_exterior BOOLEAN);
CREATE TABLE IF NOT EXISTS empresa(id INTEGER PRIMARY KEY, nombre VARCHAR, sede VARCHAR, espanola BOOLEAN, fuente VARCHAR, verificado BOOLEAN, nota VARCHAR, web VARCHAR, web_verificado BOOLEAN, aporte VARCHAR, UNIQUE(nombre));
CREATE TABLE IF NOT EXISTS empresa_segmento(empresa_id INTEGER, segmento_id VARCHAR, PRIMARY KEY(empresa_id, segmento_id));
CREATE SEQUENCE IF NOT EXISTS seq_empresa START 1;
"""
