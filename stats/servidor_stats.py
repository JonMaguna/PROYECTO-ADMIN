import os
from flask import Flask, jsonify
import psycopg
from psycopg.rows import dict_row

app = Flask(__name__)

PG_HOST = os.environ.get("PGHOST", "db")
PG_PORT = os.environ.get("PGPORT", "5432")
PG_DB = os.environ.get("PGDATABASE", "ufc_db")
PG_USER = os.environ.get("PGUSER", "postgres")
PG_PASS = os.environ.get("PGPASSWORD", "postgres")
PUERTO = int(os.environ.get("PORT", "8080"))


def obtener_conexion():
    return psycopg.connect(
        host=PG_HOST,
        port=PG_PORT,
        dbname=PG_DB,
        user=PG_USER,
        password=PG_PASS,
        row_factory=dict_row
    )


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "servicio": "ufc-stats"}), 200


@app.route("/estadisticas/resumen", methods=["GET"])
def obtener_resumen():
    try:
        with obtener_conexion() as conn:
            with conn.cursor() as cur:
                # 1. Promedios por categoría de peso
                cur.execute("""
                    SELECT 
                        categoria_peso,
                        COUNT(*) AS total_peleadores,
                        ROUND(AVG(altura_cm), 1) AS media_altura,
                        ROUND(AVG(peso_kg), 1) AS media_peso,
                        ROUND(AVG(alcance_cm), 1) AS media_alcance
                    FROM peleadores
                    WHERE categoria_peso IS NOT NULL AND categoria_peso <> ''
                    GROUP BY categoria_peso
                    ORDER BY media_peso ASC
                """)
                promedios_cat = cur.fetchall()

                # 2. Top 5 peleadores con más volumen de golpeo (mínimo 3 victorias)
                cur.execute("""
                    SELECT id, nombre, categoria_peso, golpes_por_minuto, precision_golpeo
                    FROM peleadores
                    WHERE golpes_por_minuto > 0 AND victorias >= 3
                    ORDER BY golpes_por_minuto DESC
                    LIMIT 5
                """)
                top_golpeadores = cur.fetchall()

                # 3. Top 5 peleadores con mejor defensa de derribos (mínimo 5 peleas registradas)
                cur.execute("""
                    SELECT id, nombre, categoria_peso, defensa_derribos, promedio_derribos
                    FROM peleadores
                    WHERE defensa_derribos > 0 AND (victorias + derrotas) >= 5
                    ORDER BY defensa_derribos DESC
                    LIMIT 5
                """)
                top_defensa = cur.fetchall()

                # 4. Top 5 con más victorias históricas
                cur.execute("""
                    SELECT id, nombre, categoria_peso, victorias, derrotas, empates
                    FROM peleadores
                    ORDER BY victorias DESC
                    LIMIT 5
                """)
                top_victorias = cur.fetchall()

                # 5. Totales globales
                cur.execute("""
                    SELECT 
                        COUNT(*) AS total_luchadores,
                        ROUND(AVG(altura_cm), 1) AS altura_media_global,
                        ROUND(AVG(alcance_cm), 1) AS alcance_medio_global
                    FROM peleadores
                """)
                totales = cur.fetchone()

        return jsonify({
            "exito": True,
            "totales": totales,
            "promedios_categoria": promedios_cat,
            "top_golpeadores": top_golpeadores,
            "top_defensa": top_defensa,
            "top_victorias": top_victorias
        }), 200

    except Exception as e:
        return jsonify({
            "exito": False,
            "error": f"Error al calcular estadísticas en el microservicio: {str(e)}"
        }), 500


if __name__ == "__main__":
    print(f"[STATS] Microservicio de estadísticas escuchando en el puerto {PUERTO}", flush=True)
    app.run(host="0.0.0.0", port=PUERTO)
