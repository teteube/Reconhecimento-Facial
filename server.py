from flask import Flask, request, jsonify, send_from_directory, render_template
import base64, os, serial, atexit
from datetime import datetime
from db import criar_tabelas, add_autorizado, get_autorizados, get_tentativas, save_tentativa_db
from face import reconhecer, FACES_DIR, TENTATIVAS_DIR
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
criar_tabelas()

# conexão com arduino
arduino = None
try:
    arduino = serial.Serial('COM5', 9600, timeout=1)  # ajuste conforme sua porta
    print("Arduino conectado na COM5.")
except Exception as e:
    print("ERRO ao abrir COM5:", e)

# fecha a porta serial quando o servidor é encerrado
def fechar_serial():
    global arduino
    if arduino and arduino.is_open:
        arduino.close()
        print("Porta serial fechada.")

atexit.register(fechar_serial)

# rotas do Flask
@app.route("/")
def home():
    return render_template("index.html")

# servir imagens salvas
@app.route('/images/<path:filename>')
def serve_image(filename):
    if filename.startswith('faces/'):
        return send_from_directory(FACES_DIR, filename.replace('faces/', ''))
    elif filename.startswith('tentativas/'):
        return send_from_directory(TENTATIVAS_DIR, filename.replace('tentativas/', ''))
    return jsonify({"error": "Imagem não encontrada"}), 404

# cadastro facial
@app.route("/api/cadastrar", methods=["POST"])
def cadastrar():
    data = request.json
    nome = data["nome"]
    imagem_base64 = data["imagem"]

    img_bytes = imagem_base64.split(",")[1]
    img_data = base64.b64decode(img_bytes)

    rel_path = f"faces/{nome}.jpg"
    caminho = os.path.join(FACES_DIR, f"{nome}.jpg")
    with open(caminho, "wb") as f:
        f.write(img_data)

    add_autorizado(nome, rel_path)
    return jsonify({"msg": "Cadastro realizado com sucesso!"})

# lista os autorizados
@app.route("/api/autorizados")
def autorizados():
    return jsonify(get_autorizados())

# lista as tentativas negadas
@app.route("/api/tentativas")
def tentativas():
    return jsonify(get_tentativas())

# reconhecimento facial
@app.route("/api/reconhecer", methods=["POST"])
def reconhecer_api():
    data = request.json
    imagem_base64 = data["imagem"]

    img_bytes = imagem_base64.split(",")[1]
    img_data = base64.b64decode(img_bytes)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    rel_path = f"tentativas/{timestamp}.jpg"
    caminho = os.path.join(TENTATIVAS_DIR, f"{timestamp}.jpg")
    with open(caminho, "wb") as f:
        f.write(img_data)

    nome = reconhecer(caminho)

    if nome:
        # não apagar o arquivo para evitar erro do FileNotFound
        if arduino and arduino.is_open:
            arduino.write(b"OPEN\n")
        return jsonify({"status": "autorizado", "nome": nome})

    save_tentativa_db(rel_path)
    return jsonify({"status": "negado"})

if __name__ == "__main__":
    # use_reloader=False evita abrir a porta serial duas vezes
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)
