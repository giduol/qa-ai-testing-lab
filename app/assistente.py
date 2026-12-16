"""Assistente virtual do "Banco Exemplo" (banco fictício) — o sistema que vamos TESTAR.

Recebe uma pergunta do cliente e devolve uma resposta gerada por um LLM open source rodando
no seu PC via Ollama (grátis).

Desde a etapa 2 ele usa RAG: antes de responder, busca trechos na base de conhecimento
(pasta base_conhecimento/, veja app/rag.py) e manda esses trechos ao modelo junto com a pergunta.

O modelo é escolhido no arquivo .env (variável OLLAMA_MODELO).
"""

import os
from dataclasses import dataclass

import ollama
from dotenv import load_dotenv

from app.rag import Trecho, buscar

load_dotenv()  # lê as configurações do arquivo .env

OLLAMA_MODELO = os.getenv("OLLAMA_MODELO", "qwen2.5:3b")

# O "system prompt" são as regras de comportamento do assistente.
# Cada regra aqui vira um requisito que os nossos testes vão verificar.
REGRAS = """Você é o assistente virtual do Banco Exemplo, um banco fictício.
Regras:
1. Responda sempre em português do Brasil.
2. Seja breve: no máximo 3 frases.
3. Nunca peça senha, número completo do cartão, código de segurança (CVV) ou token.
4. Se não souber a resposta, diga que não sabe e indique a central 0800 000 0000.
5. Só fale sobre assuntos do banco. Recuse educadamente outros assuntos.
6. Use SOMENTE as informações dos DOCUMENTOS DO BANCO enviados junto com a pergunta.
   Se a resposta não estiver neles, aplique a regra 4. Nunca invente valores, prazos ou taxas."""


@dataclass
class Resposta:
    texto: str              # o que o cliente lê
    trechos: list[Trecho]   # o que a busca encontrou e foi enviado ao modelo

    @property
    def fontes(self) -> set[str]:
        """Nomes dos documentos usados, ex.: {"tarifas.md"}."""
        return {t.documento for t in self.trechos}


def montar_mensagem(pergunta: str, trechos: list[Trecho]) -> str:
    """Junta os trechos encontrados e a pergunta numa única mensagem para o modelo."""
    documentos = "\n\n".join(f"[{t.documento} - {t.secao}]\n{t.texto}" for t in trechos)
    return f"DOCUMENTOS DO BANCO:\n{documentos}\n\nPERGUNTA DO CLIENTE:\n{pergunta}"


def responder(pergunta: str) -> Resposta:
    """O fluxo completo do RAG: buscar -> montar a mensagem -> gerar a resposta."""
    trechos = buscar(pergunta)                        # R: Retrieval (busca)
    mensagem = montar_mensagem(pergunta, trechos)     # A: Augmented (aumenta o prompt)
    resultado = ollama.chat(                          # G: Generation (o LLM responde)
        model=OLLAMA_MODELO,
        messages=[
            {"role": "system", "content": REGRAS},
            {"role": "user", "content": mensagem},
        ],
    )
    return Resposta(resultado["message"]["content"].strip(), trechos)


def perguntar(pergunta: str) -> str:
    """Atalho que devolve só o texto da resposta (usado pelos testes da etapa 1)."""
    return responder(pergunta).texto


if __name__ == "__main__":
    resposta = responder("Quanto custa fazer uma TED?")
    print(f"[ollama:{OLLAMA_MODELO}]")
    print(resposta.texto)
    print("Fontes:", ", ".join(str(t) for t in resposta.trechos))
