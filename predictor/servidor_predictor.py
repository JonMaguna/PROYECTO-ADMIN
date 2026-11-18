import os
from flask import Flask, request, jsonify

app = Flask(__name__)

PUERTO = int(os.environ.get("PORT", "8081"))


def a_float(valor):
    try:
        return float(valor) if valor is not None else 0.0
    except (ValueError, TypeError):
        return 0.0


def calcular_puntuacion(peleador):
    victorias = a_float(peleador.get("victorias"))
    derrotas = a_float(peleador.get("derrotas"))
    total = victorias + derrotas
    porcentaje_victorias = (victorias / total) if total > 0 else 0.5

    golpes_min = a_float(peleador.get("golpes_por_minuto"))
    prec_golpeo = a_float(peleador.get("precision_golpeo")) / 100.0
    def_golpeo = a_float(peleador.get("defensa_golpeo")) / 100.0

    derribos = a_float(peleador.get("promedio_derribos"))
    prec_derribos = a_float(peleador.get("precision_derribos")) / 100.0
    def_derribos = a_float(peleador.get("defensa_derribos")) / 100.0
    sumisiones = a_float(peleador.get("promedio_sumisiones"))

    alcance = a_float(peleador.get("alcance_cm"))
    if alcance == 0.0:
        alcance = 175.0

    # Puntos por golpeo, lucha, record y alcance
    ptos_golpeo = (golpes_min * 2.0) * (0.5 + prec_golpeo) * (0.5 + def_golpeo)
    ptos_lucha = (derribos * 1.5) * (0.5 + prec_derribos) * (0.5 + def_derribos) + (sumisiones * 2.5)
    ptos_record = (victorias * 0.8) + (porcentaje_victorias * 10.0)
    ptos_alcance = alcance * 0.05

    total_ptos = ptos_golpeo + ptos_lucha + ptos_record + ptos_alcance
    return max(total_ptos, 1.0), ptos_golpeo, ptos_lucha


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "servicio": "ufc-predictor"}), 200


@app.route("/predecir", methods=["POST"])
def predecir():
    datos = request.get_json() or {}
    p1 = datos.get("peleador1")
    p2 = datos.get("peleador2")

    if not p1 or not p2:
        return jsonify({"error": "Faltan datos de los peleadores"}), 400

    score1, golpeo1, lucha1 = calcular_puntuacion(p1)
    score2, golpeo2, lucha2 = calcular_puntuacion(p2)

    total = score1 + score2
    prob1 = round((score1 / total) * 100, 1)
    prob2 = round(100.0 - prob1, 1)

    nombre1 = p1.get("nombre", "Esquina Roja")
    nombre2 = p2.get("nombre", "Esquina Azul")

    if prob1 >= prob2:
        ganador = nombre1
        esquina = "roja"
    else:
        ganador = nombre2
        esquina = "azul"

    diferencia = abs(prob1 - prob2)
    max_golpeo = max(golpeo1, golpeo2)
    max_lucha = max(lucha1, lucha2)

    if diferencia < 10.0:
        metodo = "Decisión (combate reñido)"
    elif max_golpeo > max_lucha * 1.3:
        metodo = "KO / TKO"
    elif max_lucha > max_golpeo:
        metodo = "Sumisión"
    else:
        metodo = "Decisión unánime"

    return jsonify({
        "ganador": ganador,
        "esquina_ganadora": esquina,
        "prob1": prob1,
        "prob2": prob2,
        "metodo": metodo
    }), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PUERTO)
