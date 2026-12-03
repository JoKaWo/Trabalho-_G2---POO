from ..extensions import db

CATEGORIAS = ["proteina", "laticinio", "carboidrato", "gordura", "fruta", "vegetal"]


class Alimento(db.Model):
    """Alimento do catálogo, com valores por 100 g (base: tabelas brasileiras de composição, valores aproximados)."""
    __tablename__ = "alimento"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(80), unique=True, nullable=False)
    apelidos = db.Column(db.String(200), default="")  # nomes alternativos, separados por vírgula
    categoria = db.Column(db.String(20), nullable=False)
    kcal_100g = db.Column(db.Float, nullable=False)
    proteina_100g = db.Column(db.Float, default=0)
    carboidrato_100g = db.Column(db.Float, default=0)
    gordura_100g = db.Column(db.Float, default=0)
    unidade_nome = db.Column(db.String(20))  # ex.: "ovo", "fatia"; vazio = só gramas
    unidade_g = db.Column(db.Float)          # peso de uma unidade
    min_g = db.Column(db.Float, default=10)  # porção mínima razoável
    max_g = db.Column(db.Float, default=400)  # porção máxima razoável

    def nomes_para_busca(self):
        return [self.nome] + [a.strip() for a in (self.apelidos or "").split(",") if a.strip()]

    def macros(self, gramas):
        f = gramas / 100
        return {"kcal": self.kcal_100g * f, "proteina_g": (self.proteina_100g or 0) * f,
                "carboidrato_g": (self.carboidrato_100g or 0) * f, "gordura_g": (self.gordura_100g or 0) * f}

    def __repr__(self):
        return f"<Alimento {self.nome}>"
