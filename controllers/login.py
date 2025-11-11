from flask import Blueprint, render_template, request, redirect, url_for, session
from models import db

login_bp = Blueprint("login_bp", __name__)

@login_bp.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form["usuario"]
        senha = request.form["senha"]
        user = db.get_usuario(usuario, senha)
        if user:
            session["consultor_id"] = user[0]
            session["consultor_nome"] = user[1]
            session["consultor_usuario"] = user[2]
            session["perfil_id"] = user[4]
            return redirect(url_for("associados_bp.associados"))
        else:
            return render_template("login.html", erro="Usuário ou senha inválidos.")
    return render_template("login.html")


@login_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login_bp.login"))
