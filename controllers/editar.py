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

        # Telefone
        raw_celular = request.form.get("inputCelular", "")
        raw_fixo = request.form.get("inputTelefoneFixo", "")

        # Remove tudo que não é número
        celular = apenas_numeros(raw_celular)
        fixo = apenas_numeros(raw_fixo)

        # Coleta todos os dados do formulário para repopular em caso de erro
        form_data = {
            "inputCelular": raw_celular,
            "inputTelefoneFixo": raw_fixo,
            "inputEmail": request.form.get("inputEmail", "").strip(),
            "inputCep": request.form.get("inputCep", ""),
            "inputEstado": request.form.get("inputEstado", ""),
            "inputCidade": request.form.get("inputCidade", ""),
            "inputEstadoCod": request.form.get("inputEstadoCod", ""),
            "inputMunicipioCod": request.form.get("inputMunicipioCod", ""),
            "inputBairro": request.form.get("inputBairro", "").strip(),
            "inputRua": request.form.get("inputRua", "").strip(),
            "inputNumero": request.form.get("inputNumero", "").strip(),
            "inputComplemento": request.form.get("inputComplemento", "").strip()
        }

        if not celular and not fixo:
            flash("Informe pelo menos um telefone (fixo ou celular).", "danger")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data)

        # Normalização
        def normalizar_telefone(fone):

            valor = fone

            if not valor:
                return ""

            # Se tiver exatamente 10 dígitos adicionar zero
            if len(valor) == 10:
                valor = "0" + valor

            # Aceita 10 ou 11 dígitos após ajustes
            if len(valor) not in (10, 11):
                return None

            return valor

        celular_normalizado = normalizar_telefone(celular)
        fixo_normalizado = normalizar_telefone(fixo)

        if celular and celular_normalizado is None:
            flash("Telefone celular inválido. Informe DDD + número.", "danger")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data)

        if fixo and fixo_normalizado is None:
            flash("Telefone fixo inválido. Informe DDD + número.", "danger")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data)

        novo_TraFone = ""
        novo_TraCelular = ""

        if celular_normalizado and not fixo_normalizado:
            # Somente celular gravar em TraFone
            novo_TraFone = celular_normalizado
            novo_TraCelular = ""
        elif fixo_normalizado and not celular_normalizado:
            # Somente fixo gravar em TraFone
            novo_TraFone = fixo_normalizado
            novo_TraCelular = ""
        else:
            # Dois telefones cada um no seu campo
            novo_TraFone = fixo_normalizado
            novo_TraCelular = celular_normalizado

        
        # email
        email = request.form.get("inputEmail", "").strip().lower()

        # Valida tamanho
        if len(email) > 60:
            flash("O e-mail deve ter no máximo 60 caracteres.", "danger")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data)

        # Bloqueia domínio cooperja
        if email.endswith("@cooperja") or email.endswith("@cooperja.com") or "@cooperja." in email:
            flash("Emails @cooperja não são permitidos.", "danger")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data)

        # Validação simples de formato
        email_regex = r"^[^@]+@[^@]+\.[^@]+$"
        if not re.match(email_regex, email):
            flash("E-mail inválido.", "danger")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data)
        
        # Validação de caracteres especiais
        if re.search(r'[<>\s\'"]', email):
            flash("Caractere inválido no e-mail.", "danger")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data)


        # Endereço
        cep = apenas_numeros(request.form.get("inputCep"))
        # Validação do CEP
        if not cep or len(cep) != 8:
            flash("CEP inválido. Informe um CEP com 8 dígitos.", "danger")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data)
        
        estado_cod = request.form.get("inputEstadoCod")
        municipio_cod = request.form.get("inputMunicipioCod")
        # Validação se município e estado existem no retorno do CEP
        valida = db.get_cep(cep)
        if not valida or str(valida.uf) != str(estado_cod) or str(valida.municipioCodigo) != str(municipio_cod):
            flash("Dados de CEP inconsistentes.", "danger")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data)

        
        bairro = request.form.get("inputBairro", "").strip()
        if not bairro or len(bairro) > 40:
            flash("Preencha bairro com no máximo 40 caracteres.")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data)
        
        rua = request.form.get("inputRua", "").strip()
        if not rua or len(rua) > 50:
            flash("Preencha rua com no máximo 50 caracteres")
            return redirect(request.url)
        
        numero = request.form.get("inputNumero", "").strip()
        if not numero or len(numero) > 6:
            flash("Preencha número com no máximo 6 caracteres.")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data)
        
        complemento = request.form.get("inputComplemento", "").strip()
        if len(complemento) > 15:
            flash("Complemento não pode ultrapassar 15 caracteres.")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data)
        
        proibidos = r'[<>"]'
        if re.search(proibidos, bairro + rua + numero + (complemento or "")):
            flash("Caractere inválido no endereço.", "danger")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data)

        # Pegar valores antigos
        original_fone = transacionadores["TraFone"]
        original_celular = transacionadores["TraCelular"]
        original_email = transacionadores["TraEmail"]

        alteracoes = []

        # Verifica alteração no TELEFONE
        if (original_fone or "") != novo_TraFone:
            alteracoes.append(
                f"Alterado campo TELEFONE: Valor Original = {original_fone or ''}, Valor Novo = {novo_TraFone}"
            )

        # Verifica alteração no TELEFONE
        if (original_celular or "") != novo_TraCelular:
            alteracoes.append(
                f"Alterado campo CELULAR: Valor Original = {original_celular or ''}, Valor Novo = {novo_TraCelular}"
            )

        # Verifica alteração no EMAIL
        if (original_email or "") != email:
            alteracoes.append(
                f"Alterado campo EMAIL: Valor Original = {original_email or ''}, Valor Novo = {email}"
            )

        try:
            # Pegar usuário logado
            usuario = session.get("consultor_usuario")

            # Atualiza no banco
            db.atualiza_cadastro(tra_id, novo_TraFone, novo_TraCelular, email, usuario)

            # Inserir dados de endereço
            db.inserir_dados_endereco(
                tra_cod=tra_id,
                usuario=usuario,
                cep=cep,
                estado=estado_cod,
                municipio=municipio_cod,
                bairro=bairro,
                rua=rua,
                numero=numero,
                complemento=complemento
            )


            # Registra logs
            for alt in alteracoes:
                db.registrar_log_transacionador(tra_id, usuario, alt)

            flash(f"Cadastro atualizado com sucesso!<br>{tra_id} - {transacionadores["TraNom"]}", "success")
            return redirect(url_for("transacionadores_bp.transacionadores"))
        except Exception as e:
            flash("Erro inesperado ao atualizar. Contate o TI.", "danger")
            #flash(f"{e}.", "danger")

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
        "uf": dados.uf,
        "municipioCodigo": dados.municipioCodigo
    })
