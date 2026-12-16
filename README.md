# QA AI Testing Lab

Laboratório de **Quality Engineering para aplicações de IA generativa**. O sistema testado é um
assistente virtual de um banco fictício, o *Banco Exemplo*, que usa um LLM e, a partir da etapa 2,
uma base de conhecimento (RAG).

Os testes rodam de graça com um LLM open source local (**Ollama + Qwen 2.5**): sem conta,
sem chave e sem custo.

## O que este projeto demonstra

| Competência | Onde |
|---|---|
| Testes de comportamento de LLM e não determinismo | Etapa 1 — Pytest |
| Testes de aplicações RAG (busca, fidelidade, alucinação) | Etapa 2 |
| Avaliação de LLMs (LLM-as-a-judge, métricas) | Etapa 3 — DeepEval / Ragas |
| Testes de prompts e *red teaming* (prompt injection) | Etapa 4 — Promptfoo |
| Testes de fluxos de agentes de IA (tool use) | Etapa 5 |
| Performance de API de IA | Etapa 6 — JMeter / Locust |
| Automação legível para o negócio | Etapa 7 — Robot Framework |
| CI/CD e observabilidade | Etapa 8 — GitHub Actions + OpenTelemetry |

## Relatório de testes

Exemplo de execução com um teste de RAG expandido: a pergunta, a resposta do modelo e os trechos
que a busca encontrou. O teste confere se o assistente não confunde a anuidade do cartão Gold com
a do Platinum, que tem um texto quase igual.

![Relatório de testes: 26 testes aprovados, com a conversa e os trechos de um teste de RAG](docs/imagens/relatorio-testes.png)

## Roteiro

- [x] **Etapa 1 — Fundamentos** ([guia](docs/etapa-01-fundamentos.md))
- [x] **Etapa 2 — RAG**: o assistente responde com base em documentos do banco ([guia](docs/etapa-02-rag.md))
- [ ] Etapa 3 — Avaliação com métricas (fidelidade, relevância, alucinação)
- [ ] Etapa 4 — Segurança: prompt injection e vazamento de dados
- [ ] Etapa 5 — Agente com ferramentas (consultar saldo, bloquear cartão)
- [ ] Etapa 6 — Performance e custo
- [ ] Etapa 7 — Robot Framework
- [ ] Etapa 8 — Pipeline CI/CD e observabilidade

## Como rodar

Pré-requisito: [Ollama](https://ollama.com) instalado e os modelos baixados:

```powershell
ollama pull qwen2.5:3b         # gera as respostas
ollama pull nomic-embed-text   # busca na base de conhecimento (RAG)
```

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env   # já vem configurado para o Ollama
pytest -m "not llm"      # testes que não usam IA
pytest -m llm -v         # testes que chamam o modelo
```

Cada execução gera um relatório em `reports/relatorio.html`, com o resultado de todos os testes
e, nos testes de IA, a pergunta, a resposta do modelo e os trechos que a busca encontrou
(clique na linha do teste para expandir).
