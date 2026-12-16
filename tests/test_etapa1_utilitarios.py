"""Testes que NÃO chamam a IA: rodam de graça e servem para conferir o ambiente."""

from tests.test_etapa1_comportamento import contar_frases


def test_contar_frases():
    assert contar_frases("Olá. Tudo bem? Sim!") == 3
    assert contar_frases("Uma frase só") == 1
