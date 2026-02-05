import sqlite3

con = sqlite3.connect("banco.db")
cur = con.cursor()

print("\n=== TABELA AUTORIZADOS ===")
for linha in cur.execute("SELECT * FROM autorizados"):
    print(linha)

print("\n=== TABELA TENTATIVAS ===")
for linha in cur.execute("SELECT * FROM tentativas"):
    print(linha)

con.close()
