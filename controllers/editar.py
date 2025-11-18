from flask import Blueprint, render_template, redirect, url_for, session, request, jsonify, flash
from models import db
import re

editar_bp = Blueprint("editar_bp", __name__)

# Função para manter apenas números 
def apenas_numeros(valor):
    return re.sub(r'\D', '', valor or "")

@editar_bp.route("/transacionadores/editar/<int:tra_id>", methods=["POST", "GET"])
def editar(tra_id):
    if "consultor_id" not in session:
        return redirect(url_for("login_bp.login"))
    
    consultor_id = session["consultor_id"]
    perfil_id = session.get("perfil_id")

    #  Verifica se o associado pertence à carteira do consultor logado
    if not db.verifica_transacionadores_na_carteira(consultor_id, tra_id, perfil_id):
        flash("Você não tem permissão para editar este associado.", "danger")
        return redirect(url_for("transacionadores_bp.transacionadores"))

    # Busca o associado pelo ID
    transacionadores = db.get_transacionadores_por_id(tra_id)
    if not transacionadores:
        flash("Associado não encontrado.", "danger")
        return redirect(url_for("transacionadores_bp.transacionadores"))

    # Se for POST, atualiza e redireciona
    if request.method == "POST":
        # telefone
        telefone = apenas_numeros(request.form.get("inputTelefone"))
        if not telefone or len(telefone) not in (10, 11):
            flash("Telefone inválido. Informe DDD + número com 8 ou 9 dígitos.", "danger")
            return redirect(request.url)
        # Ajuste automático:
        # Se vier com 10 dígitos adiciona 0 no início
        if len(telefone) == 10:
            telefone = "0" + telefone
        
        # email
        email = request.form.get("inputEmail", "").strip().lower()

        # Valida tamanho
        if len(email) > 60:
            flash("O e-mail deve ter no máximo 60 caracteres.", "danger")
            return redirect(request.url)

        # Bloqueia domínio cooperja
        if email.endswith("@cooperja") or email.endswith("@cooperja.com") or "@cooperja." in email:
            flash("Emails @cooperja não são permitidos.", "danger")
            return redirect(request.url)

        # Validação simples de formato
        email_regex = r"^[^@]+@[^@]+\.[^@]+$"
        if not re.match(email_regex, email):
            flash("E-mail inválido.", "danger")
            return redirect(request.url)


        # Pegar valores antigos
        original_fone = transacionadores["TraFone"]
        original_email = transacionadores["TraEmail"]

        alteracoes = []

        # Verifica alteração no TELEFONE
        if (original_fone or "") != telefone:
            alteracoes.append(
                f"Alterado campo TELEFONE: Valor Original = {original_fone or ''}, Valor Novo = {telefone}"
            )

        # Verifica alteração no EMAIL
        if (original_email or "") != email:
            alteracoes.append(
                f"Alterado campo EMAIL: Valor Original = {original_email or ''}, Valor Novo = {email}"
            )

        try:
             # Atualiza no banco
            db.atualiza_cadastro(tra_id, telefone, email)

            # Pegar usuário logado
            usuario = session.get("consultor_usuario") 
            
            # Registra logs
            for alt in alteracoes:
                db.registrar_log_transacionador(tra_id, usuario, alt)

            flash("Cadastro atualizado com sucesso!", "success")
            return redirect(url_for("transacionadores_bp.transacionadores"))
        except Exception as e:
            flash(f"Erro ao atualizar: {e}", "danger")

    # Se for GET, exibe o formulário
    return render_template("editar.html", transacionadores=transacionadores)


@editar_bp.route("/buscar_cep", methods=["POST"])
def buscar_cep():
    cep = request.form.get("cep")

    dados = db.get_cep(cep)

    if not dados:
        return jsonify({"encontrado": False})

    return jsonify({
        "encontrado": True,
        "estado": dados.estado,
        "cidade": dados.municipioNome,
        "uf": dados.uf
    })
