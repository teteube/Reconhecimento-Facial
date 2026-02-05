import sqlite3
from datetime import datetime

DB_NAME = "faces.db"

def criar_tabelas():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # tabela de autorizados
    c.execute("""
    CREATE TABLE IF NOT EXISTS autorizados (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        caminho TEXT NOT NULL,
        data TEXT NOT NULL,
        status TEXT NOT NULL
    )
    """)

    # tabela de tentativas
    c.execute("""
    CREATE TABLE IF NOT EXISTS tentativas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        caminho TEXT NOT NULL,
        data TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()


# funções de autorizados
def add_autorizado(nome, caminho):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    data = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    status = "autorizado"
    c.execute("INSERT INTO autorizados (nome, caminho, data, status) VALUES (?, ?, ?, ?)",
              (nome, caminho, data, status))
    conn.commit()
    conn.close()

def get_autorizados():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM autorizados")
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]


# funções de tentativas
def save_tentativa_db(caminho):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    data = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO tentativas (caminho, data) VALUES (?, ?)", (caminho, data))
    conn.commit()
    conn.close()

def get_tentativas():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM tentativas")
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

