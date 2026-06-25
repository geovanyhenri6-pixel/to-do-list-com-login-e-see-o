from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "roku_massa_dmais"

def criar_tabelas():
    conexao = sqlite3.connect("banco.db")
    cursor = conexao.cursor()

    cursor.execute("""CREATE TABLE IF NOT EXISTS user(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                senha TEXT NOT NULL)""")

    cursor.execute("""CREATE TABLE IF NOT EXISTS tarefas(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   id_user INTEGER,
                   tarefa TEXT NOT NULL)""")

    conexao.commit()
    conexao.close()

#-------------------- Home -----------------------------
@app.route('/', methods=['GET','POST'])
def home():
    return render_template('home.html')

#-------------------- Cadastro -------------------------
@app.route('/cadastro', methods=['GET','POST'])
def cadastro():

    if request.method == "POST":
        conexao = sqlite3.connect("banco.db")
        cursor = conexao.cursor()

        novo_nome  = request.form.get('novo_nome').strip()
        novo_email = request.form.get('novo_email').strip()
        novo_senha = request.form.get('novo_senha').strip()

        if novo_nome == "" or novo_email == "" or novo_senha == "":
            conexao.close()
            
            return render_template('cadastro.html', erro="Os campos não podem estar em branco.")

        cursor.execute("""SELECT * FROM user WHERE email = ?""", (novo_email,))
        verif_email = cursor.fetchone()

        if verif_email:
            conexao.close()
            return render_template('cadastro.html', erro="Email já cadastrado.")
        senha_hash = generate_password_hash(novo_senha)
        
        cursor.execute("""INSERT INTO user(nome, email, senha) VALUES (?, ?, ?)""", (novo_nome, novo_email, senha_hash))
        session["user_id"] = cursor.lastrowid
        
        conexao.commit()
        conexao.close()
        return redirect(url_for('lista'))

    return render_template('cadastro.html')

#--------------------- Login ---------------------------
@app.route('/login', methods=['GET','POST'])
def login():

    if request.method == "POST":
        conexao = sqlite3.connect("banco.db")
        cursor = conexao.cursor()

        email = request.form.get('email').strip()
        senha = request.form.get('senha').strip()

        if email == "" or senha == "":
            conexao.close()
            return render_template('login.html', erro="Os campos não podem estar em branco.")

        cursor.execute("""SELECT * FROM user WHERE email = ?""", (email,))
        verif_login = cursor.fetchone()
        
        if verif_login:
            if check_password_hash(verif_login[3], senha):
                session["user_id"] = verif_login[0]
                conexao.close()
                return redirect(url_for('lista'))
            else:
                conexao.close()
                return render_template('login.html', erro="Senha inválida.")
        else:
            conexao.close()
            return render_template('login.html', erro="Email ainda não cadastrado.")
        
    return render_template('login.html')

#--------------------- Lista ---------------------------
@app.route('/lista', methods=['GET','POST'])
def lista():

    if session.get("user_id") is None:
        return redirect(url_for("login"))

    user_id = session ["user_id"]

    conexao = sqlite3.connect("banco.db")
    cursor = conexao.cursor()

    if request.method == "POST":
        nova_tarefa = request.form.get('tarefas')
        if nova_tarefa and nova_tarefa.strip() != "":
            cursor.execute("""INSERT INTO tarefas(id_user, tarefa) VALUES (?, ?)""",
                           (user_id, nova_tarefa.strip(),))
            conexao.commit()
    cursor.execute("""SELECT * FROM tarefas WHERE id_user = ?""",
                   (user_id,))
    
    todas_tarefas = cursor.fetchall()

    conexao.commit()
    conexao.close()
    return render_template('lista.html', tarefas=todas_tarefas)

#------------------------- Deletar tarefa ------------------------

@app.route('/deletar/', methods=['GET', 'POST'])
def deletar(id_tarefa):
    if session.get("user_id") is None:
        return redirect(url_for('login'))
    
    conexao = sqlite3.connect('banco.db')
    cursor = conexao.cursor()

    cursor.execute("""DELETE FROM tarefas WHERE id = ? AND user_id = ?""",
                   (id_tarefa, session['user_id']))
    conexao.commit
    conexao.close()
    return redirect(url_for('lista'))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

if __name__ == '__main__':
    criar_tabelas()
    app.run(debug=True)