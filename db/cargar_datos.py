import csv
import os
import sys
import time
import psycopg

RUTA_CSV = os.environ.get("CSV_PELEADORES", os.path.join(os.path.dirname(__file__), "datos_limpios.csv"))
INTENTOS = int(os.environ.get("INTENTOS_CONEXION", "5"))

CREAR_TABLA = """
CREATE TABLE IF NOT EXISTS peleadores (
    id                           SERIAL PRIMARY KEY,
    nombre                       TEXT NOT NULL UNIQUE,
    altura_cm                    NUMERIC(5, 1),
    peso_kg                      NUMERIC(5, 1),
    alcance_cm                   NUMERIC(5, 1),
    guardia                      TEXT,
    fecha_nacimiento             TEXT,
    categoria_peso               TEXT,
    victorias                    INTEGER,
    derrotas                     INTEGER,
    empates                      INTEGER,
    golpes_por_minuto            NUMERIC(5, 2),
    precision_golpeo             NUMERIC(5, 2),
    golpes_absorbidos_por_minuto NUMERIC(5, 2),
    defensa_golpeo               NUMERIC(5, 2),
    promedio_derribos            NUMERIC(5, 2),
    precision_derribos           NUMERIC(5, 2),
    defensa_derribos             NUMERIC(5, 2),
    promedio_sumisiones          NUMERIC(5, 2)
)
"""

INSERTAR = """
INSERT INTO peleadores (
    nombre, altura_cm, peso_kg, alcance_cm, guardia, fecha_nacimiento,
    categoria_peso, victorias, derrotas, empates, golpes_por_minuto,
    precision_golpeo, golpes_absorbidos_por_minuto, defensa_golpeo,
    promedio_derribos, precision_derribos, defensa_derribos, promedio_sumisiones
)
VALUES (
    %(nombre)s, %(altura_cm)s, %(peso_kg)s, %(alcance_cm)s, %(guardia)s, %(fecha_nacimiento)s,
    %(categoria_peso)s, %(victorias)s, %(derrotas)s, %(empates)s, %(golpes_por_minuto)s,
    %(precision_golpeo)s, %(golpes_absorbidos_por_minuto)s, %(defensa_golpeo)s,
    %(promedio_derribos)s, %(precision_derribos)s, %(defensa_derribos)s, %(promedio_sumisiones)s
)
ON CONFLICT (nombre) DO UPDATE SET
    altura_cm                    = EXCLUDED.altura_cm,
    peso_kg                      = EXCLUDED.peso_kg,
    alcance_cm                   = EXCLUDED.alcance_cm,
    guardia                      = EXCLUDED.guardia,
    fecha_nacimiento             = EXCLUDED.fecha_nacimiento,
    categoria_peso               = EXCLUDED.categoria_peso,
    victorias                    = EXCLUDED.victorias,
    derrotas                     = EXCLUDED.derrotas,
    empates                      = EXCLUDED.empates,
    golpes_por_minuto            = EXCLUDED.golpes_por_minuto,
    precision_golpeo             = EXCLUDED.precision_golpeo,
    golpes_absorbidos_por_minuto = EXCLUDED.golpes_absorbidos_por_minuto,
    defensa_golpeo               = EXCLUDED.defensa_golpeo,
    promedio_derribos            = EXCLUDED.promedio_derribos,
    precision_derribos           = EXCLUDED.precision_derribos,
    defensa_derribos             = EXCLUDED.defensa_derribos,
    promedio_sumisiones          = EXCLUDED.promedio_sumisiones
"""


def conectar():
    if psycopg is None:
        sys.exit("ERROR: Es necesario instalar 'psycopg' o 'psycopg2'.")

    host = os.environ.get("PGHOST", "localhost")
    for intento in range(1, INTENTOS + 1):
        try:
            return psycopg.connect("")  # "" = usar las variables PG*
        except psycopg.OperationalError as error:
            print(f"[{intento}/{INTENTOS}] No puedo conectar con PostgreSQL "
                  f"en '{host}': {error}", flush=True)
            time.sleep(2)
    sys.exit(f"ERROR: PostgreSQL no responde en '{host}'.")


def leer_csv(ruta):
    with open(ruta, newline="", encoding="utf-8") as fichero:
        for fila in csv.DictReader(fichero):
            fila = {clave: (valor.strip() or None) for clave, valor in fila.items()}
            yield {
                "nombre": fila["nombre"],
                "altura_cm": float(fila["altura_cm"]) if fila["altura_cm"] else None,
                "peso_kg": float(fila["peso_kg"]) if fila["peso_kg"] else None,
                "alcance_cm": float(fila["alcance_cm"]) if fila["alcance_cm"] else None,
                "guardia": fila["guardia"],
                "fecha_nacimiento": fila["fecha_nacimiento"],
                "categoria_peso": fila["categoria_peso"],
                "victorias": int(fila["victorias"]) if fila["victorias"] else 0,
                "derrotas": int(fila["derrotas"]) if fila["derrotas"] else 0,
                "empates": int(fila["empates"]) if fila["empates"] else 0,
                "golpes_por_minuto": float(fila["golpes_por_minuto"]) if fila["golpes_por_minuto"] else 0.0,
                "precision_golpeo": float(fila["precision_golpeo"]) if fila["precision_golpeo"] else 0.0,
                "golpes_absorbidos_por_minuto": float(fila["golpes_absorbidos_por_minuto"]) if fila["golpes_absorbidos_por_minuto"] else 0.0,
                "defensa_golpeo": float(fila["defensa_golpeo"]) if fila["defensa_golpeo"] else 0.0,
                "promedio_derribos": float(fila["promedio_derribos"]) if fila["promedio_derribos"] else 0.0,
                "precision_derribos": float(fila["precision_derribos"]) if fila["precision_derribos"] else 0.0,
                "defensa_derribos": float(fila["defensa_derribos"]) if fila["defensa_derribos"] else 0.0,
                "promedio_sumisiones": float(fila["promedio_sumisiones"]) if fila["promedio_sumisiones"] else 0.0,
            }


def main():
    peleadores = list(leer_csv(RUTA_CSV))
    print(f"Leídos {len(peleadores)} peleadores de {RUTA_CSV}", flush=True)

    with conectar() as conexion, conexion.cursor() as cursor:
        cursor.execute(CREAR_TABLA)
        cursor.executemany(INSERTAR, peleadores)
        cursor.execute("SELECT count(*) FROM peleadores")
        total = cursor.fetchone()[0]

    print(f"Carga completada. Peleadores en la base de datos: {total}", flush=True)


if __name__ == "__main__":
    main()
