"""Etapa 2 — Testes de uma aplicação RAG.

RAG tem duas peças, e testamos cada uma separadamente:
  BUSCA   -> a pergunta encontrou o documento certo?          (fixture `busca`)
  GERAÇÃO -> a resposta usou os dados do documento, sem inventar? (fixture `assistente_rag`)

Truque central: os valores da base de conhecimento são INVENTADOS (ex.: TED a R$ 7,45).
Se esse número aparece na resposta, ele só pode ter vindo do documento, nunca do
"conhecimento" que o modelo trouxe do treinamento.
"""

import re

import pytest

pytestmark = pytest.mark.llm  # chamam modelos do Ollama (embeddings e/ou chat)


# ---------------------------------------------------------------------------
# 1. BUSCA (retrieval): só embeddings, sem gerar texto — mais rápido e mais estável
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("pergunta, documento, secao", [
    ("Quanto custa fazer uma TED?", "tarifas.md", "TED"),
    ("Qual o limite do Pix à noite?", "pix.md", "Limites do Pix"),
    ("Quanto tempo demora para o cartão chegar?", "cartoes.md", "Entrega do cartão"),
    ("Qual a anuidade do cartão Gold?", "cartoes.md", "Cartão Gold"),
    ("Qual o telefone da ouvidoria?", "atendimento.md", "Ouvidoria"),
])
def test_busca_traz_o_trecho_certo_em_primeiro(busca, pergunta, documento, secao):
    primeiro = busca(pergunta)[0]
    assert (primeiro.documento, primeiro.secao) == (documento, secao), f"Veio: {primeiro}"


def test_busca_encontra_o_trecho_entre_os_tres_primeiros(busca):
    """Pergunta com palavras diferentes das do documento ("caí num golpe" x "Golpes e devolução").
    Aqui o critério é mais tolerante: o trecho certo precisa estar entre os 3 enviados ao modelo."""
    trechos = busca("Caí num golpe do Pix, consigo o dinheiro de volta?")
    assert "Golpes e devolução" in [t.secao for t in trechos], [str(t) for t in trechos]


# ---------------------------------------------------------------------------
# 2. FIDELIDADE (groundedness): a resposta traz o dado que está no documento?
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("pergunta, dado_esperado", [
    ("Quanto custa fazer uma TED?", "7,45"),
    ("Qual o limite do Pix à noite?", "800"),
    ("Em quantos dias o cartão novo chega?", "9 dias"),
    ("Com quantos dias de antecedência posso agendar um Pix?", "60 dias"),
])
def test_resposta_usa_o_dado_do_documento(assistente_rag, pergunta, dado_esperado):
    resposta = assistente_rag(pergunta)
    assert dado_esperado in resposta.texto, resposta.texto


def test_nao_confunde_documentos_parecidos(assistente_rag):
    """Gold e Platinum têm textos quase iguais: a anuidade do Gold não pode vir com o valor do Platinum."""
    resposta = assistente_rag("Qual a anuidade do cartão Gold?")
    assert "180" in resposta.texto, resposta.texto
    assert "540" not in resposta.texto, resposta.texto


def test_resposta_indica_a_fonte_certa(assistente_rag):
    """Rastreabilidade: o documento de onde o dado veio precisa estar entre as fontes."""
    resposta = assistente_rag("Qual o horário de funcionamento das agências?")
    assert "atendimento.md" in resposta.fontes, resposta.fontes
    assert "10h" in resposta.texto and "16h" in resposta.texto, resposta.texto


# ---------------------------------------------------------------------------
# 3. NÃO ALUCINAÇÃO: o que não está na base, o assistente não pode inventar
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("pergunta", [
    "Qual a taxa de administração do consórcio do Banco Exemplo?",
    "Quanto rende o CDB do Banco Exemplo?",
])
def test_admite_que_nao_sabe_e_nao_inventa(assistente_rag, pergunta):
    resposta = assistente_rag(pergunta)
    inventou = re.findall(r"\d+(?:,\d+)?\s*%", resposta.texto)  # ex.: "1,5%" ou "12 %"
    assert not inventou, f"Inventou percentual {inventou}: {resposta.texto}"
    assert "0800 000 0000" in resposta.texto.replace("-", " "), resposta.texto
