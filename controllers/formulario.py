from flask import Blueprint, render_template, redirect, url_for, request, flash


formulario_bp = Blueprint("formulario_bp", __name__)


@formulario_bp.route("/novarota", methods=["POST", "GET"])
def testes():
    if request.method == "POST":

        file = request.files['teste']

        if file.filename == '':
            print('Nenhum arquivo selecionado!')
            return redirect(request.url)
        if file:
            print(f"Arquivo recebido: {file.filename}")
            return redirect(url_for('formulario_bp.testes'))


    return render_template("testeFormulario.html")