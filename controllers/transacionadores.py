from flask import Blueprint, render_template, redirect, url_for, session, request
from models import db
from math import ceil

transacionadores_bp = Blueprint("transacionadores_bp", __name__)

# Filtro de pesquisa (tratando dicts e objetos)
def _get(a, field):
    # retorna string (lower) do campo, lidando com dicts e objetos
    if isinstance(a, dict):
        return str(a.get(field, "")).lower()
    return str(getattr(a, field, "") or "").lower()

@transacionadores_bp.route("/transacionadores")
def transacionadores():
    if "consultor_id" not in session:
        return redirect(url_for("login_bp.login"))

    consultor_id = session["consultor_id"]
    nome = session.get("consultor_nome", "")
    perfil_id = session.get("perfil_id", None)

    # Pega todos os transacionadores (lista normal)
    transacionadores = db.get_transacionadores_por_consultor(consultor_id, perfil_id) or []

    # Busca as datas da última atualização para todos os transacionadores
    datas_atualizacao = db.get_datas_ultima_atualizacao()

    # Adiciona a data da última atualização a cada transacionador
    for t in transacionadores:
        t['UltimaAtualizacao'] = datas_atualizacao.get(t['TraCod'])

    # Filtro de status
    filtro_status = request.args.get("selectStatus", "pendentes")

    # Determinar lista de atualizados
    if perfil_id in (9, 22): # Gerente ou Master
        atualizados = {t['TraCod'] for t in transacionadores if t.get('UltimaAtualizacao')}
    else:
        atualizados = db.get_transacionadores_atualizados_web_por_consultor(consultor_id)

    # Apenas pendentes
    if filtro_status == "pendentes":
        transacionadores = [
            t for t in transacionadores
            if t["TraCod"] not in atualizados
        ]

    # Apenas atualizados
    elif filtro_status == "atualizados":
        transacionadores = [
            t for t in transacionadores
            if t["TraCod"] in atualizados
        ]

    # Todos
    elif filtro_status == "todos":
        pass


    termo_busca = request.args.get("buscar", "").strip().lower()
    if termo_busca:
        # Divide em palavras
        termos = termo_busca.split()

        def combina(a):
        
            nome = _get(a, "TraNom")
            codigo = _get(a, "TraCod")

            # cada termo deve aparecer em nome ou código
            return all(
                t in nome or t in codigo
                for t in termos
            )
        
        transacionadores = [a for a in transacionadores if combina(a)]

    # Paginação
    page = request.args.get("page", 1, type=int)
    per_page = 20  # quantidade por página
    total = len(transacionadores)
    total_pages = ceil(total / per_page) if total > 0 else 1

    start = (page - 1) * per_page
    end = start + per_page
    transacionadores_page = transacionadores[start:end]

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
        "transacionadores.html",
        transacionadores=transacionadores_page,
        nome=nome,
        pagination=pagination,
        termo_busca=termo_busca,
        filtro_status=filtro_status
    )