from flask import Flask, render_template, jsonify
import json
import os

app = Flask(__name__)

# 📁 Ruta robusta al archivo de datos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.abspath(os.path.join(BASE_DIR, "../logs/data.json"))

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/data")
def data():
    if not os.path.exists(DATA_PATH):
        print("❌ Archivo no encontrado:", DATA_PATH)
        return jsonify([]), 404

    try:
        with open(DATA_PATH, "r") as f:
            contenido = json.load(f)
            if isinstance(contenido, list):
                return jsonify(contenido)
            else:
                return jsonify([contenido])
    except Exception as e:
        print("❌ Error leyendo JSON:", e)
        return jsonify([]), 500


if __name__ == "__main__":
    app.run(debug=True)
