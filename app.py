import tkinter as tk
from tkinter import messagebox, simpledialog
from PIL import Image, ImageTk
import cv2
import os
import serial

from db import criar_tabelas, add_autorizado
from face import reconhecer, salvar_tentativa, FACES_DIR

criar_tabelas()

class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Fechadura Facial")

        # Porta serial
        self.arduino = None
        try:
            self.arduino = serial.Serial('COM5', 9600, timeout=1)
            print("Arduino conectado na COM5.")
        except Exception as e:
            print("ERRO ao abrir COM5:", e)

        tk.Button(self.root, text="Cadastrar nova pessoa", width=30,
                  command=self.janela_cadastro).pack(pady=10)

        tk.Button(self.root, text="Iniciar reconhecimento", width=30,
                  command=self.janela_reconhecimento).pack(pady=10)

        self.root.protocol("WM_DELETE_WINDOW", self.close_serial)
        self.root.mainloop()

    def close_serial(self):
        if self.arduino:
            self.arduino.close()
        self.root.destroy()


    # CADASTRO LOCAL (PYTHON)
    def janela_cadastro(self):
        nome = simpledialog.askstring("Cadastro", "Nome da pessoa:")
        if not nome:
            return

        win = tk.Toplevel()
        win.title("Cadastro - Webcam")

        lbl = tk.Label(win)
        lbl.pack()

        cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)

        def atualizar():
            ret, frame = cam.read()
            if ret:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = ImageTk.PhotoImage(Image.fromarray(frame_rgb))
                lbl.imgtk = img
                lbl.configure(image=img)
            lbl.after(20, atualizar)

        def capturar():
            ret, frame = cam.read()
            if not ret:
                messagebox.showerror("Erro", "Não foi possível capturar imagem.")
                return

            caminho = os.path.join(FACES_DIR, f"{nome}.jpg")
            cv2.imwrite(caminho, frame)
            add_autorizado(nome, caminho)

            cam.release()
            win.destroy()
            messagebox.showinfo("Sucesso", "Pessoa cadastrada!")

        tk.Button(win, text="Capturar e Salvar", command=capturar).pack(pady=10)
        tk.Button(win, text="Cancelar",
                  command=lambda: (cam.release(), win.destroy())
                  ).pack()

        atualizar()


    # RECONHECIMENTO + ARDUINO
    def janela_reconhecimento(self):
        win = tk.Toplevel()
        win.title("Reconhecimento Facial")

        lbl = tk.Label(win)
        lbl.pack()

        cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        tentativas = [0]

        def atualizar():
            ret, frame = cam.read()
            if not ret:
                lbl.after(20, atualizar)
                return

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = ImageTk.PhotoImage(Image.fromarray(frame_rgb))
            lbl.imgtk = img
            lbl.configure(image=img)

            nome = reconhecer(frame)
            if nome:
                print("Reconhecido:", nome)

                if self.arduino:
                    self.arduino.write(b"OPEN\n")

                cam.release()
                win.destroy()
                messagebox.showinfo("Acesso liberado", f"Bem-vindo, {nome}!")
                return

            tentativas[0] += 1

            if tentativas[0] >= 3:
                salvar_tentativa(frame)
                cam.release()
                win.destroy()
                messagebox.showerror("Acesso negado", "Tentativa registrada.")
                return

            lbl.after(800, atualizar)

        tk.Button(win, text="Cancelar",
                  command=lambda: (cam.release(), win.destroy())
                  ).pack(pady=5)

        atualizar()

App()
