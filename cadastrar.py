import cv2
import os

# Caminho da pasta do projeto
BASE_PATH = r"E:\PyCharmComunitty\PyCharm 2025.2.2\Task-final"
SAVE_PATH = os.path.join(BASE_PATH, "faces")

os.makedirs(SAVE_PATH, exist_ok=True)

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    raise RuntimeError("Erro ao abrir a webcam")

nome = input("Digite o nome da pessoa a ser cadastrada: ").strip()

print("Pressione 'c' para capturar o rosto")
print("Pressione 'q' para sair sem salvar")

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    cv2.imshow("Cadastro de Rosto", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('c'):
        file_path = os.path.join(SAVE_PATH, f"{nome}.jpg")
        cv2.imwrite(file_path, frame)
        print(f"Rosto salvo em: {file_path}")
        break
    elif key == ord('q'):
        print("Cancelado.")
        break

cap.release()
cv2.destroyAllWindows()
