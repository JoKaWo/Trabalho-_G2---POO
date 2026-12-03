from .extensions import db
from .models import Alimento, Exercicio, GrupoMuscular

CATALOGO = {
    "Peito": [("Supino reto", "Barra"), ("Supino inclinado com halteres", "Halter"), ("Crucifixo máquina", "Máquina"), ("Peck deck", "Máquina"), ("Crossover", "Cabo")],
    "Costas": [("Puxada frontal", "Máquina"), ("Remada baixa", "Cabo"), ("Remada curvada", "Barra"), ("Pulldown", "Cabo"), ("Barra fixa", "Peso corporal")],
    "Ombros": [("Desenvolvimento com halteres", "Halter"), ("Elevação lateral", "Halter"), ("Crucifixo inverso", "Máquina")],
    "Bíceps": [("Rosca direta", "Barra"), ("Rosca martelo", "Halter"), ("Rosca Scott", "Máquina")],
    "Tríceps": [("Tríceps corda", "Cabo"), ("Tríceps testa", "Barra"), ("Paralelas", "Peso corporal")],
    "Quadríceps": [("Agachamento livre", "Barra"), ("Leg press 45°", "Máquina"), ("Cadeira extensora", "Máquina"), ("Hack machine", "Máquina")],
    "Posterior": [("Mesa flexora", "Máquina"), ("Cadeira flexora", "Máquina"), ("Stiff", "Barra"), ("Levantamento terra", "Barra")],
    "Glúteos": [("Elevação pélvica", "Barra"), ("Cadeira abdutora", "Máquina")],
    "Panturrilha": [("Panturrilha em pé", "Máquina"), ("Panturrilha sentado", "Máquina")],
    "Abdômen": [("Abdominal máquina", "Máquina"), ("Prancha", "Peso corporal")],
}


def popular_catalogo():
    if db.session.query(GrupoMuscular).first():
        return
    for nome_grupo, exercicios in CATALOGO.items():
        grupo = GrupoMuscular(nome=nome_grupo)
        db.session.add(grupo)
        for nome, equipamento in exercicios:
            db.session.add(Exercicio(nome=nome, equipamento=equipamento, grupo=grupo))
    db.session.commit()


