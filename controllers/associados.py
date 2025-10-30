from flask import Blueprint, render_template, redirect, url_for, session, request, jsonify, flash
from models import db

associados_bp = Blueprint("associados_bp", __name__)

@associados_bp.route("/associados")
def associados():
    if "consultor_id" not in session:
        return redirect(url_for("login_bp.login"))

    consultor_id = session["consultor_id"]
    associados = db.get_associados_por_consultor(consultor_id)
    return render_template("associados.html",
                           associados=associados or [],
                           nome=session.get("consultor_nome", ""))

@associados_bp.route("/associados/editar/<int:assoc_id>", methods=["POST", "GET"])
def editar(assoc_id):
    if "consultor_id" not in session:
        return redirect(url_for("login_bp.login"))
    
    # Busca o associado pelo ID
    associado = db.get_associados_por_id(assoc_id)
    if not associado:
        flash("Associado não encontrado.", "danger")
        return redirect(url_for("associados_bp.associados"))
    
    # Se for POST, atualiza e redireciona
    if request.method == "POST":
        telefone = request.form.get("telefone")
        email = request.form.get("email")

        try:
            db.atualiza_cadastro(assoc_id, telefone, email)
            flash("Cadastro atualizado com sucesso!", "success")
            return redirect(url_for("associados_bp.associados"))
        except Exception as e:
            flash(f"Erro ao atualizar: {e}", "danger")

    # Se for GET, exibe o formulário
    return render_template("editar-associado.html", associado=associado)
