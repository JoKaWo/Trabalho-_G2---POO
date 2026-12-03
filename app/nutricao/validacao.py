"""Funções pequenas para ler os números digitados nos formulários do diário."""
from ..peso.validacao import ler_numero


def ler_quantidade(texto, maximo):
    """Lê um número entre 0 e `maximo`. Campo vazio vale 0. Se for inválido, devolve None."""
    texto = (texto or "").strip()
    if texto == "":
        return 0.0
    numero = ler_numero(texto)
    if numero is None or not 0 <= numero <= maximo:
        return None
    return numero
