from flask import Blueprint, render_template, redirect, url_for, session, request, jsonify, flash, current_app
from models import db
import re
import base64
from PIL import Image
import io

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

    # Converte a foto para base64 para ser exibida no HTML
    foto_base64 = None
    # Define o prefixo correto para a imagem que vem do banco (BMP)
    foto_prefixo = "data:image/bmp;base64,"
    if transacionadores.get("TraFoto"):
        foto_base64 = base64.b64encode(transacionadores["TraFoto"]).decode('utf-8')

    # Se for GET, exibe o formulário
    dependentes = db.get_dependentes_transacionador(tra_id)
    graus_parentesco = db.get_graus_parentesco()

    # Se for POST, atualiza e redireciona
    if request.method == "POST":
        # --- INÍCIO: Bloco de depuração para o tamanho da requisição ---
        tamanho_requisicao = request.content_length
        print(f"DEBUG: Tamanho da requisição para /editar/{tra_id}: {tamanho_requisicao} bytes")
        # --- FIM: Bloco de depuração ---

        # Coleta todos os dados do formulário para repopular em caso de erro
        form_data = {
            "inputCelular": request.form.get("inputCelular", ""),
            "inputTelefoneFixo": request.form.get("inputTelefoneFixo", ""),
            "inputEmail": request.form.get("inputEmail", "").strip(),
            "inputCep": request.form.get("inputCep", ""),
            "inputEstado": request.form.get("inputEstado", ""),
            "inputCidade": request.form.get("inputCidade", ""),
            "inputEstadoCod": request.form.get("inputEstadoCod", ""),
            "inputMunicipioCod": request.form.get("inputMunicipioCod", ""),
            "inputBairro": request.form.get("inputBairro", "").strip(),
            "inputRua": request.form.get("inputRua", "").strip(),
            "inputNumero": request.form.get("inputNumero", "").strip(),
            "inputComplemento": request.form.get("inputComplemento", "").strip(),
            "checkSemNumero": request.form.get("checkSemNumero") == 'on',
            "foto_base64_completo": request.form.get("hiddenFoto")
        }

        # --- INÍCIO: Bloco de teste sem foto ---
        # A validação e o processamento da foto foram comentados para o teste.
        # if not form_data["foto_base64_completo"]:
        #     flash("É obrigatório enviar uma nova foto para o cadastro.", "warning")
        #     return render_template("editar.html", transacionadores=transacionadores, form_data=form_data, dependentes=dependentes, graus_parentesco=graus_parentesco, foto_base64=foto_base64, foto_prefixo=foto_prefixo)

        # hidden_foto = request.form.get("hiddenFoto")
        foto_binaria = None

        # def reduzir_imagem(img, max_lado=512):
        #     largura, altura = img.size
        #     maior = max(largura, altura)

        #     if maior <= max_lado:
        #         return img  # já está num tamanho adequado

        #     fator = maior / max_lado
        #     nova_largura = int(largura / fator)
        #     nova_altura = int(altura / fator)

        #     return img.resize((nova_largura, nova_altura), Image.LANCZOS)

        # def converter_para_bmp(bytes_img):
        #     img = Image.open(io.BytesIO(bytes_img)).convert("RGB")

        #     # REDIMENSIONA antes de converter
        #     img = reduzir_imagem(img, max_lado=512)

        #     buffer = io.BytesIO()
        #     img.save(buffer, format="BMP")
        #     return buffer.getvalue()

        # # Usuário enviou uma nova foto (redimensionada como JPEG pelo JS)
        # if hidden_foto and hidden_foto.startswith('data:image/jpeg'):
        #     try:
        #         base64_data = hidden_foto.split(',')[1]
        #         imagem_original = base64.b64decode(base64_data)
        #         foto_binaria = converter_para_bmp(imagem_original)
        #     except (base64.binascii.Error, Image.UnidentifiedImageError):
        #         flash("O arquivo de imagem enviado é inválido.", "danger")
        #         return render_template("editar.html", transacionadores=transacionadores, form_data=form_data, dependentes=dependentes, graus_parentesco=graus_parentesco, foto_base64=foto_base64, foto_prefixo=foto_prefixo)
        # --- FIM: Bloco de teste sem foto ---

        # Telefone
        raw_celular = request.form.get("inputCelular", "")
        raw_fixo = request.form.get("inputTelefoneFixo", "")

        # Remove tudo que não é número
        celular = apenas_numeros(raw_celular)
        fixo = apenas_numeros(raw_fixo)

        if not celular and not fixo:
            flash("Informe pelo menos um telefone (fixo ou celular).", "danger")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data, dependentes=dependentes, graus_parentesco=graus_parentesco)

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
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data, dependentes=dependentes, graus_parentesco=graus_parentesco)

        if fixo and fixo_normalizado is None:
            flash("Telefone fixo inválido. Informe DDD + número.", "danger")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data, dependentes=dependentes, graus_parentesco=graus_parentesco)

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
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data, dependentes=dependentes, graus_parentesco=graus_parentesco)

        # Bloqueia domínio cooperja
        if email.endswith("@cooperja") or email.endswith("@cooperja.com") or "@cooperja." in email:
            flash("Emails @cooperja não são permitidos.", "danger")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data, dependentes=dependentes, graus_parentesco=graus_parentesco)

        # Validação simples de formato
        email_regex = r"^[^@]+@[^@]+\.[^@]+$"
        if not re.match(email_regex, email):
            flash("E-mail inválido.", "danger")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data, dependentes=dependentes, graus_parentesco=graus_parentesco)
        
        # Validação de caracteres especiais
        if re.search(r'[<>\s\'"]', email):
            flash("Caractere inválido no e-mail.", "danger")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data, dependentes=dependentes, graus_parentesco=graus_parentesco)


        # Endereço
        cep = apenas_numeros(request.form.get("inputCep"))
        # Validação do CEP
        if not cep or len(cep) != 8:
            flash("CEP inválido. Informe um CEP com 8 dígitos.", "danger")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data, dependentes=dependentes, graus_parentesco=graus_parentesco)
        
        estado_cod = request.form.get("inputEstadoCod")
        municipio_cod = request.form.get("inputMunicipioCod")
        # Validação se município e estado existem no retorno do CEP
        valida = db.get_cep(cep)
        if not valida or str(valida.uf) != str(estado_cod) or str(valida.municipioCodigo) != str(municipio_cod):
            flash("Dados de CEP inconsistentes.", "danger")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data, dependentes=dependentes, graus_parentesco=graus_parentesco)

        
        bairro = request.form.get("inputBairro", "").strip()
        if not bairro or len(bairro) > 40:
            flash("Preencha bairro com no máximo 40 caracteres.")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data, dependentes=dependentes, graus_parentesco=graus_parentesco)
        
        rua = request.form.get("inputRua", "").strip()
        if not rua or len(rua) > 50:
            flash("Preencha rua com no máximo 50 caracteres")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data, dependentes=dependentes, graus_parentesco=graus_parentesco)
        
        # Lógica para o campo Número (com checkbox "S/N")
        sem_numero_checked = request.form.get("checkSemNumero") == 'on'
        if sem_numero_checked:
            numero = "S/N"
        else:
            numero = request.form.get("inputNumero", "").strip()
            if not numero or len(numero) > 6:
                flash("Preencha o campo Número com até 6 dígitos ou marque 'Sem número'.", "danger")
                return render_template("editar.html", transacionadores=transacionadores, form_data=form_data, dependentes=dependentes, graus_parentesco=graus_parentesco)


        complemento = request.form.get("inputComplemento", "").strip()
        if len(complemento) > 15:
            flash("Complemento não pode ultrapassar 15 caracteres.")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data, dependentes=dependentes, graus_parentesco=graus_parentesco)
        
        proibidos = r'[<>"]'
        if re.search(proibidos, bairro + rua + numero + (complemento or "")):
            flash("Caractere inválido no endereço.", "danger")
            return render_template("editar.html", transacionadores=transacionadores, form_data=form_data, dependentes=dependentes, graus_parentesco=graus_parentesco)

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

        # --- INÍCIO: Bloco de teste sem foto ---
        # # Verifica alteração na FOTO (adição, remoção ou troca)
        # foto_original_db = transacionadores.get("TraFoto")
        # if foto_original_db != foto_binaria:
        #     # Se não havia foto antes, foi uma adição. Caso contrário, foi uma troca.
        #     if not foto_original_db:
        #         alteracoes.append("Alterado campo FOTO: Nova foto adicionada.")
        #     else:
        #         alteracoes.append("Alterado campo FOTO: Foto trocada.")
        # --- FIM: Bloco de teste sem foto ---
        try:
            # Pegar usuário logado
            usuario = session.get("consultor_usuario")

            # Atualiza no banco
            db.atualiza_cadastro(tra_id, novo_TraFone, novo_TraCelular, email, usuario, foto_binaria)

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
            if current_app.config['DEBUG']:
                flash(f"DEBUG: {e}", "danger")

    return render_template(
        "editar.html", 
        transacionadores=transacionadores, 
        dependentes=dependentes, 
        graus_parentesco=graus_parentesco,
        foto_base64=foto_base64, 
        foto_prefixo=foto_prefixo
    )
    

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


