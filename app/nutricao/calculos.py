"""Cálculos de metas de nutrição (Mifflin-St Jeor)."""


class MetasNutricao:
    AJUSTE_FASE = {"cut": -500, "bulk": 300, "manutencao": 0}

    def __init__(self, usuario, ajuste_extra=0):
        self.usuario = usuario
        self.ajuste_extra = ajuste_extra

    @property
    def faltando(self):
        u = self.usuario
        itens = []
        if u.sexo not in ("M", "F"):
            itens.append("sexo")
        if not u.data_nascimento:
            itens.append("data de nascimento")
        if not u.altura_cm:
            itens.append("altura")
        if u.peso_atual is None:
            itens.append("peso (registre na aba Peso)")
        return itens

    @property
    def completo(self):
        return not self.faltando

    @property
    def tmb(self):
        u = self.usuario
        base = 10 * u.peso_atual + 6.25 * u.altura_cm - 5 * u.idade
        return base + (5 if u.sexo == "M" else -161)

    @property
    def gasto_total(self):
        return self.tmb * (self.usuario.nivel_atividade or 1.55)

    @property
    def kcal(self):
        minimo = 1500 if self.usuario.sexo == "M" else 1200
        return round(max(minimo, self.gasto_total + self.AJUSTE_FASE.get(self.usuario.fase, 0) + self.ajuste_extra))

    @property
    def proteina_g(self):
        return round(self.usuario.peso_atual * 2.0)

    @property
    def gordura_g(self):
        return round(self.usuario.peso_atual * 0.9)

    @property
    def carboidrato_g(self):
        resto = self.kcal - self.proteina_g * 4 - self.gordura_g * 9
        return max(0, round(resto / 4))


def sugerir_ajuste(analise, meta):
    """Compara o ritmo real de peso com o necessário e sugere mexer nas calorias.
    Devolve (texto, ajuste_kcal, situacao). É uma regra simples, sem IA externa."""
    if not analise.tem_registros or len(analise.registros) < 2:
        return "Registre pelo menos 2 pesagens (aba Peso) para receber uma sugestão.", 0, "neutro"
    ritmo = analise.ritmo_semanal()
    if ritmo is None:  # menos de 7 dias entre a primeira e a última pesagem
        return ("Registre pesagens ao longo de pelo menos 7 dias para calcular o seu ritmo "
                "e receber uma sugestão."), 0, "neutro"
    if not meta:
        return (f"Seu ritmo atual é de {ritmo:+.2f} kg por semana. Defina uma meta na aba Peso "
                "para receber uma sugestão de ajuste."), 0, "neutro"
    necessario = analise.ritmo_necessario(meta)
    if necessario is None:  # prazo da meta já passou
        return ("O prazo da sua meta já passou. Defina uma nova meta na aba Peso "
                "para receber uma sugestão de ajuste."), 0, "neutro"
    # 1 kg de peso corporal ~ 7700 kcal; converte a diferença semanal em kcal por dia
    ajuste = round((necessario - ritmo) * 7700 / 7 / 50) * 50
    ajuste = max(-400, min(400, ajuste))
    if abs(ajuste) < 100:
        return "Você está no ritmo certo para a meta. Mantenha as calorias atuais.", 0, "bom"
    verbo = "aumentar" if ajuste > 0 else "reduzir"
    return (f"Seu ritmo ({ritmo:+.2f} kg/sem) difere do necessário ({necessario:+.2f} kg/sem). "
            f"Sugestão: {verbo} cerca de {abs(ajuste)} kcal por dia."), ajuste, "alerta"
