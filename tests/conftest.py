"""Configurações compartilhadas pelos testes (o pytest lê este arquivo automaticamente)."""

import html

import pytest
import pytest_html

from app.assistente import OLLAMA_MODELO, Resposta, responder
from app.rag import Trecho, buscar


def _bloco(titulo: str, corpo: str, cor: str) -> str:
    """Uma caixa com barra colorida à esquerda, exibida na linha expandida do relatório."""
    return (
        f'<div style="padding:8px;border-left:4px solid {cor};margin:6px 0;'
        f'font-family:sans-serif;white-space:pre-wrap"><b>{titulo}</b>\n{corpo}</div>'
    )


def _trechos_html(trechos: list[Trecho]) -> str:
    return "\n".join(
        f"{i}. <b>{html.escape(str(t))}</b> (similaridade {t.similaridade:.2f})\n"
        f"   {html.escape(t.texto)}"
        for i, t in enumerate(trechos, start=1)
    )


@pytest.fixture
def assistente_rag(extras):
    """Pergunta ao assistente e devolve a Resposta completa (texto + trechos usados).

    Anota no relatório HTML a conversa e o que a busca encontrou — assim, se um teste falhar,
    dá para ver se o erro foi da BUSCA (trechos errados) ou do MODELO (trechos certos,
    resposta errada).
    """

    def _responder(pergunta: str) -> Resposta:
        resposta = responder(pergunta)
        extras.append(pytest_html.extras.html(_bloco(
            f"Conversa com a IA (modelo: {html.escape(OLLAMA_MODELO)})",
            f"\n<b>Pergunta:</b> {html.escape(pergunta)}\n\n"
            f"<b>Resposta:</b>\n{html.escape(resposta.texto)}",
            "#3a7bd5",
        )))
        extras.append(pytest_html.extras.html(_bloco(
            "Trechos encontrados pela busca (enviados ao modelo)",
            _trechos_html(resposta.trechos),
            "#2e9e5b",
        )))
        return resposta

    return _responder


@pytest.fixture
def assistente(assistente_rag):
    """Igual ao assistente_rag, mas devolve só o texto (usado pelos testes da etapa 1)."""
    return lambda pergunta: assistente_rag(pergunta).texto


@pytest.fixture
def busca(extras):
    """Executa só a BUSCA (sem chamar o LLM) e anota no relatório os trechos encontrados."""

    def _buscar(pergunta: str) -> list[Trecho]:
        trechos = buscar(pergunta)
        extras.append(pytest_html.extras.html(_bloco(
            f"Busca por: {html.escape(pergunta)}", _trechos_html(trechos), "#2e9e5b",
        )))
        return trechos

    return _buscar


def pytest_html_report_title(report):
    report.title = "Relatório de testes — Assistente do Banco Exemplo"
