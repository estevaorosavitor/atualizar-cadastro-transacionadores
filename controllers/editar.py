from flask import Blueprint, render_template, redirect, url_for, session, request, jsonify, flash
from models import db
from math import ceil
import re

editar_bp = Blueprint("editar_bp", __name__)

# Função para manter apenas números 
def apenas_numeros(valor):
    return re.sub(r'\D', '', valor or "")

@editar_bp.route("/associados/editar/<int:assoc_id>", methods=["POST", "GET"])
def editar(assoc_id):
    if "consultor_id" not in session:
        return redirect(url_for("login_bp.login"))
    
    consultor_id = session["consultor_id"]
    perfil_id = session.get("perfil_id")

    #  Verifica se o associado pertence à carteira do consultor logado
    if not db.verifica_associado_na_carteira(consultor_id, assoc_id, perfil_id):
        flash("Você não tem permissão para editar este associado.", "danger")
        return redirect(url_for("associados_bp.associados"))

    # Busca o associado pelo ID
    associado = db.get_associados_por_id(assoc_id)
    if not associado:
        flash("Associado não encontrado.", "danger")
        return redirect(url_for("associados_bp.associados"))

    # Se for POST, atualiza e redireciona
    if request.method == "POST":
        telefone = apenas_numeros(request.form.get("inputTelefone"))
        if not telefone or len(telefone) not in (10, 11):
            flash("Telefone inválido. Informe DDD + número com 8 ou 9 dígitos.", "danger")
            return redirect(request.url)
        email = request.form.get("inputEmail")

        try:
            db.atualiza_cadastro(assoc_id, telefone, email)
            flash("Cadastro atualizado com sucesso!", "success")
            return redirect(url_for("associados_bp.associados"))
        except Exception as e:
            flash(f"Erro ao atualizar: {e}", "danger")

    # Se for GET, exibe o formulário
    return render_template("editar.html", associado=associado)
