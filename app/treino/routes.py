import re
from datetime import date, datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy.orm import contains_eager, joinedload

from ..extensions import db
from ..models import Exercicio, GrupoMuscular, Rotina, RotinaDia, RotinaExercicio, Serie, Treino
from ..models.treino import DIAS_SEMANA, TIPOS_TREINO

bp = Blueprint("treino", __name__, url_prefix="/treino")

OPCOES = [
    ("treino.index", "Hoje"),
    ("treino.registrar", "Registrar"),
    ("treino.rotinas", "Rotinas"),
    ("treino.exercicios", "Exercícios"),
    ("treino.historico", "Histórico"),
]


@bp.context_processor
def opcoes_da_aba():
    return {"aba": "Treino", "opcoes": OPCOES}


def _exercicios_disponiveis():
    return (Exercicio.query.join(Exercicio.grupo).options(contains_eager(Exercicio.grupo))
            .filter((Exercicio.usuario_id.is_(None)) | (Exercicio.usuario_id == current_user.id))
            .order_by(GrupoMuscular.nome, Exercicio.nome).all())


def _rotina_do_usuario(rotina_id):
    rotina = Rotina.query.filter_by(id=rotina_id, usuario_id=current_user.id).first()
    if rotina is None:
        abort(404)
    return rotina


@bp.route("/")
@login_required
def index():
    hoje = date.today()
    treinos_recentes = (Treino.query.filter_by(usuario_id=current_user.id)
                        .options(joinedload(Treino.series).joinedload(Serie.exercicio))
                        .order_by(Treino.data.desc(), Treino.id.desc()).limit(5).all())
    rotinas = Rotina.query.filter_by(usuario_id=current_user.id).options(
        joinedload(Rotina.dias), joinedload(Rotina.itens).joinedload(RotinaExercicio.exercicio)
    ).order_by(Rotina.nome).all()
    rotina_de_hoje = next((r for r in rotinas if any(d.dia_semana == hoje.weekday() for d in r.dias)), None)
    return render_template("treino/hoje.html", hoje=hoje, treinos=treinos_recentes,
                           rotina_de_hoje=rotina_de_hoje)


@bp.route("/registrar", methods=["GET", "POST"])
@login_required
def registrar():
    exercicios = _exercicios_disponiveis()
    rotinas = Rotina.query.filter_by(usuario_id=current_user.id).order_by(Rotina.nome).all()
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()[:60]
        tipo = request.form.get("tipo", "Outro")
        data_texto = request.form.get("data", "")
        rotina_id = request.form.get("rotina_id", type=int)
        try:
            data_treino = datetime.strptime(data_texto, "%Y-%m-%d").date() if data_texto else date.today()
        except ValueError:
            data_treino = None
        rotina = Rotina.query.filter_by(id=rotina_id, usuario_id=current_user.id).first() if rotina_id else None
        if rotina_id and rotina is None:
            flash("A rotina selecionada não é válida.", "erro")
        elif data_treino is None:
            flash("Informe uma data válida.", "erro")
        else:
            ids = request.form.getlist("exercicio_id")
            cargas = request.form.getlist("cargas")
            repeticoes = request.form.getlist("repeticoes")
            series_pendentes = []
            erro = None
            for i, exercicio_texto in enumerate(ids):
                if not exercicio_texto:
                    continue
                exercicio = Exercicio.query.filter_by(id=int(exercicio_texto)).filter(
                    (Exercicio.usuario_id.is_(None)) | (Exercicio.usuario_id == current_user.id)
                ).first()
                if not exercicio:
                    erro = "Um dos exercícios selecionados não está disponível."
                    break
                try:
                    carga_lista = [float(v.strip().replace(",", ".")) for v in cargas[i].split(",") if v.strip()]
                    reps_lista = [int(v.strip()) for v in repeticoes[i].split(",") if v.strip()]
                    if not carga_lista or len(carga_lista) != len(reps_lista):
                        raise ValueError
                    if any(c < 0 for c in carga_lista) or any(r < 1 for r in reps_lista):
                        raise ValueError
                except (ValueError, IndexError):
                    erro = f"Confira carga e repetições do exercício {exercicio.nome}. Use valores separados por vírgula, um por série."
                    break
                series_pendentes.extend((exercicio, n, carga, reps) for n, (carga, reps) in enumerate(zip(carga_lista, reps_lista), 1))
            if erro:
                flash(erro, "erro")
            elif not series_pendentes:
                flash("Adicione pelo menos um exercício com uma série completa.", "erro")
            else:
                treino = Treino(usuario_id=current_user.id, rotina=rotina, data=data_treino,
                                nome=nome or (rotina.nome if rotina else "Treino livre"),
                                tipo=tipo if tipo in TIPOS_TREINO else "Outro")
                treino.series = [Serie(exercicio=ex, numero=num, carga_kg=carga, repeticoes=reps)
                                 for ex, num, carga, reps in series_pendentes]
                db.session.add(treino)
                db.session.commit()
                flash("Treino registrado com sucesso.", "ok")
                return redirect(url_for("treino.detalhe", treino_id=treino.id))
    rotinas_json = {str(r.id): [{"id": i.exercicio_id} for i in r.itens] for r in rotinas}
    return render_template("treino/registrar.html", exercicios=exercicios, rotinas=rotinas,
                           rotinas_json=rotinas_json, tipos=TIPOS_TREINO, hoje=date.today())


