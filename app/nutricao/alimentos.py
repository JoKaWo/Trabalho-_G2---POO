"""Tabela de alimentos da aba "Alimentos" (consulta de valores fixos).

Valores por 100 g (ou 100 ml), aproximados, com base na TACO (Tabela Brasileira de Composição
de Alimentos, NEPA/UNICAMP, 4ª edição, 2011) e na USDA. Os dados vieram do arquivo dieta_banco.sql,
montado por um membro do grupo.

Para incluir um alimento novo, é só copiar um bloco "Alimento(...)" e mudar os valores.
"""
import unicodedata
from dataclasses import dataclass


@dataclass(frozen=True)
class Alimento:
    """Um alimento da tabela, com os valores por 100 g."""

    nome: str
    apelidos: tuple  # outros nomes pelos quais o alimento é conhecido
    kcal_100g: float
    proteina_100g: float
    carboidrato_100g: float
    gordura_100g: float
    porcao_bulking_g: float  # porção usada nos planos de dieta do grupo (bulking)
    porcao_cutting_g: float  # porção usada nos planos de dieta do grupo (cutting)

    def valores_para(self, gramas):
        """Calorias e macros para uma quantidade em gramas (regra de três a partir dos valores por 100 g)."""
        fator = gramas / 100
        return {
            "kcal": self.kcal_100g * fator,
            "proteina_g": self.proteina_100g * fator,
            "carboidrato_g": self.carboidrato_100g * fator,
            "gordura_g": self.gordura_100g * fator,
        }