# nome, apelidos, categoria, kcal, proteína, carboidrato, gordura (por 100 g), unidade, g da unidade, mín g, máx g
ALIMENTOS = [
    ("Ovo cozido", "ovo,ovos,ovo mexido,ovo frito", "proteina", 146, 13.3, 0.6, 9.5, "ovo", 50, 50, 250),
    ("Clara de ovo", "claras,clara", "proteina", 52, 11, 0.7, 0.2, "clara", 33, 33, 300),
    ("Peito de frango grelhado", "frango,peito de frango,file de frango", "proteina", 159, 32, 0, 2.5, None, None, 80, 300),
    ("Carne bovina grelhada", "carne,bife,patinho,carne bovina", "proteina", 219, 35.9, 0, 7.3, None, None, 80, 300),
    ("Carne moída", "carne moida,moida", "proteina", 212, 26, 0, 11, None, None, 80, 250),
    ("Tilápia grelhada", "tilapia,peixe", "proteina", 128, 26, 0, 2.7, None, None, 80, 300),
    ("Atum em lata", "atum", "proteina", 118, 26, 0, 1, None, None, 50, 170),
    ("Presunto", "presunto", "proteina", 94, 14, 1, 3.5, "fatia", 15, 15, 120),
    ("Peito de peru", "peru,blanquet", "proteina", 109, 22, 1.5, 1.5, "fatia", 15, 15, 120),
    ("Whey protein", "whey,proteina em po", "proteina", 400, 80, 8, 6, "scoop", 30, 30, 60),
    ("Leite integral", "leite", "laticinio", 61, 3.2, 4.7, 3.3, "copo", 200, 100, 400),
    ("Leite desnatado", "leite desnatado", "laticinio", 35, 3.4, 5, 0.1, "copo", 200, 100, 400),
    ("Iogurte natural", "iogurte", "laticinio", 51, 4.1, 5.2, 1.5, "pote", 170, 100, 340),
    ("Iogurte grego", "iogurte grego", "laticinio", 97, 9, 4, 5, "pote", 100, 100, 300),
    ("Queijo minas frescal", "queijo minas,queijo branco,minas", "laticinio", 264, 17, 3.2, 20, "fatia", 30, 30, 120),
    ("Queijo muçarela", "queijo,mucarela,queijo mucarela,muçarela", "laticinio", 330, 22, 3, 25, "fatia", 20, 20, 100),
    ("Cottage", "queijo cottage,cottage", "laticinio", 98, 11, 3.4, 4.3, None, None, 50, 200),
    ("Requeijão", "requeijao", "laticinio", 250, 9, 4, 22, None, None, 15, 60),
    ("Arroz branco cozido", "arroz,arroz branco", "carboidrato", 128, 2.5, 28.1, 0.2, None, None, 80, 400),
    ("Arroz integral cozido", "arroz integral", "carboidrato", 124, 2.6, 25.8, 1, None, None, 80, 400),
    ("Feijão cozido", "feijao", "carboidrato", 76, 4.8, 13.6, 0.5, None, None, 60, 300),
    ("Macarrão cozido", "macarrao,massa,espaguete", "carboidrato", 130, 4.5, 26.5, 0.9, None, None, 80, 400),
    ("Batata doce cozida", "batata doce,batata-doce", "carboidrato", 77, 0.6, 18.4, 0.1, None, None, 80, 400),
    ("Batata cozida", "batata", "carboidrato", 52, 1.2, 11.9, 0, None, None, 80, 400),
    ("Mandioca cozida", "mandioca,aipim,macaxeira", "carboidrato", 125, 0.6, 30, 0.3, None, None, 80, 300),
    ("Pão francês", "pao,pao frances,paozinho", "carboidrato", 300, 8, 58.6, 3.1, "pão", 50, 50, 200),
    ("Pão de forma integral", "pao integral,pao de forma", "carboidrato", 253, 9.4, 49, 3.7, "fatia", 25, 25, 150),
    ("Torrada", "torrada,torradas", "carboidrato", 377, 10, 72, 4, "torrada", 8, 16, 80),
    ("Aveia em flocos", "aveia", "carboidrato", 394, 13.9, 66.6, 8.5, None, None, 15, 80),
    ("Tapioca", "tapioca,goma de tapioca", "carboidrato", 240, 0, 60, 0, None, None, 30, 150),
    ("Cuscuz", "cuscuz", "carboidrato", 113, 2.2, 25.3, 0.7, None, None, 80, 300),
    ("Granola", "granola", "carboidrato", 420, 10, 68, 12, None, None, 20, 80),
    ("Azeite de oliva", "azeite", "gordura", 884, 0, 0, 100, "colher", 13, 5, 26),
    ("Pasta de amendoim", "pasta de amendoim,amendoim em pasta", "gordura", 588, 25, 20, 50, "colher", 15, 15, 45),
    ("Manteiga", "manteiga", "gordura", 726, 0.4, 0.1, 82, None, None, 5, 20),
    ("Amendoim", "amendoim", "gordura", 567, 26, 16, 49, None, None, 15, 60),
    ("Castanha-do-pará", "castanha,castanha do para,castanhas", "gordura", 643, 14.5, 15, 63.5, "castanha", 4, 8, 40),
    ("Abacate", "abacate", "gordura", 96, 1.2, 6, 8.4, None, None, 50, 200),
    ("Banana", "banana", "fruta", 89, 1.1, 22.8, 0.3, "banana", 100, 100, 300),
    ("Maçã", "maca", "fruta", 56, 0.3, 15.2, 0, "maçã", 130, 130, 260),
    ("Mamão", "mamao", "fruta", 40, 0.5, 10, 0.1, "fatia", 150, 150, 300),
    ("Laranja", "laranja", "fruta", 37, 1, 9, 0.1, "laranja", 130, 130, 390),
    ("Morango", "morango,morangos", "fruta", 30, 0.9, 6.8, 0.3, None, None, 80, 300),
    ("Uva", "uva,uvas", "fruta", 53, 0.7, 13.6, 0.2, None, None, 80, 250),
    ("Melancia", "melancia", "fruta", 33, 0.9, 8.1, 0, None, None, 100, 400),
    ("Abacaxi", "abacaxi", "fruta", 48, 0.9, 12.3, 0.1, None, None, 80, 300),
    ("Manga", "manga", "fruta", 64, 0.4, 16.7, 0.3, None, None, 100, 300),
    ("Alface", "alface,salada", "vegetal", 11, 1.4, 1.9, 0.2, None, None, 20, 150),
    ("Tomate", "tomate", "vegetal", 15, 1.1, 3.1, 0.2, None, None, 30, 200),
    ("Cenoura cozida", "cenoura", "vegetal", 30, 0.8, 6.7, 0.2, None, None, 30, 200),
    ("Brócolis cozido", "brocolis", "vegetal", 25, 2.1, 4.4, 0.5, None, None, 50, 250),
    ("Abobrinha", "abobrinha", "vegetal", 15, 1.1, 3, 0.2, None, None, 50, 250),
    ("Mel", "mel", "carboidrato", 309, 0.4, 84, 0, "colher", 20, 10, 40),
]


def popular_alimentos():
    """Cria os alimentos que faltam e mantém os existentes alinhados com a lista acima."""
    existentes = {a.nome: a for a in db.session.query(Alimento).all()}
    for nome, apelidos, cat, kcal, p, c, g, un, ug, mn, mx in ALIMENTOS:
        dados = dict(apelidos=apelidos, categoria=cat, kcal_100g=kcal, proteina_100g=p, carboidrato_100g=c,
                     gordura_100g=g, unidade_nome=un, unidade_g=ug, min_g=mn, max_g=mx)
        alimento = existentes.get(nome)
        if alimento is None:
            db.session.add(Alimento(nome=nome, **dados))
        else:
            for campo, valor in dados.items():
                setattr(alimento, campo, valor)
    db.session.commit()