@bp.route("/rotinas", methods=["GET"])
@login_required
def rotinas():
    itens = Rotina.query.filter_by(usuario_id=current_user.id).options(
        joinedload(Rotina.dias), joinedload(Rotina.itens).joinedload(RotinaExercicio.exercicio)
    ).order_by(Rotina.nome).all()
    return render_template("treino/rotinas.html", rotinas=itens)


@bp.route("/rotinas/nova", methods=["GET", "POST"])
@login_required
def nova_rotina():
    exercicios = _exercicios_disponiveis()
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()[:60]
        tipo = request.form.get("tipo", "Outro")
        dias = sorted({int(d) for d in request.form.getlist("dias") if d.isdigit() and 0 <= int(d) <= 6})
        ids = request.form.getlist("exercicio_id")
        selecionados = []
        erro = None
        for i, exercicio_id in enumerate(ids):
            if not exercicio_id:
                continue
            ex = Exercicio.query.filter_by(id=int(exercicio_id)).filter(
                (Exercicio.usuario_id.is_(None)) | (Exercicio.usuario_id == current_user.id)
            ).first()
            try:
                series = int(request.form.getlist("series_alvo")[i])
                reps_min = int(request.form.getlist("reps_min")[i])
                reps_max = int(request.form.getlist("reps_max")[i])
                if not ex or not 1 <= series <= 20 or not 1 <= reps_min <= reps_max <= 100:
                    raise ValueError
            except (ValueError, IndexError):
                erro = "Confira os exercícios, séries e faixa de repetições da rotina."
                break
            selecionados.append((ex, series, reps_min, reps_max))
        if not nome:
            erro = "Dê um nome para a rotina."
        elif not selecionados:
            erro = "Adicione pelo menos um exercício à rotina."
        if erro:
            flash(erro, "erro")
        else:
            rotina = Rotina(usuario_id=current_user.id, nome=nome,
                            tipo=tipo if tipo in TIPOS_TREINO else "Outro")
            rotina.dias = [RotinaDia(dia_semana=d) for d in dias]
            rotina.itens = [RotinaExercicio(exercicio=ex, ordem=i, series_alvo=s, reps_min=mi, reps_max=ma)
                            for i, (ex, s, mi, ma) in enumerate(selecionados, 1)]
            db.session.add(rotina)
            db.session.commit()
            flash("Rotina criada.", "ok")
            return redirect(url_for("treino.rotinas"))
    return render_template("treino/nova_rotina.html", exercicios=exercicios,
                           dias_semana=DIAS_SEMANA, tipos=TIPOS_TREINO)


@bp.post("/rotinas/<int:rotina_id>/excluir")
@login_required
def excluir_rotina(rotina_id):
    rotina = _rotina_do_usuario(rotina_id)
    if rotina.treinos:
        flash("Esta rotina já está vinculada a treinos registrados e não pode ser excluída.", "erro")
    else:
        db.session.delete(rotina)
        db.session.commit()
        flash("Rotina excluída.", "ok")
    return redirect(url_for("treino.rotinas"))