ALIMENTOS = [
    Alimento(
        nome="Arroz branco cozido", apelidos=("arroz",),
        kcal_100g=130.0, proteina_100g=2.5, carboidrato_100g=28.0, gordura_100g=0.2,
        porcao_bulking_g=200.0, porcao_cutting_g=120.0,
    ),
    Alimento(
        nome="Feijão carioca cozido", apelidos=("feijão", "feijao"),
        kcal_100g=76.0, proteina_100g=4.8, carboidrato_100g=13.6, gordura_100g=0.5,
        porcao_bulking_g=100.0, porcao_cutting_g=100.0,
    ),
    Alimento(
        nome="Peito de frango grelhado", apelidos=("frango", "peito de frango"),
        kcal_100g=159.0, proteina_100g=32.0, carboidrato_100g=0.0, gordura_100g=2.5,
        porcao_bulking_g=180.0, porcao_cutting_g=150.0,
    ),
    Alimento(
        nome="Patinho grelhado/moído", apelidos=("patinho", "carne", "carne moída"),
        kcal_100g=219.0, proteina_100g=35.9, carboidrato_100g=0.0, gordura_100g=7.3,
        porcao_bulking_g=150.0, porcao_cutting_g=120.0,
    ),
    Alimento(
        nome="Tilápia grelhada", apelidos=("tilápia", "tilapia", "peixe"),
        kcal_100g=128.0, proteina_100g=26.0, carboidrato_100g=0.0, gordura_100g=2.7,
        porcao_bulking_g=200.0, porcao_cutting_g=150.0,
    ),
    Alimento(
        nome="Batata-doce cozida", apelidos=("batata doce", "batata-doce"),
        kcal_100g=77.0, proteina_100g=0.6, carboidrato_100g=18.4, gordura_100g=0.1,
        porcao_bulking_g=150.0, porcao_cutting_g=100.0,
    ),
    Alimento(
        nome="Macarrão cozido", apelidos=("macarrão", "macarrao", "massa"),
        kcal_100g=130.0, proteina_100g=4.5, carboidrato_100g=26.0, gordura_100g=0.9,
        porcao_bulking_g=180.0, porcao_cutting_g=100.0,
    ),
    Alimento(
        nome="Ovo", apelidos=("ovo", "ovos"),
        kcal_100g=150.0, proteina_100g=13.0, carboidrato_100g=1.0, gordura_100g=10.0,
        porcao_bulking_g=150.0, porcao_cutting_g=100.0,
    ),
    Alimento(
        nome="Pão francês", apelidos=("pão francês", "pao frances", "pão"),
        kcal_100g=300.0, proteina_100g=8.0, carboidrato_100g=58.6, gordura_100g=3.1,
        porcao_bulking_g=100.0, porcao_cutting_g=50.0,
    ),
    Alimento(
        nome="Pão integral", apelidos=("pão integral", "pao integral"),
        kcal_100g=260.0, proteina_100g=9.4, carboidrato_100g=49.0, gordura_100g=3.6,
        porcao_bulking_g=50.0, porcao_cutting_g=50.0,
    ),
    Alimento(
        nome="Queijo mussarela", apelidos=("mussarela", "queijo"),
        kcal_100g=300.0, proteina_100g=22.0, carboidrato_100g=3.0, gordura_100g=22.0,
        porcao_bulking_g=30.0, porcao_cutting_g=30.0,
    ),
    Alimento(
        nome="Queijo minas frescal", apelidos=("queijo minas", "minas"),
        kcal_100g=267.0, proteina_100g=17.0, carboidrato_100g=3.0, gordura_100g=20.0,
        porcao_bulking_g=30.0, porcao_cutting_g=30.0,
    ),
    Alimento(
        nome="Peito de peru", apelidos=("peito de peru", "peru"),
        kcal_100g=100.0, proteina_100g=17.0, carboidrato_100g=2.0, gordura_100g=2.0,
        porcao_bulking_g=30.0, porcao_cutting_g=30.0,
    ),
    Alimento(
        nome="Banana", apelidos=("banana",),
        kcal_100g=90.0, proteina_100g=1.3, carboidrato_100g=23.0, gordura_100g=0.1,
        porcao_bulking_g=100.0, porcao_cutting_g=100.0,
    ),
    Alimento(
        nome="Maçã", apelidos=("maçã", "maca"),
        kcal_100g=54.0, proteina_100g=0.3, carboidrato_100g=14.0, gordura_100g=0.2,
        porcao_bulking_g=130.0, porcao_cutting_g=130.0,
    ),
    Alimento(
        nome="Mamão", apelidos=("mamão", "mamao"),
        kcal_100g=40.0, proteina_100g=0.5, carboidrato_100g=10.0, gordura_100g=0.1,
        porcao_bulking_g=150.0, porcao_cutting_g=150.0,
    ),
    Alimento(
        nome="Aveia em flocos", apelidos=("aveia",),
        kcal_100g=394.0, proteina_100g=14.0, carboidrato_100g=67.0, gordura_100g=8.5,
        porcao_bulking_g=40.0, porcao_cutting_g=40.0,
    ),
    Alimento(
        nome="Leite integral", apelidos=("leite", "leite integral"),
        kcal_100g=62.0, proteina_100g=3.2, carboidrato_100g=4.7, gordura_100g=3.3,
        porcao_bulking_g=200.0, porcao_cutting_g=200.0,
    ),
    Alimento(
        nome="Leite desnatado", apelidos=("leite desnatado",),
        kcal_100g=35.0, proteina_100g=3.4, carboidrato_100g=5.0, gordura_100g=0.1,
        porcao_bulking_g=200.0, porcao_cutting_g=200.0,
    ),
    Alimento(
        nome="Whey protein", apelidos=("whey",),
        kcal_100g=400.0, proteina_100g=80.0, carboidrato_100g=8.0, gordura_100g=6.0,
        porcao_bulking_g=30.0, porcao_cutting_g=30.0,
    ),
    Alimento(
        nome="Pasta de amendoim", apelidos=("pasta de amendoim", "amendoim"),
        kcal_100g=630.0, proteina_100g=25.0, carboidrato_100g=20.0, gordura_100g=50.0,
        porcao_bulking_g=15.0, porcao_cutting_g=10.0,
    ),
    Alimento(
        nome="Iogurte natural integral", apelidos=("iogurte", "iogurte integral"),
        kcal_100g=62.0, proteina_100g=3.5, carboidrato_100g=4.7, gordura_100g=3.3,
        porcao_bulking_g=170.0, porcao_cutting_g=170.0,
    ),
    Alimento(
        nome="Iogurte natural desnatado", apelidos=("iogurte desnatado",),
        kcal_100g=41.0, proteina_100g=4.0, carboidrato_100g=5.8, gordura_100g=0.2,
        porcao_bulking_g=170.0, porcao_cutting_g=170.0,
    ),
    Alimento(
        nome="Granola", apelidos=("granola",),
        kcal_100g=433.0, proteina_100g=9.0, carboidrato_100g=65.0, gordura_100g=15.0,
        porcao_bulking_g=30.0, porcao_cutting_g=10.0,
    ),
    Alimento(
        nome="Mel", apelidos=("mel",),
        kcal_100g=300.0, proteina_100g=0.3, carboidrato_100g=82.0, gordura_100g=0.0,
        porcao_bulking_g=7.0, porcao_cutting_g=7.0,
    ),
    Alimento(
        nome="Azeite", apelidos=("azeite",),
        kcal_100g=884.0, proteina_100g=0.0, carboidrato_100g=0.0, gordura_100g=100.0,
        porcao_bulking_g=12.5, porcao_cutting_g=5.0,
    ),
    Alimento(
        nome="Castanha-do-pará", apelidos=("castanha", "castanha-do-pará"),
        kcal_100g=650.0, proteina_100g=14.0, carboidrato_100g=12.0, gordura_100g=66.0,
        porcao_bulking_g=5.5, porcao_cutting_g=5.5,
    ),
    Alimento(
        nome="Brócolis cozido", apelidos=("brócolis", "brocolis"),
        kcal_100g=25.0, proteina_100g=2.1, carboidrato_100g=4.4, gordura_100g=0.5,
        porcao_bulking_g=100.0, porcao_cutting_g=100.0,
    ),
    Alimento(
        nome="Legumes cozidos", apelidos=("legumes",),
        kcal_100g=30.0, proteina_100g=1.0, carboidrato_100g=6.5, gordura_100g=0.2,
        porcao_bulking_g=100.0, porcao_cutting_g=100.0,
    ),
    Alimento(
        nome="Salada (alface/tomate)", apelidos=("salada",),
        kcal_100g=18.0, proteina_100g=1.0, carboidrato_100g=3.5, gordura_100g=0.2,
        porcao_bulking_g=110.0, porcao_cutting_g=110.0,
    ),
    Alimento(
        nome="Molho de tomate", apelidos=("molho", "molho de tomate"),
        kcal_100g=40.0, proteina_100g=1.5, carboidrato_100g=8.0, gordura_100g=0.3,
        porcao_bulking_g=100.0, porcao_cutting_g=100.0,
    ),
]


def _sem_acento(texto):
    """'Maçã' vira 'maca'. Usado só para ordenar a lista sem se importar com acentos."""
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(letra for letra in texto if unicodedata.category(letra) != "Mn")


def listar_alimentos():
    """Todos os alimentos em ordem alfabética (Maçã vem antes de Mamão, apesar do acento)."""
    return sorted(ALIMENTOS, key=lambda alimento: _sem_acento(alimento.nome))


def buscar_alimento(nome):
    """Devolve o alimento com esse nome exato, ou None se não existir."""
    for alimento in ALIMENTOS:
        if alimento.nome == nome:
            return alimento
    return None
