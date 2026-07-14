from database import conectar, criar_banco, buscar_transacoes, calcular_dashboard
from flask import Flask, render_template, request, redirect, url_for, session, Response

app = Flask(__name__)
app.secret_key = "financeflow-secret-key"


@app.route("/")
def index():
    if "usuario" not in session:
        return redirect(url_for("login"))

    dados = calcular_dashboard()
    transacoes = buscar_transacoes()

    return render_template(
        "dashboard.html",
        dados=dados,
        transacoes=transacoes,
        usuario=session["usuario"],
        email=session.get("email")
    )   


@app.route("/login", methods=["GET", "POST"])
def login():
    erro = None

    if request.method == "POST":
        email = request.form["email"]
        senha = request.form["senha"]

        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute(
            "SELECT * FROM usuarios WHERE email = ? AND senha = ?",
            (email, senha)
        )

        usuario = cursor.fetchone()
        conexao.close()

        if usuario:
            session["usuario"] = usuario[1]
            session["email"] = usuario[2]
            session["tipo"] = usuario[4]
            return redirect(url_for("index"))
        else:
            erro = "E-mail ou senha incorretos."

    return render_template("login.html", erro=erro)

@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    erro = None
    sucesso = None

    if request.method == "POST":
        nome = request.form["nome"]
        email = request.form["email"]
        senha = request.form["senha"]

        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute(
            "SELECT * FROM usuarios WHERE email = ?",
            (email,)
        )
        usuario_existente = cursor.fetchone()

        if usuario_existente:
            erro = "Esse e-mail já está cadastrado."
        else:
            cursor.execute("""
                INSERT INTO usuarios (nome, email, senha, tipo)
                VALUES (?, ?, ?, ?)
            """, (nome, email, senha, "usuario"))

            conexao.commit()
            sucesso = "Conta criada com sucesso. Agora você já pode fazer login."

        conexao.close()

    return render_template(
        "cadastro.html",
        erro=erro,
        sucesso=sucesso
    )

@app.route("/adicionar", methods=["GET", "POST"])
def adicionar():
    if "usuario" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        descricao = request.form["descricao"]
        categoria = request.form["categoria"]
        tipo = request.form["tipo"]
        valor = float(request.form["valor"])
        data = datetime.now().strftime("%d/%m/%Y")

        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute("""
            INSERT INTO transacoes (descricao, categoria, tipo, valor, data)
            VALUES (?, ?, ?, ?, ?)
        """, (descricao, categoria, tipo, valor, data))

        conexao.commit()
        conexao.close()

        return redirect(url_for("index"))

    return render_template("adicionar.html")

@app.route("/relatorio")
def relatorio():
    if "usuario" not in session:
        return redirect(url_for("login"))

    transacoes = buscar_transacoes()

    csv = "ID,Descrição,Categoria,Tipo,Valor,Data\n"

    for t in transacoes:
        csv += f"{t[0]},{t[1]},{t[2]},{t[3]},{t[4]},{t[5]}\n"

    return Response(
        csv,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=relatorio_financeiro.csv"}
    )

@app.route("/usuarios")
def usuarios():
    if "usuario" not in session:
        return redirect(url_for("login"))

    if session.get("tipo") != "admin":
        return redirect(url_for("index"))

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("SELECT id, nome, email, tipo FROM usuarios")
    lista_usuarios = cursor.fetchall()

    conexao.close()

    return render_template("usuarios.html", usuarios=lista_usuarios)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    criar_banco()
    app.run(debug=True)