@bp.route("/exercicios", methods=["GET", "POST"])
@login_required
def exercicios():
    grupos = GrupoMuscular.query.order_by(GrupoMuscular.nome).all()
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()[:80]
        equipamento = request.form.get("equipamento", "").strip()[:40]
        grupo = GrupoMuscular.query.filter_by(id=request.form.get("grupo_id", type=int)).first()
        if not nome or not grupo:
            flash("Informe o nome e o grupo muscular do exercício.", "erro")
        elif Exercicio.query.filter_by(nome=nome, usuario_id=current_user.id).first():
            flash("Você já cadastrou um exercício com esse nome.", "erro")
        else:
            db.session.add(Exercicio(nome=nome, equipamento=equipamento or None,
                                     grupo=grupo, usuario_id=current_user.id))
            db.session.commit()
            flash("Exercício adicionado ao seu catálogo.", "ok")
            return redirect(url_for("treino.exercicios"))
    lista = _exercicios_disponiveis()
    return render_template("treino/exercicios.html", exercicios=lista, grupos=grupos)


@bp.route("/historico")
@login_required
def historico():
    treinos = (Treino.query.filter_by(usuario_id=current_user.id)
               .options(joinedload(Treino.series).joinedload(Serie.exercicio), joinedload(Treino.rotina))
               .order_by(Treino.data.desc(), Treino.id.desc()).all())
    return render_template("treino/historico.html", treinos=treinos)


@bp.route("/historico/<int:treino_id>")
@login_required
def detalhe(treino_id):
    treino = (Treino.query.filter_by(id=treino_id, usuario_id=current_user.id)
              .options(joinedload(Treino.series).joinedload(Serie.exercicio)).first_or_404())
    por_exercicio = {}
    for serie in treino.series:
        por_exercicio.setdefault(serie.exercicio, []).append(serie)
    return render_template("treino/detalhe.html", treino=treino, por_exercicio=por_exercicio)


@bp.post("/historico/<int:treino_id>/excluir")
@login_required
def excluir_treino(treino_id):
    treino = Treino.query.filter_by(id=treino_id, usuario_id=current_user.id).first_or_404()
    db.session.delete(treino)
    db.session.commit()
    flash("Treino removido.", "ok")
    return redirect(url_for("treino.historico"))


def interpretar_texto(texto):
    """Lê linhas como 'Supino reto: 60x10, 60x8'. Devolve (series_por_exercicio, erro)."""
    disponiveis = {e.nome.strip().lower(): e for e in _exercicios_disponiveis()}
    resultado = []
    for numero_linha, linha in enumerate(texto.splitlines(), 1):
        linha = linha.strip()
        if not linha:
            continue
        nome, separador, resto = linha.partition(":")
        if not separador:
            return None, f"Linha {numero_linha}: use o formato 'exercício: 60x10, 60x8'."
        exercicio = disponiveis.get(nome.strip().lower())
        if exercicio is None:
            return None, f"Linha {numero_linha}: exercício '{nome.strip()}' não encontrado no catálogo."
        series = []
        for parte in resto.split(","):
            parte = parte.strip().lower().replace(",", ".")
            if not parte:
                continue
            m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(?:kg)?\s*x\s*(\d+)", parte)
            if not m or int(m.group(2)) < 1:
                return None, f"Linha {numero_linha}: não entendi a série '{parte}'. Use carga x repetições, ex.: 60x10."
            series.append((float(m.group(1)), int(m.group(2))))
        if not series:
            return None, f"Linha {numero_linha}: informe pelo menos uma série."
        resultado.append((exercicio, series))
    return resultado, None


@bp.route("/registrar/texto", methods=["GET", "POST"])
@login_required
def texto():
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()[:60]
        itens, erro = interpretar_texto(request.form.get("texto", ""))
        if erro:
            flash(erro, "erro")
        elif not itens:
            flash("Digite pelo menos um exercício.", "erro")
        else:
            treino = Treino(usuario_id=current_user.id, data=date.today(), nome=nome or "Treino livre", tipo="Outro")
            treino.series = [Serie(exercicio=ex, numero=n, carga_kg=c, repeticoes=r)
                             for ex, series in itens for n, (c, r) in enumerate(series, 1)]
            db.session.add(treino)
            db.session.commit()
            flash("Treino registrado com sucesso.", "ok")
            return redirect(url_for("treino.detalhe", treino_id=treino.id))
    return render_template("treino/texto.html", ativo="treino.registrar")
