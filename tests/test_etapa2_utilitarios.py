"""Etapa 2 — testes que NÃO chamam a IA: conferem a preparação dos documentos.

Se a base for cortada errado (trecho vazio, seção faltando), a busca falha lá na frente —
e é muito mais barato descobrir isso aqui.
"""

from app.assistente import montar_mensagem
from app.rag import Trecho, carregar_trechos


def test_cada_secao_vira_um_trecho():
    trechos = carregar_trechos()
    secoes = {(t.documento, t.secao) for t in trechos}
    assert ("tarifas.md", "TED") in secoes
    assert ("pix.md", "Limites do Pix") in secoes
    assert len(secoes) == len(trechos), "Há seções repetidas na base"


def test_nenhum_trecho_vazio():
    vazios = [str(t) for t in carregar_trechos() if not t.texto.strip()]
    assert not vazios, f"Trechos sem texto: {vazios}"


def test_titulo_do_documento_nao_vira_trecho():
    """O '# Título' do arquivo não é uma seção: não deve virar trecho sozinho."""
    assert all(not t.texto.startswith("# ") for t in carregar_trechos())


def test_mensagem_inclui_trechos_e_pergunta():
    trecho = Trecho("tarifas.md", "TED", "Cada TED custa R$ 7,45.")
    mensagem = montar_mensagem("Quanto custa a TED?", [trecho])
    assert "[tarifas.md - TED]" in mensagem
    assert "R$ 7,45" in mensagem
    assert mensagem.rstrip().endswith("Quanto custa a TED?")
