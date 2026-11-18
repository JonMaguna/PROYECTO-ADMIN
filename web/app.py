import json
import os
import urllib.request
import urllib.error
import socket
from math import ceil
from flask import Flask, render_template, request, abort
import psycopg
from psycopg.rows import dict_row

app = Flask(__name__)

RUTA_FOTOS = os.path.join(os.path.dirname(__file__), "static", "fotos_peleadores.json")
FOTOS_PELEADORES = {}
if os.path.exists(RUTA_FOTOS):
    try:
        with open(RUTA_FOTOS, encoding="utf-8") as f:
            FOTOS_PELEADORES = json.load(f)
    except Exception:
        FOTOS_PELEADORES = {}


@app.context_processor
def utilidades():
    def obtener_foto(nombre):
        return FOTOS_PELEADORES.get(nombre)
    return dict(obtener_foto=obtener_foto)

PG_HOST = os.environ.get("PGHOST", "localhost")
PG_PORT = os.environ.get("PGPORT", "5432")
PG_DB = os.environ.get("PGDATABASE", "ufc_db")
PG_USER = os.environ.get("PGUSER", "postgres")
PG_PASS = os.environ.get("PGPASSWORD", "postgres")

LOGGER_HOST = os.environ.get("LOGGER_HOST", "")
LOGGER_PORT = int(os.environ.get("LOGGER_PORT", "9000"))
STATS_HOST = os.environ.get("STATS_HOST", "stats")
STATS_PORT = os.environ.get("STATS_PORT", "8080")
PREDICTOR_HOST = os.environ.get("PREDICTOR_HOST", "predictor")
PREDICTOR_PORT = os.environ.get("PREDICTOR_PORT", "8081")


def registrar_evento(evento):
    if not LOGGER_HOST:
        return
    try:
        mensaje = f"[WEB] {evento}\n".encode("utf-8")
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(0.5)
            sock.sendto(mensaje, (LOGGER_HOST, LOGGER_PORT))
    except Exception:
        pass


def obtener_conexion():
    return psycopg.connect(
        host=PG_HOST,
        port=PG_PORT,
        dbname=PG_DB,
        user=PG_USER,
        password=PG_PASS,
        row_factory=dict_row
    )


def obtener_categorias(cursor):
    cursor.execute("""
        SELECT DISTINCT categoria_peso
        FROM peleadores
        WHERE categoria_peso IS NOT NULL AND categoria_peso <> ''
        ORDER BY categoria_peso ASC
    """)
    filas = cursor.fetchall()
    return [fila["categoria_peso"] for fila in filas]


@app.route("/")
def inicio():
    termino_busqueda = request.args.get("busqueda", "").strip()
    categoria_seleccionada = request.args.get("categoria", "").strip()

    try:
        pagina = int(request.args.get("pagina", 1))
        if pagina < 1:
            pagina = 1
    except ValueError:
        pagina = 1

    limite = 18
    desplazamiento = (pagina - 1) * limite

    peleadores = []
    total_peleadores = 0
    total_paginas = 1
    categorias = []
    error_bd = None

    try:
        with obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                categorias = obtener_categorias(cursor)

                condiciones = []
                parametros = []

                if termino_busqueda:
                    condiciones.append("nombre ILIKE %s")
                    parametros.append(f"%{termino_busqueda}%")

                if categoria_seleccionada:
                    condiciones.append("categoria_peso = %s")
                    parametros.append(categoria_seleccionada)

                clausula_where = ""
                if condiciones:
                    clausula_where = "WHERE " + " AND ".join(condiciones)

                consulta_conteo = f"SELECT COUNT(*) AS total FROM peleadores {clausula_where}"
                cursor.execute(consulta_conteo, parametros)
                resultado_conteo = cursor.fetchone()
                total_peleadores = resultado_conteo["total"] if resultado_conteo else 0
                total_paginas = max(1, ceil(total_peleadores / limite))

                consulta_datos = f"""
                    SELECT id, nombre, categoria_peso, victorias, derrotas, empates,
                           altura_cm, peso_kg, alcance_cm, guardia
                    FROM peleadores
                    {clausula_where}
                    ORDER BY victorias DESC, nombre ASC
                    LIMIT %s OFFSET %s
                """
                cursor.execute(consulta_datos, parametros + [limite, desplazamiento])
                peleadores = cursor.fetchall()
                for p in peleadores:
                    p["foto_url"] = FOTOS_PELEADORES.get(p["nombre"])

        if termino_busqueda or categoria_seleccionada:
            registrar_evento(f"Búsqueda: texto='{termino_busqueda}', cat='{categoria_seleccionada}', resultados={total_peleadores}")

    except Exception as e:
        error_bd = f"No se pudo conectar con la base de datos PostgreSQL: {e}"

    return render_template(
        "index.html",
        peleadores=peleadores,
        categorias=categorias,
        termino_busqueda=termino_busqueda,
        categoria_seleccionada=categoria_seleccionada,
        pagina=pagina,
        total_paginas=total_paginas,
        total_peleadores=total_peleadores,
        error_bd=error_bd
    )


