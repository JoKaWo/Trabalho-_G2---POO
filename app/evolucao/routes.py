from collections import defaultdict
from datetime import date, timedelta

from flask import Blueprint, render_template, request
from flask_login import current_user, login_required
from sqlalchemy.orm import joinedload

from ..models import Exercicio, Serie, Treino

bp = Blueprint("evolucao", __name__, url_prefix="/evolucao")

OPCOES = [
    ("evolucao.index", "Resumo"),
    ("evolucao.exercicio", "Por exercício"),
]

bp.add_app_template_filter(lambda v, c=0: f"{v:.{c}f}".replace(".", ","), "n")


@bp.context_processor
def opcoes_da_aba():
    return {"aba": "Evolução", "opcoes": OPCOES}


def _um_rm(carga, reps):
    """Estimativa de 1RM pela fórmula de Epley."""
    return carga * (1 + reps / 30) if reps > 1 else carga


@bp.route("/")
@login_required
def index():
    treinos = (Treino.query.filter_by(usuario_id=current_user.id)
               .options(joinedload(Treino.series)).order_by(Treino.data).all())
    segunda_atual = date.today() - timedelta(days=date.today().weekday())
    semanas = [segunda_atual - timedelta(weeks=i) for i in range(7, -1, -1)]
    contagem = defaultdict(int)
    for t in treinos:
        contagem[t.data - timedelta(days=t.data.weekday())] += 1
    barras = [{"rotulo": s.strftime("%d/%m"), "valor": contagem.get(s, 0)} for s in semanas]
    maximo = max([b["valor"] for b in barras] + [1])
    return render_template(
        "evolucao/resumo.html",
        total_treinos=len(treinos),
        total_series=sum(len(t.series) for t in treinos),
        volume_total=sum(t.volume_total() for t in treinos),
        ultimos_30=sum(1 for t in treinos if (date.today() - t.data).days < 30),
        barras=barras, maximo=maximo,
        recentes=list(reversed(treinos))[:5],
    )


@bp.route("/exercicio")
@login_required
def exercicio():
    usados = (Exercicio.query.join(Serie).join(Treino)
              .filter(Treino.usuario_id == current_user.id).distinct().order_by(Exercicio.nome).all())
    escolhido = next((e for e in usados if e.id == request.args.get("id", type=int)), None)
    if escolhido is None and usados:
        escolhido = usados[0]
    sessoes = []
    if escolhido:
        series = (Serie.query.join(Treino)
                  .filter(Treino.usuario_id == current_user.id, Serie.exercicio_id == escolhido.id)
                  .options(joinedload(Serie.treino)).all())
        por_treino = defaultdict(list)
        for s in series:
            por_treino[s.treino].append(s)
        for treino in sorted(por_treino, key=lambda t: (t.data, t.id)):
            ss = por_treino[treino]
            sessoes.append({
                "data": treino.data,
                "melhor_carga": max(s.carga_kg or 0 for s in ss),
                "um_rm": max(_um_rm(s.carga_kg or 0, s.repeticoes) for s in ss),
                "volume": sum(s.volume() for s in ss),
                "series": len(ss),
            })
    # gráfico simples em SVG (largura 640 x altura 220)
    pontos = []
    if len(sessoes) >= 2:
        valores = [s["um_rm"] for s in sessoes]
        lo, hi = min(valores), max(valores)
        faixa = (hi - lo) or 1
        for i, s in enumerate(sessoes):
            pontos.append({"x": round(50 + i * (570 / (len(sessoes) - 1)), 1),
                           "y": round(180 - (s["um_rm"] - lo) / faixa * 150, 1),
                           "dica": f"{s['data'].strftime('%d/%m/%Y')}: 1RM estimado {s['um_rm']:.1f} kg"})
    grafico = {"pontos": pontos, "linha": " ".join(f"{p['x']},{p['y']}" for p in pontos),
               "min": min((s["um_rm"] for s in sessoes), default=0),
               "max": max((s["um_rm"] for s in sessoes), default=0)}
    return render_template("evolucao/exercicio.html", usados=usados, escolhido=escolhido,
                           sessoes=list(reversed(sessoes)), grafico=grafico)
