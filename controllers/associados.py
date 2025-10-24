from flask import Blueprint, render_template, redirect, url_for, session, request, jsonify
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

@associados_bp.route("/associados/editar/<int:assoc_id>", methods=["POST"])
def editar(assoc_id):
    if "consultor_id" not in session:
        return jsonify({"success": False, "message": "Sessão expirada."})

    data = request.get_json()
    telefone = data.get("telefone")
    email = data.get("email")

    try:
        db.atualiza_cadastro(assoc_id, telefone, email)
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})
