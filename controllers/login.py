from flask import Blueprint, render_template, request, redirect, url_for, session
from models import db

login_bp = Blueprint("login_bp", __name__)

@login_bp.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form["usuario"]
        senha = request.form["senha"]

        # verifica se o usuario tem acesso ao sistema
        user_data = db.get_usuario_acesso(usuario)
        if not user_data:
            return render_template("login.html", erro="Usuário sem permissão de acesso!")
        
        #verifica a autenticação
        user = db.get_usuario(usuario, senha)
        if not user:
            return render_template("login.html", erro="Usuário ou senha incorreto!")
        
        # login bem-sucedido
        session["consultor_id"] = user[0]
        session["consultor_nome"] = user[1]
        session["consultor_usuario"] = user[2]
        session["perfil_id"] = user[4]
        session["filial_cod"] = user[5]
        return redirect(url_for("transacionadores_bp.transacionadores"))
    
    return render_template("login.html")


@login_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login_bp.login"))
