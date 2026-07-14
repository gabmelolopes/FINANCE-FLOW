import sqlite3

DB_NAME = "financeflow.db"


def conectar():
    return sqlite3.connect(DB_NAME)


def criar_banco():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descricao TEXT NOT NULL,
            categoria TEXT NOT NULL,
            tipo TEXT NOT NULL,
            valor REAL NOT NULL,
            data TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            senha TEXT NOT NULL,
            tipo TEXT NOT NULL
        )
    """)

    cursor.execute(
        "SELECT * FROM usuarios WHERE email = ?",
        ("admin@financeflow.com",)
    )

    usuario = cursor.fetchone()

    if not usuario:
        cursor.execute("""
            INSERT INTO usuarios (nome, email, senha, tipo)
            VALUES (?, ?, ?, ?)
        """, ("Administrador", "admin@financeflow.com", "123456", "admin"))

    conexao.commit()
    conexao.close()


def buscar_transacoes():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("SELECT * FROM transacoes ORDER BY id DESC")
    transacoes = cursor.fetchall()

    conexao.close()
    return transacoes


def calcular_dashboard():
    transacoes = buscar_transacoes()

    faturamento = 0
    despesas = 0

    for transacao in transacoes:
        tipo = transacao[3]
        valor = transacao[4]

        if tipo == "Entrada":
            faturamento += valor
        else:
            despesas += valor

    lucro = faturamento - despesas
    margem = (lucro / faturamento) * 100 if faturamento > 0 else 0

    return {
        "faturamento": faturamento,
        "despesas": despesas,
        "lucro": lucro,
        "margem": round(margem, 2),
        "alerta": "Situação financeira saudável."
    }