@editar_bp.route("/dependentes/adicionar/<int:tra_id>", methods=["POST"])
def adicionar_dependente(tra_id):
    if "consultor_id" not in session:
        return jsonify({"sucesso": False, "mensagem": "Sessão expirada."}), 401

    try:
        nome = request.form.get("nome")
        parentesco = request.form.get("parentesco")
        if not nome or not parentesco:
            return jsonify({"sucesso": False, "mensagem": "Nome e parentesco são obrigatórios."}), 400

        novo_dep_cod = db.inserir_dependente(tra_id, nome, parentesco)
        return jsonify({"sucesso": True, "mensagem": "Dependente adicionado com sucesso!", "dependente": {"DepCod": novo_dep_cod, "DepNom": nome, "DepGrauParente": parentesco}})
    except Exception as e:
        return jsonify({"sucesso": False, "mensagem": f"Erro ao adicionar dependente: {e}"}), 500


@editar_bp.route("/dependentes/editar/<int:tra_id>/<int:dep_cod>", methods=["POST"])
def editar_dependente(tra_id, dep_cod):
    if "consultor_id" not in session:
        return jsonify({"sucesso": False, "mensagem": "Sessão expirada."}), 401

    try:
        nome = request.form.get("nome")
        parentesco = request.form.get("parentesco")
        if not nome or not parentesco:
            return jsonify({"sucesso": False, "mensagem": "Nome e parentesco são obrigatórios."}), 400

        db.atualizar_dependente(tra_id, dep_cod, parentesco)
        # O nome não é mais editável, então retornamos o nome que já estava no formulário
        return jsonify({"sucesso": True, "mensagem": "Dependente atualizado com sucesso!", "dependente": {"DepCod": dep_cod, "DepNom": nome, "DepGrauParente": parentesco}})
    except Exception as e:
        return jsonify({"sucesso": False, "mensagem": f"Erro ao atualizar dependente: {e}"}), 500


@editar_bp.route("/dependentes/excluir/<int:tra_id>/<int:dep_cod>", methods=["POST"])
def excluir_dependente(tra_id, dep_cod):
    if "consultor_id" not in session:
        return jsonify({"sucesso": False, "mensagem": "Sessão expirada."}), 401

    try:
        db.excluir_dependente(tra_id, dep_cod)
        return jsonify({"sucesso": True, "mensagem": "Dependente excluído com sucesso!"})
    except Exception as e:
        return jsonify({"sucesso": False, "mensagem": f"Erro ao excluir dependente: {e}"}), 500
