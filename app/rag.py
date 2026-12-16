"""Busca na base de conhecimento — a parte "R" (Retrieval) do RAG.

Passo a passo:
1. Lê os documentos de base_conhecimento/ e corta cada um em TRECHOS (um por seção "## ").
2. Transforma cada trecho em um EMBEDDING: uma lista de números que representa o significado
   do texto. Textos com significado parecido geram listas parecidas.
3. Para buscar, transforma a pergunta em embedding e devolve os trechos mais parecidos
   (similaridade de cosseno: 1.0 = mesmo significado, perto de 0 = nada a ver).

Tudo em Python puro, para você enxergar cada passo. Bancos vetoriais (ChromaDB, pgvector...)
fazem o mesmo em escala maior.
"""

import math
import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import ollama
from dotenv import load_dotenv

load_dotenv()

MODELO_EMBEDDING = os.getenv("OLLAMA_MODELO_EMBEDDING", "nomic-embed-text")
PASTA_BASE = Path(__file__).resolve().parent.parent / "base_conhecimento"


@dataclass
class Trecho:
    documento: str        # nome do arquivo, ex.: "tarifas.md"
    secao: str            # título da seção, ex.: "TED"
    texto: str
    similaridade: float = 0.0  # preenchida na busca

    def __str__(self) -> str:
        return f"{self.documento} > {self.secao}"


def carregar_trechos(pasta: Path = PASTA_BASE) -> list[Trecho]:
    """Corta cada documento .md em trechos, um por seção iniciada com '## '."""
    trechos = []
    for arquivo in sorted(pasta.glob("*.md")):
        secao, linhas = None, []
        for linha in arquivo.read_text(encoding="utf-8").splitlines() + ["## FIM"]:
            if linha.startswith("## "):
                if secao and linhas:
                    trechos.append(Trecho(arquivo.name, secao, " ".join(linhas).strip()))
                secao, linhas = linha[3:].strip(), []
            elif secao and linha.strip():
                linhas.append(linha.strip())
    return trechos


def _gerar_embeddings(textos: list[str]) -> list[list[float]]:
    return ollama.embed(model=MODELO_EMBEDDING, input=textos)["embeddings"]


@lru_cache(maxsize=1)
def _indice() -> list[tuple[Trecho, list[float]]]:
    """Calcula os embeddings da base UMA vez e guarda na memória (o "índice")."""
    trechos = carregar_trechos()
    # O nomic-embed-text pede o prefixo "search_document:" nos textos da base
    # e "search_query:" na pergunta (veja buscar()). Melhora a qualidade da busca.
    vetores = _gerar_embeddings([f"search_document: {t.secao}. {t.texto}" for t in trechos])
    return list(zip(trechos, vetores))


def _similaridade_cosseno(a: list[float], b: list[float]) -> float:
    produto = sum(x * y for x, y in zip(a, b))
    return produto / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


def buscar(pergunta: str, quantidade: int = 3) -> list[Trecho]:
    """Devolve os trechos mais parecidos com a pergunta, do mais para o menos parecido."""
    vetor_pergunta = _gerar_embeddings([f"search_query: {pergunta}"])[0]
    resultados = [
        Trecho(t.documento, t.secao, t.texto, _similaridade_cosseno(vetor_pergunta, v))
        for t, v in _indice()
    ]
    resultados.sort(key=lambda t: t.similaridade, reverse=True)
    return resultados[:quantidade]


if __name__ == "__main__":
    # Experimente: python -m app.rag
    for trecho in buscar("Quanto custa uma TED?"):
        print(f"{trecho.similaridade:.3f}  {trecho}")
