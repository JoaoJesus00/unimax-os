from flask import Flask, render_template, request
from datetime import datetime
import json
import os

app = Flask(__name__)

ARQUIVO_JSON = "ocorrencias.json"

def ler_ocorrencias():
    if os.path.exists(ARQUIVO_JSON):
        with open(ARQUIVO_JSON, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except:
                return []
    return []

def salvar_ocorrencias(dados):
    with open(ARQUIVO_JSON, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=4, ensure_ascii=False)


@app.route("/cadastrar", methods=["POST"])
def cadastrar():
    id = request.form.get("id")
    setor = request.form.get("setor")
    operador = request.form.get("operador")
    descricao = request.form.get("descricao")
    foto = request.files.get("foto")

    nome_arquivo = ""

    if foto:
        nome_arquivo = foto.filename
        caminho = os.path.join("static/uploads", nome_arquivo)
        foto.save(caminho)

    nova_ocorrencia = {
        "id": id,
        "setor": setor,
        "operador": operador,
        "descricao": descricao,
        "status": "Aberto",
        "tecnico": "",
        "acao": "",
        "foto": nome_arquivo,
        "data_abertura": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "data_fechamento": ""
    }

    dados = ler_ocorrencias()
    dados.append(nova_ocorrencia)
    salvar_ocorrencias(dados)

    return render_template(
        "resposta.html",
        titulo="Sucesso",
        mensagem="Ocorrência cadastrada com sucesso!",
        voltar="/operador"
    )


@app.route("/buscar", methods=["POST"])
def buscar():
    id_busca = request.form.get("id_busca")
    dados = ler_ocorrencias()

    for ocorrencia in dados:
        if ocorrencia["id"] == id_busca:
            return render_template(
                "resultado_busca.html",
                ocorrencia=ocorrencia
            )

    return render_template(
        "resultado_busca.html",
        ocorrencia=None
    )

@app.route("/fechar", methods=["POST"])
def fechar():
    id = request.form.get("id")
    tecnico = request.form.get("tecnico")
    acao = request.form.get("acao")

    dados = ler_ocorrencias()

    for ocorrencia in dados:
        if ocorrencia["id"] == id:
            ocorrencia["tecnico"] = tecnico
            ocorrencia["acao"] = acao
            ocorrencia["status"] = "Fechado"
            ocorrencia["data_fechamento"] = datetime.now().strftime("%d/%m/%Y %H:%M")
            salvar_ocorrencias(dados)

            return render_template(
                "resposta.html",
                titulo="Sucesso",
                mensagem="Ocorrência fechada com sucesso!",
                voltar="/coordenador"
            )

    return render_template(
        "resposta.html",
        titulo="Erro",
        mensagem="Ocorrência não encontrada.",
        voltar="/coordenador"
    )

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/operador")
def operador():
    return render_template("operador.html")

@app.route("/coordenador")
def coordenador():
    return render_template("coordenador.html")

@app.route("/consulta")
def consulta():
    return render_template("consulta.html")

@app.route("/gerenciar", methods=["POST"])
def gerenciar():
    id = request.form.get("id")
    dados = ler_ocorrencias()

    for ocorrencia in dados:
        if ocorrencia["id"] == id:
            return render_template(
                "gerenciar.html",
                ocorrencia=ocorrencia
            )

    return render_template(
        "resposta.html",
        titulo="Erro",
        mensagem="Ocorrência não encontrada.",
        voltar="/coordenador"
    )

@app.route("/historico", methods=["GET"])
def historico():
    filtro = request.args.get("status")
    dados = ler_ocorrencias()

    if filtro and filtro != "Todos":
        dados = [o for o in dados if o["status"] == filtro]

    return render_template(
        "historico.html",
        ocorrencias=dados,
        filtro=filtro if filtro else "Todos"
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)