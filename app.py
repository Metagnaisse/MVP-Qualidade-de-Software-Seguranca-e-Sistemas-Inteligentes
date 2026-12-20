"""Interface web e endpoint de classificação do IDESE."""
import pandas as pd
from flask import Flask, jsonify, render_template, request

from modelo import CAMPOS, carregar

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096
modelo = carregar()


@app.get("/")
def inicio():
    return render_template("index.html")


@app.post("/classificar")
def classificar():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict) or set(dados) != set(CAMPOS):
        return jsonify(erro="Informe Educação, Renda e Saúde."), 400
    if any(type(v) not in (int, float) or not 0 <= v <= 1 for v in dados.values()):
        return jsonify(erro="Use apenas números entre 0 e 1."), 400

    entrada = pd.DataFrame([dados], columns=CAMPOS)
    classe = int(modelo.predict(entrada)[0])
    return jsonify(classe=classe)


if __name__ == "__main__":
    app.run()
