import cv2
import os
import numpy as np
from deepface import DeepFace

# desativa otimizações que causam crash
import os
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

FACES_DIR = "faces"
TENTATIVAS_DIR = "tentativas"

os.makedirs(FACES_DIR, exist_ok=True)
os.makedirs(TENTATIVAS_DIR, exist_ok=True)

def reconhecer(caminho_img):
    try:
        # carrega a imagem
        frame = cv2.imread(caminho_img)
        if frame is None:
            print("Erro: não foi possível carregar a imagem:", caminho_img)
            return None

        #converte para RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # percorre todos os autorizados
        for arquivo in os.listdir(FACES_DIR):
            caminho_foto = os.path.join(FACES_DIR, arquivo)

            try:
                #usa um backend mais leve (opencv) para evitar crash
                result = DeepFace.verify(
                    frame_rgb,
                    caminho_foto,
                    detector_backend="opencv",
                    enforce_detection=False
                )

                if result["verified"]:
                    nome = os.path.splitext(arquivo)[0]
                    print(f"Reconhecido: {nome}")
                    return nome

            except Exception as e:
                print("Erro no DeepFace:", e)

        return None

    except Exception as e:
        print("Erro geral no reconhecimento:", e)
        return None
