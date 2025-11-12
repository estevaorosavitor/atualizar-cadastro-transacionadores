from flask import Blueprint, render_template, redirect, url_for, session, request, jsonify, flash
from models import db
from math import ceil
import re

associados_bp = Blueprint("associados_bp", __name__)

# Função para manter apenas números 
def apenas_numeros(valor):
    return re.sub(r'\D', '', valor or "")


@associados_bp.route("/associados")
def associados():
    if "consultor_id" not in session:
        return redirect(url_for("login_bp.login"))

    consultor_id = session["consultor_id"]
    nome = session.get("consultor_nome", "")
    perfil_id = session.get("perfil_id", None)

    # Pega todos os associados (lista normal)
    associados = db.get_associados_por_consultor(consultor_id, perfil_id) or []

    # Filtro de pesquisa (tratando dicts e objetos)
    def _get(a, field):
        # retorna string (lower) do campo, lidando com dicts e objetos
        if isinstance(a, dict):
            return str(a.get(field, "")).lower()
        return str(getattr(a, field, "") or "").lower()

    termo_busca = request.args.get("buscar", "").strip().lower()
    if termo_busca:
        associados = [
            a for a in associados
            if termo_busca in _get(a, "TraCod") or termo_busca in _get(a, "TraNom")
        ]

    # Paginação
    page = request.args.get("page", 1, type=int)
    per_page = 20  # quantidade por página
    total = len(associados)
    total_pages = ceil(total / per_page) if total > 0 else 1

    start = (page - 1) * per_page
    end = start + per_page
    associados_page = associados[start:end]

    # Define faixa de páginas visíveis
    start_page = max(1, page - 2)
    end_page = min(total_pages, page + 2)

    # Dicionário simples para o template
    pagination = {
        "page": page,
        "pages": total_pages,
        "has_prev": page > 1,
        "has_next": page < total_pages,
        "prev_num": page - 1,
        "next_num": page + 1,
        "start_page": start_page,
        "end_page": end_page
    }

    return render_template(
        "associados.html",
        associados=associados_page,
        nome=nome,
        pagination=pagination,
        termo_busca=termo_busca
    )


@associados_bp.route("/associados/editar/<int:assoc_id>", methods=["POST", "GET"])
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
        email = request.form.get("inputEmail")

        try:
            db.atualiza_cadastro(assoc_id, telefone, email)
            flash("Cadastro atualizado com sucesso!", "success")
            return redirect(url_for("associados_bp.associados"))
        except Exception as e:
            flash(f"Erro ao atualizar: {e}", "danger")

    # Se for GET, exibe o formulário
    return render_template("editar.html", associado=associado)
