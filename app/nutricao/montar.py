"""Monta uma refeição a partir de alimentos digitados, usando o catálogo do banco (tabela alimento)."""
import re
import unicodedata

from ..models import Alimento

# Fatia do total de calorias do dia que cada refeição costuma ter
PARTE_DO_DIA = {"Café da manhã": 0.25, "Lanche da manhã": 0.10, "Almoço": 0.30, "Lanche da tarde": 0.10,
                "Pré-treino": 0.08, "Pós-treino": 0.10, "Jantar": 0.25, "Ceia": 0.05}

# Peso de cada categoria na divisão das calorias da refeição (vegetal fica fora: porção fixa)
PESO_CATEGORIA = {"proteina": 0.35, "carboidrato": 0.35, "laticinio": 0.15, "gordura": 0.12, "fruta": 0.12}
PORCAO_VEGETAL_G = 80

UNIDADES_GRAMAS = {"g", "gr", "grama", "gramas", "ml"}


def normalizar(texto):
    sem_acento = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sem_acento if unicodedata.category(c) != "Mn")


def _achar_alimento(parte, catalogo):
    """Devolve o alimento cujo nome/apelido aparece como palavra inteira em `parte` (o mais longo vence)."""
    melhor, tamanho = None, 0
    for alimento in catalogo:
        for nome in alimento.nomes_para_busca():
            n = normalizar(nome)
            if len(n) > tamanho and re.search(rf"(?<![a-z0-9]){re.escape(n)}(?![a-z0-9])", parte):
                melhor, tamanho = alimento, len(n)
    return melhor


def _quantidade_digitada(parte, alimento):
    """Se o texto traz quantidade ('3 ovos', '200g de arroz'), devolve os gramas; senão None."""
    m = re.match(r"^\s*(\d+(?:[.,]\d+)?)\s*(kg|[a-z]+)?\b", parte)
    if not m:
        return None
    numero = float(m.group(1).replace(",", "."))
    unidade = m.group(2) or ""
    if unidade == "kg":
        return numero * 1000
    if unidade in UNIDADES_GRAMAS:
        return numero
    if alimento.unidade_g:
        return numero * alimento.unidade_g
    return numero if unidade in ("", "de") and numero >= 10 else None


def _arredondar(alimento, gramas):
    gramas = max(alimento.min_g or 0, min(alimento.max_g or 10_000, gramas))
    if alimento.unidade_g:
        unidades = max(1, round(gramas / alimento.unidade_g))
        return unidades * alimento.unidade_g
    return max(5, round(gramas / 5) * 5)


def _plural(nome):
    if nome == "pão":
        return "pães"
    if nome.endswith(("r", "z")):
        return nome + "es"
    return nome if nome.endswith("s") else nome + "s"


def texto_da_quantidade(alimento, gramas):
    g = f"{gramas:.0f} g"
    if alimento.unidade_g:
        n = round(gramas / alimento.unidade_g)
        if abs(n * alimento.unidade_g - gramas) < 0.5:
            return f"{n} {alimento.unidade_nome if n == 1 else _plural(alimento.unidade_nome)} ({g})"
    return g


def montar_refeicao(texto, kcal_alvo):
    """Devolve (itens, nao_reconhecidos). Cada item: dict com alimento, quantidade, gramas, kcal e macros."""
    catalogo = Alimento.query.all()
    partes = [p.strip() for p in re.split(r",|;|\n|\+|\be\b", normalizar(texto)) if p.strip()]
    escolhidos, nao_reconhecidos, vistos = [], [], set()
    for parte in partes:
        alimento = _achar_alimento(parte, catalogo)
        if alimento is None:
            nao_reconhecidos.append(parte)
        elif alimento.id not in vistos:
            vistos.add(alimento.id)
            escolhidos.append((alimento, _quantidade_digitada(parte, alimento)))

    gramas = {}
    restante = kcal_alvo
    for alimento, fixo in escolhidos:
        if fixo is not None:
            gramas[alimento.id] = fixo
            restante -= alimento.macros(fixo)["kcal"]
        elif alimento.categoria == "vegetal":
            gramas[alimento.id] = PORCAO_VEGETAL_G
            restante -= alimento.macros(PORCAO_VEGETAL_G)["kcal"]
    livres = [a for a, fixo in escolhidos if a.id not in gramas]
    soma_pesos = sum(PESO_CATEGORIA.get(a.categoria, 0.1) for a in livres)
    for alimento in livres:
        parte_kcal = max(restante, 0) * PESO_CATEGORIA.get(alimento.categoria, 0.1) / soma_pesos
        gramas[alimento.id] = _arredondar(alimento, parte_kcal / alimento.kcal_100g * 100)

    itens = []
    for alimento, fixo in escolhidos:
        g = gramas[alimento.id]
        itens.append({"alimento": alimento.nome, "quantidade": texto_da_quantidade(alimento, g), "gramas": g,
                      "informado": fixo is not None, **alimento.macros(g)})
    return itens, nao_reconhecidos
