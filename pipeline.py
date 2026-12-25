import requests
import pandas as pd
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine

# Series del BCRP: codigo -> nombre de tabla
SERIES = {
    "PN01288PM": "inflacion",
    "PN01207PM": "tipo_cambio",
}
URL = "https://estadisticas.bcrp.gob.pe/estadisticas/series/api/{}/json/2015-1/2026-12/esp"
MESES = {"Ene":"01","Feb":"02","Mar":"03","Abr":"04","May":"05","Jun":"06",
         "Jul":"07","Ago":"08","Set":"09","Sep":"09","Oct":"10","Nov":"11","Dic":"12"}


load_dotenv()  # lee el archivo .env
engine = create_engine(os.environ["DATABASE_URL"])

def extraer(codigo):
    r = requests.get(URL.format(codigo), timeout=30)
    r.raise_for_status()
    return r.json()

def transformar(data):
    filas = []
    for p in data["periods"]:
        mes, anio = p["name"].split(".")
        filas.append((f"{anio}-{MESES[mes]}-01", p["values"][0]))
    df = pd.DataFrame(filas, columns=["fecha", "valor"])
    df["fecha"] = pd.to_datetime(df["fecha"])
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    return df

def cargar(df, tabla):
    df.to_sql(tabla, engine, if_exists="replace", index=False)

for codigo, tabla in SERIES.items():
    try:
        df = transformar(extraer(codigo))
        cargar(df, tabla)
        print(f"OK {tabla}: {len(df)} filas cargadas")
    except Exception as e:
        print(f"ERROR en {codigo}: {e}")