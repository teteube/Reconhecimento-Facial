import cv2
import os
from deepface import DeepFace

# Caminho da pasta principal
BASE_PATH = r"E:\PyCharmComunitty\PyCharm 2025.2.2\Task-final"
FACES_PATH = os.path.join(BASE_PATH, "faces")

# Carrega todas as imagens cadastradas
usuarios = []
for file in os.listdir(FACES_PATH):
    if file.endswith(".jpg") or file.endswith(".png"):
        usuarios.append(os.path.join(FACES_PATH, file))

if not usuarios:
    raise RuntimeError("Nenhum rosto cadastrado na pasta 'faces/'")

cap = cv2.VideoCapture(0)

print("Pressione 'q' para sair")

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    cv2.imshow("Reconhecimento Facial", frame)

    try:
        for user_img in usuarios:
            nome = os.path.splitext(os.path.basename(user_img))[0]

            result = DeepFace.verify(
                frame,
                user_img,
                model_name="VGG-Face",
                enforce_detection=False
            )

            if result["verified"]:
                print(f"ACESSO PERMITIDO → Usuário reconhecido: {nome}")
                # Aqui você coloca o comando para abrir a fechadura
                break

    except Exception as e:
        print("Erro:", e)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
