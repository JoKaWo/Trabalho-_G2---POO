from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..extensions import db
from ..models import ItemAlimentar, Refeicao
from ..models.nutricao import NOMES_REFEICAO
from ..models.usuario import FASES, NIVEIS_ATIVIDADE
from ..peso.calculos import AnalisePeso
from ..peso.validacao import ler_data, ler_numero
from .calculos import MetasNutricao, sugerir_ajuste

bp = Blueprint("nutricao", __name__, url_prefix="/nutricao")

OPCOES = [
    ("nutricao.index", "Metas"),
    ("nutricao.diario", "Diário"),
    ("nutricao.ajuste", "Ajuste com IA"),
]

bp.add_app_template_filter(lambda v, c=0: f"{v:.{c}f}".replace(".", ","), "n")


@bp.context_processor
def opcoes_da_aba():
    return {"aba": "Nutrição", "opcoes": OPCOES}


@bp.route("/")
@login_required
def index():
    return render_template("nutricao/metas.html", metas=MetasNutricao(current_user),
                           fases=FASES, niveis=NIVEIS_ATIVIDADE)


@bp.post("/perfil")
@login_required
def salvar_perfil():
    sexo = request.form.get("sexo")
    nascimento = ler_data(request.form.get("data_nascimento", "").strip())
    altura = ler_numero(request.form.get("altura"))
    nivel = request.form.get("nivel_atividade", type=float)
    fase = request.form.get("fase")
    if sexo not in ("M", "F"):
        flash("Escolha o sexo.", "erro")
    elif nascimento is None or not 10 <= (date.today().year - nascimento.year) <= 100:
        flash("Informe uma data de nascimento válida.", "erro")
    elif altura is None or not 100 <= altura <= 250:
        flash("Informe a altura em cm, entre 100 e 250.", "erro")
    elif nivel not in NIVEIS_ATIVIDADE or fase not in FASES:
        flash("Escolha o nível de atividade e a fase.", "erro")
    else:
        current_user.sexo, current_user.data_nascimento = sexo, nascimento
        current_user.altura_cm, current_user.nivel_atividade, current_user.fase = altura, nivel, fase
        db.session.commit()
        flash("Perfil salvo.", "ok")
    return redirect(url_for("nutricao.index"))


def _data_da_pagina():
    texto = request.values.get("data", "").strip()
    return (ler_data(texto) if texto else None) or date.today()


@bp.route("/diario")
@login_required
def diario():
    dia = _data_da_pagina()
    refeicoes = (Refeicao.query.filter_by(usuario_id=current_user.id, data=dia)
                 .order_by(Refeicao.id).all())
    itens = [i for r in refeicoes for i in r.itens]
    totais = {c: sum(getattr(i, c) or 0 for i in itens) for c in ("kcal", "proteina_g", "carboidrato_g", "gordura_g")}
    return render_template("nutricao/diario.html", dia=dia, refeicoes=refeicoes, totais=totais,
                           metas=MetasNutricao(current_user), nomes=NOMES_REFEICAO, hoje=date.today())


@bp.post("/diario/item")
@login_required
def adicionar_item():
    dia = _data_da_pagina()
    nome_refeicao = request.form.get("refeicao")
    alimento = request.form.get("alimento", "").strip()[:80]
    valores = [ler_numero(request.form.get(c) or "0") for c in ("kcal", "proteina_g", "carboidrato_g", "gordura_g")]
    if nome_refeicao not in NOMES_REFEICAO or not alimento:
        flash("Escolha a refeição e informe o alimento.", "erro")
    elif any(v is None or v < 0 or v > 5000 for v in valores):
        flash("Calorias e macros precisam ser números entre 0 e 5000.", "erro")
    elif dia > date.today():
        flash("Não é possível lançar alimentos em data futura.", "erro")
    else:
        refeicao = Refeicao.query.filter_by(usuario_id=current_user.id, data=dia, nome=nome_refeicao).first()
        if refeicao is None:
            refeicao = Refeicao(usuario_id=current_user.id, data=dia, nome=nome_refeicao)
            db.session.add(refeicao)
        kcal, p, c, g = valores
        refeicao.itens.append(ItemAlimentar(
            alimento=alimento, quantidade=request.form.get("quantidade", "").strip()[:30] or None,
            kcal=kcal, proteina_g=p, carboidrato_g=c, gordura_g=g))
        db.session.commit()
        flash("Alimento adicionado.", "ok")
    return redirect(url_for("nutricao.diario", data=dia.isoformat()))


@bp.post("/diario/item/<int:item_id>/excluir")
@login_required
def excluir_item(item_id):
    item = (ItemAlimentar.query.join(Refeicao)
            .filter(ItemAlimentar.id == item_id, Refeicao.usuario_id == current_user.id).first_or_404())
    refeicao = item.refeicao
    dia = refeicao.data
    refeicao.itens.remove(item)  # delete-orphan apaga o item
    if not refeicao.itens:
        db.session.delete(refeicao)
    db.session.commit()
    flash("Alimento removido.", "ok")
    return redirect(url_for("nutricao.diario", data=dia.isoformat()))


@bp.route("/ajuste")
@login_required
def ajuste():
    analise = AnalisePeso(current_user.registros_peso)
    texto, kcal_extra, situacao = sugerir_ajuste(analise, current_user.meta_ativa)
    atual = MetasNutricao(current_user)
    nova = MetasNutricao(current_user, kcal_extra) if atual.completo else None
    return render_template("nutricao/ajuste.html", texto=texto, situacao=situacao, kcal_extra=kcal_extra,
                           atual=atual, nova=nova, meta=current_user.meta_ativa)