@app.route("/peleador/<int:peleador_id>")
def ver_peleador(peleador_id):
    error_bd = None
    peleador = None

    try:
        with obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT * FROM peleadores WHERE id = %s", (peleador_id,))
                peleador = cursor.fetchone()
                if not peleador:
                    abort(404)
                peleador["foto_url"] = FOTOS_PELEADORES.get(peleador["nombre"])

        registrar_evento(f"Consulta ficha peleador: id={peleador_id}, nombre='{peleador['nombre']}'")

    except Exception as e:
        if peleador is None and "404" not in str(e):
            error_bd = f"Error al acceder a los datos del peleador: {e}"

    return render_template("detalle.html", peleador=peleador, error_bd=error_bd)


@app.route("/comparar")
def comparar_peleadores():
    id_peleador1 = request.args.get("p1", "").strip()
    id_peleador2 = request.args.get("p2", "").strip()

    lista_peleadores = []
    peleador1 = None
    peleador2 = None
    error_bd = None

    try:
        with obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT id, nombre, categoria_peso FROM peleadores ORDER BY nombre ASC")
                lista_peleadores = cursor.fetchall()

                if id_peleador1.isdigit():
                    cursor.execute("SELECT * FROM peleadores WHERE id = %s", (int(id_peleador1),))
                    peleador1 = cursor.fetchone()
                    if peleador1:
                        peleador1["foto_url"] = FOTOS_PELEADORES.get(peleador1["nombre"])

                if id_peleador2.isdigit():
                    cursor.execute("SELECT * FROM peleadores WHERE id = %s", (int(id_peleador2),))
                    peleador2 = cursor.fetchone()
                    if peleador2:
                        peleador2["foto_url"] = FOTOS_PELEADORES.get(peleador2["nombre"])

        prediccion = None
        if peleador1 and peleador2:
            registrar_evento(f"Comparación: '{peleador1['nombre']}' vs '{peleador2['nombre']}'")
            try:
                url_pred = f"http://{PREDICTOR_HOST}:{PREDICTOR_PORT}/predecir"
                cuerpo = json.dumps({"peleador1": peleador1, "peleador2": peleador2}, default=str).encode("utf-8")
                peticion = urllib.request.Request(
                    url_pred,
                    data=cuerpo,
                    headers={"Content-Type": "application/json", "User-Agent": "UFC-Web/1.0"}
                )
                with urllib.request.urlopen(peticion, timeout=2) as resp:
                    if resp.status == 200:
                        prediccion = json.loads(resp.read().decode("utf-8"))
                        registrar_evento(f"Predicción obtenida: {prediccion.get('ganador')}")
            except Exception:
                prediccion = None

    except Exception as e:
        error_bd = f"Error al consultar datos para la comparación: {e}"

    return render_template(
        "comparar.html",
        lista_peleadores=lista_peleadores,
        peleador1=peleador1,
        peleador2=peleador2,
        id_p1=id_peleador1,
        id_p2=id_peleador2,
        prediccion=prediccion,
        error_bd=error_bd
    )



@app.route("/estadisticas")
def ver_estadisticas():
    datos_stats = None
    error_stats = None
    url = f"http://{STATS_HOST}:{STATS_PORT}/estadisticas/resumen"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "UFC-Web/1.0"})
        with urllib.request.urlopen(req, timeout=3) as respuesta:
            if respuesta.status == 200:
                contenido = respuesta.read().decode("utf-8")
                datos_stats = json.loads(contenido)
        registrar_evento("Consulta estadísticas globales al microservicio stats")
    except Exception as e:
        error_stats = f"No se pudo comunicar con el microservicio de estadísticas (stats): {e}"
        registrar_evento(f"Error microservicio stats: {e}")

    return render_template(
        "estadisticas.html",
        stats=datos_stats,
        error_stats=error_stats
    )


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", os.environ.get("PUERTO", "5000")))
    app.run(host="0.0.0.0", port=puerto, debug=True)
